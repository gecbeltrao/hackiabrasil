"""Motor genérico de questões de múltipla escolha (SymPy).

A IA nunca calcula: números, alternativas e gabarito saem daqui. O motor não
sabe nada de Bhaskara, física ou história; ele só executa um **modelo de questão**,
que é dado puro (dá para vir do catálogo, de um JSON ou do banco):

- ``parametros``: os números da questão, fixos ou sorteados (``{"de": -9, "ate": 9}``).
- ``passos``: a resolução certa, passo a passo (``delta = b**2 - 4*a*c``).
- ``resposta``: o(s) valor(es) final(is), em função dos passos.
- ``erros``: cada erro conhecido diz *qual passo o aluno faz errado e como*
  (``{"delta": "b**2 + 4*a*c"}``). O motor refaz a conta com esse passo trocado e
  o resultado vira uma alternativa já marcada com a lacuna que leva até ela.

Para matérias sem cálculo (história, português...), o modelo traz os textos prontos
(``texto_correto`` + ``erros[].texto``) e o motor só sorteia e embaralha.
"""

from __future__ import annotations

import ast
import random
import string
from dataclasses import dataclass, field
from typing import Any, Mapping

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, rationalize, standard_transformations

MENOS = "−"  # sinal de menos tipográfico (−), igual ao CONTRATO.md
LETRAS = "ABCDE"
TENTATIVAS_SORTEIO = 300

def _inteiro_limitado(valor: Any, minimo: int, maximo: int, nome: str) -> int:
    if not (getattr(valor, "is_Integer", False) or isinstance(valor, int)) or not minimo <= int(valor) <= maximo:
        raise ValueError(f"{nome} aceita só inteiros entre {minimo} e {maximo}")
    return int(valor)


def _potencia(base: Any, expoente: Any) -> sp.Expr:
    """Potência com expoente variável (juros, PG, exponencial), mas limitado."""
    _inteiro_limitado(expoente, -60, 60, "potencia")
    if abs(sp.sympify(base)) > 10**6:
        raise ValueError("potencia: base grande demais")
    return sp.Pow(base, expoente)


def _fatorial(n: Any) -> sp.Expr:
    return sp.factorial(_inteiro_limitado(n, 0, 20, "fatorial"))


# Únicos nomes que uma expressão de modelo pode usar além dos próprios parâmetros
# e passos. Junto com a checagem de AST, impede código arbitrário vindo do banco.
FUNCOES: dict[str, Any] = {
    "potencia": _potencia,
    "fatorial": _fatorial,
    "gcd": sp.gcd,
    "lcm": sp.lcm,
    "log": sp.log,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "sqrt": sp.sqrt,
    "Abs": sp.Abs,
    "floor": sp.floor,
    "ceiling": sp.ceiling,
    "Min": sp.Min,
    "Max": sp.Max,
    "Eq": sp.Eq,
    "Ne": sp.Ne,
    "pi": sp.pi,
}
_GLOBAIS_PARSER = {"Integer": sp.Integer, "Rational": sp.Rational, "Float": sp.Float}
_NOMES_RESERVADOS = set(FUNCOES) | set(_GLOBAIS_PARSER)
# Limites contra expressões que travariam o servidor (ex.: 9**9**9**9).
MAX_TAMANHO_EXPRESSAO = 300
MAX_CONSTANTE = 10**12
MAX_EXPOENTE = 10
_TRANSFORMACOES = standard_transformations + (rationalize,)


class ModeloInvalido(ValueError):
    """O modelo (ou o sorteio) não rende alternativas distintas; descarte-o."""


# --------------------------------------------------------------------------- #
# Estrutura do modelo
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Erro:
    """Um erro conhecido: o que o aluno faz de errado e qual habilidade falta."""

    lacuna: str
    habilidade_base: str | None = None
    descricao: str = ""
    passos: Mapping[str, str] = field(default_factory=dict)  # passo -> conta errada
    resposta: tuple[str, ...] | None = None  # troca a resposta inteira
    texto: str | None = None  # alternativa pronta (modelos sem cálculo)


@dataclass(frozen=True)
class Formato:
    """Como um valor vira texto de alternativa."""

    modelo: str = "{}"  # "x = {}", "{} km/h", "R$ {}"
    juntar: str = " e "  # para respostas com vários valores
    ordem: str = "abs"  # abs | crescente | original
    casas: int | None = None  # None = fração exata (9/2, √13)
    aparar_zeros: bool = False  # 15,00 -> 15 (só com casas)
    sem_solucao: str = "Não há solução real"
    envolver: str = "{}"  # molde do conjunto inteiro: "({})" para par ordenado
    unicos: bool = True  # False mantém repetidos (par ordenado (3, 3))
    sinal: bool = False  # True escreve o + nos positivos (+8), para questões de sinal


@dataclass(frozen=True)
class ModeloQuestao:
    id: str
    materia: str
    habilidade_id: str
    enunciado: str = ""  # contexto base com {parametro}; o Devin reescreve
    parametros: Mapping[str, Any] = field(default_factory=dict)
    passos: Mapping[str, str] = field(default_factory=dict)  # em ordem
    resposta: tuple[str, ...] = ()
    erros: tuple[Erro, ...] = ()
    restricoes: tuple[str, ...] = ()  # condições sobre os números ("delta > 0")
    expressao: str | None = None  # campo `expressao` do contrato
    simbolos: tuple[str, ...] = ("x",)
    formato: Formato = field(default_factory=Formato)
    quantidade: int = 4
    texto_correto: str | None = None  # modelos sem cálculo
    exemplo: Mapping[str, Any] = field(default_factory=dict)  # valores da demo

    @property
    def sem_calculo(self) -> bool:
        return self.texto_correto is not None


@dataclass(frozen=True)
class Alternativa:
    id: str
    texto: str
    lacuna: str | None  # None = alternativa correta
    habilidade_base: str | None
    descricao: str  # o erro que provavelmente levou o aluno até aqui


@dataclass(frozen=True)
class QuestaoGerada:
    modelo_id: str
    materia: str
    habilidade_id: str
    enunciado: str
    expressao: str | None
    valores: Mapping[str, Any]  # números usados (para guardar/reabrir a questão)
    alternativas: tuple[Alternativa, ...]

    @property
    def gabarito(self) -> str:
        """Id da alternativa correta (não vai para o app)."""
        return next(alt.id for alt in self.alternativas if alt.lacuna is None)

    def lacunas(self) -> dict[str, str | None]:
        """Mapa alternativa_id -> lacuna (None se correta), usado pelo /responder."""
        return {alt.id: alt.lacuna for alt in self.alternativas}

    def alternativa(self, alternativa_id: str) -> Alternativa:
        return next(alt for alt in self.alternativas if alt.id == alternativa_id)


# --------------------------------------------------------------------------- #
# Avaliação segura de expressões
# --------------------------------------------------------------------------- #

_NOS_PERMITIDOS = (
    ast.Expression, ast.Load, ast.BinOp, ast.UnaryOp, ast.Compare,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.USub, ast.UAdd,
    ast.Lt, ast.LtE, ast.Gt, ast.GtE,
)  # fmt: skip


def _validar_expressao(texto: str, nomes: set[str]) -> None:
    """Aceita só aritmética, comparações, números, nomes conhecidos e FUNCOES.

    Potência só com expoente constante pequeno (x**2; raiz é sqrt(...)), para que
    um modelo vindo do banco não consiga pedir uma conta gigante.
    """
    if len(texto) > MAX_TAMANHO_EXPRESSAO:
        raise ModeloInvalido(f"expressão longa demais: {texto[:40]!r}...")
    try:
        arvore = ast.parse(texto, mode="eval")
    except SyntaxError as exc:
        raise ModeloInvalido(f"expressão inválida: {texto!r}") from exc
    for no in ast.walk(arvore):
        if isinstance(no, ast.BinOp) and isinstance(no.op, ast.Pow) and not _expoente_pequeno(no.right):
            raise ModeloInvalido(f"expoente precisa ser constante de até {MAX_EXPOENTE}: {texto!r}")
        if isinstance(no, _NOS_PERMITIDOS):
            continue
        if isinstance(no, ast.Constant) and type(no.value) in (int, float):
            if abs(no.value) > MAX_CONSTANTE:
                raise ModeloInvalido(f"número grande demais: {texto!r}")
            continue
        if isinstance(no, ast.Name) and (no.id in nomes or no.id in FUNCOES):
            continue
        if (
            isinstance(no, ast.Call)
            and isinstance(no.func, ast.Name)
            and no.func.id in FUNCOES
            and not no.keywords
        ):
            continue
        raise ModeloInvalido(f"expressão não permitida: {texto!r}")


def _expoente_pequeno(no: ast.expr) -> bool:
    if isinstance(no, ast.UnaryOp) and isinstance(no.op, (ast.USub, ast.UAdd)):
        no = no.operand
    return isinstance(no, ast.Constant) and type(no.value) in (int, float) and abs(no.value) <= MAX_EXPOENTE


def _avaliar(texto: str, ambiente: Mapping[str, Any]) -> sp.Expr:
    _validar_expressao(texto, set(ambiente))
    try:
        return parse_expr(
            texto,
            local_dict={**FUNCOES, **ambiente},
            global_dict=dict(_GLOBAIS_PARSER),
            transformations=_TRANSFORMACOES,
        )
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise ModeloInvalido(f"não deu para calcular {texto!r}: {exc}") from exc


def _numero(valor: Any) -> sp.Expr:
    """Parâmetro -> número exato do SymPy (0.5 vira 1/2)."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float, str)):
        raise ModeloInvalido(f"parâmetro precisa ser número: {valor!r}")
    try:
        numero = sp.Rational(str(valor))
    except (TypeError, ValueError, sp.SympifyError) as exc:
        raise ModeloInvalido(f"parâmetro precisa ser número: {valor!r}") from exc
    if abs(numero) > MAX_CONSTANTE:
        raise ModeloInvalido(f"parâmetro grande demais: {valor!r}")
    return numero


# --------------------------------------------------------------------------- #
# Formatação
# --------------------------------------------------------------------------- #


def texto_numero(valor: sp.Expr, casas: int | None = None, aparar_zeros: bool = False) -> str:
    """Número em texto para o aluno: 3, −2, 9/2, (5 − √13)/2, 37,5."""
    if casas is not None:
        texto = f"{float(valor):.{casas}f}"
        if aparar_zeros and "." in texto:
            texto = texto.rstrip("0").rstrip(".")
        if texto.lstrip("-").strip("0.") == "":
            texto = texto.lstrip("-")  # evita "−0,00"
        return texto.replace(".", ",").replace("-", MENOS)

    valor = sp.nsimplify(sp.radsimp(valor))
    if valor.is_Rational:
        return str(valor).replace("-", MENOS)

    # Forma (p + k·√m) / q, que cobre as raízes de 2º grau.
    racional, irracional = valor.as_independent(sp.Pow, as_Add=True)
    k, raiz = irracional.as_independent(sp.Pow, as_Add=False)
    if not (
        racional.is_Rational
        and k.is_Rational
        and isinstance(raiz, sp.Pow)
        and raiz.exp == sp.S.Half
        and raiz.base.is_Integer
    ):
        return _texto_simbolico(valor)

    p, k = sp.Rational(racional), sp.Rational(k)
    q = sp.ilcm(p.q, k.q)
    p_int, k_int, m = int(p * q), int(k * q), int(raiz.base)
    raiz_txt = f"√{m}" if abs(k_int) == 1 else f"{abs(k_int)}√{m}"
    if p_int == 0:
        numerador = raiz_txt if k_int > 0 else f"{MENOS}{raiz_txt}"
    else:
        sinal = "+" if k_int > 0 else MENOS
        numerador = f"{p_int} {sinal} {raiz_txt}".replace("-", MENOS)
    if q == 1:
        return numerador
    if p_int != 0:
        numerador = f"({numerador})"
    return f"{numerador}/{q}"


def _texto_simbolico(valor: sp.Expr) -> str:
    """Fallback legível para o que não é fração nem raiz quadrada simples (ex.: 2π)."""
    texto = sp.sstr(valor)
    for de, para in (("sqrt", "√"), ("**", "^"), ("*", "·"), ("pi", "π"), ("-", MENOS)):
        texto = texto.replace(de, para)
    return texto


def _real(valor: sp.Expr) -> bool:
    return bool(valor.is_real) and bool(valor.is_finite)


def _texto_resposta(valores: list[sp.Expr], formato: Formato) -> str:
    """Valores calculados -> texto da alternativa (1 valor ou conjunto)."""
    def fmt(v: sp.Expr) -> str:
        texto = texto_numero(v, formato.casas, formato.aparar_zeros)
        if formato.sinal and v > 0 and texto.strip("0,") != "":  # não escreve "+0,00"
            texto = "+" + texto
        return formato.modelo.format(texto)

    if len(valores) == 1:
        if not _real(valores[0]):
            raise ModeloInvalido("resultado não é um número real")
        return fmt(valores[0])

    if not formato.unicos and not all(_real(v) for v in valores):
        raise ModeloInvalido("resultado não é um número real")  # par ordenado incompleto
    reais: list[sp.Expr] = []
    for v in valores:
        if _real(v) and (not formato.unicos or v not in reais):
            reais.append(v)
    if not reais:
        return formato.sem_solucao
    if formato.ordem == "abs":
        reais.sort(key=lambda v: (abs(float(v)), float(v)))
    elif formato.ordem == "crescente":
        reais.sort(key=float)
    return formato.envolver.format(formato.juntar.join(fmt(v) for v in reais))


class _FormatadorEnunciado(string.Formatter):
    """{x} mostra o número como no texto da alternativa; {x:2} fixa 2 casas (R$ {preco:2})."""

    def format_field(self, value: Any, format_spec: str) -> str:
        if not format_spec:
            return _texto_parametro(value)
        if not format_spec.isdigit():
            raise ValueError(f"formato desconhecido no enunciado: {format_spec!r}")
        return texto_numero(value, int(format_spec))


def _texto_parametro(valor: sp.Expr) -> str:
    """Número no enunciado: inteiros como estão, o resto com até 2 casas (3,25)."""
    return texto_numero(valor) if valor.is_Integer else texto_numero(valor, 2, True)


# --------------------------------------------------------------------------- #
# Validação e leitura de modelos
# --------------------------------------------------------------------------- #


def validar_modelo(modelo: ModeloQuestao) -> ModeloQuestao:
    """Confere a estrutura do modelo sem gerar questão. Levanta ModeloInvalido."""
    def falha(msg: str) -> ModeloInvalido:
        return ModeloInvalido(f"{modelo.id}: {msg}")

    if not 2 <= modelo.quantidade <= len(LETRAS):
        raise falha(f"quantidade precisa estar entre 2 e {len(LETRAS)}")
    if len({e.lacuna for e in modelo.erros}) < modelo.quantidade - 1:
        raise falha("faltam erros (lacunas distintas) para preencher as alternativas")

    if modelo.sem_calculo:
        if any(e.texto is None for e in modelo.erros):
            raise falha("modelo sem cálculo: todo erro precisa de `texto`")
        return modelo

    if not modelo.resposta:
        raise falha("falta `resposta`")
    for nome in (*modelo.parametros, *modelo.passos, *modelo.simbolos):
        if not nome.isidentifier() or nome.startswith("_") or nome in _NOMES_RESERVADOS:
            raise falha(f"nome inválido (reservado ou mal formado): {nome!r}")
    nomes = set(modelo.parametros) | set(modelo.simbolos)
    for nome, expr in modelo.passos.items():
        _validar_expressao(expr, nomes)
        nomes.add(nome)
    for expr in (*modelo.resposta, *modelo.restricoes):
        _validar_expressao(expr, nomes)
    if modelo.expressao:
        _validar_expressao(modelo.expressao, nomes)
    for erro in modelo.erros:
        desconhecidos = set(erro.passos) - set(modelo.passos)
        if desconhecidos:
            raise falha(f"erro {erro.lacuna!r} troca passos que não existem: {desconhecidos}")
        if not erro.passos and not erro.resposta:
            raise falha(f"erro {erro.lacuna!r} não muda nada na conta")
        for expr in (*erro.passos.values(), *(erro.resposta or ())):
            _validar_expressao(expr, nomes)
    return modelo


def _tupla(valor: Any) -> tuple[str, ...]:
    if valor is None:
        return ()
    return (valor,) if isinstance(valor, str) else tuple(valor)


def modelo_de_dict(dados: Mapping[str, Any]) -> ModeloQuestao:
    """Monta e valida um modelo a partir de JSON (catálogo, banco, tela da professora)."""
    try:
        modelo = _modelo_de_dict(dados)
    except ModeloInvalido:
        raise
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ModeloInvalido(f"modelo mal formado ({type(exc).__name__}: {exc})") from exc
    return validar_modelo(modelo)


def _modelo_de_dict(dados: Mapping[str, Any]) -> ModeloQuestao:
    erros = tuple(
        Erro(
            lacuna=e["lacuna"],
            habilidade_base=e.get("habilidade_base"),
            descricao=e.get("descricao", ""),
            passos=dict(e.get("passos", {})),
            resposta=_tupla(e.get("resposta")) or None,
            texto=e.get("texto"),
        )
        for e in dados.get("erros", ())
    )
    modelo = ModeloQuestao(
        id=dados["id"],
        materia=dados["materia"],
        habilidade_id=dados["habilidade_id"],
        enunciado=dados.get("enunciado", ""),
        parametros=dict(dados.get("parametros", {})),
        passos=dict(dados.get("passos", {})),
        resposta=_tupla(dados.get("resposta")),
        erros=erros,
        restricoes=_tupla(dados.get("restricoes")),
        expressao=dados.get("expressao"),
        simbolos=_tupla(dados.get("simbolos", ("x",))),
        formato=Formato(**dados.get("formato", {})),
        quantidade=dados.get("quantidade", 4),
        texto_correto=dados.get("texto_correto"),
        exemplo=dict(dados.get("exemplo", {})),
    )
    if not isinstance(modelo.quantidade, int) or isinstance(modelo.quantidade, bool):
        raise ModeloInvalido(f"quantidade precisa ser inteiro: {modelo.quantidade!r}")
    return modelo


# --------------------------------------------------------------------------- #
# Geração
# --------------------------------------------------------------------------- #


def _sortear(spec: Any, rng: random.Random) -> Any:
    if not isinstance(spec, Mapping):
        return spec
    try:
        if "opcoes" in spec:
            return rng.choice(list(spec["opcoes"]))
        exceto = set(spec.get("exceto", ()))
        candidatos = [v for v in range(spec["de"], spec["ate"] + 1, spec.get("passo", 1)) if v not in exceto]
    except (KeyError, TypeError, ValueError, IndexError) as exc:
        raise ModeloInvalido(f"sorteio mal definido: {spec!r}") from exc
    if not candidatos:
        raise ModeloInvalido(f"faixa de sorteio vazia: {spec!r}")
    return rng.choice(candidatos)


def _calcular(modelo: ModeloQuestao, base: Mapping[str, Any], erro: Erro | None) -> tuple[dict, list]:
    """Executa os passos (com o passo errado, se houver) e devolve (ambiente, resposta)."""
    ambiente = dict(base)
    trocas = erro.passos if erro else {}
    for nome, expr in modelo.passos.items():
        ambiente[nome] = _avaliar(trocas.get(nome, expr), ambiente)
    resposta = erro.resposta if erro and erro.resposta else modelo.resposta
    return ambiente, [_avaliar(expr, ambiente) for expr in resposta]


def _montar(modelo: ModeloQuestao, valores: Mapping[str, Any], rng: random.Random) -> QuestaoGerada:
    base = {s: sp.Symbol(s) for s in modelo.simbolos}
    base.update({nome: _numero(v) for nome, v in valores.items()})

    candidatos: list[tuple[Erro, str]] = []
    no_enunciado: dict[str, sp.Expr] = {n: base[n] for n in valores}
    if modelo.sem_calculo:
        correta = modelo.texto_correto
        candidatos = [(e, e.texto) for e in modelo.erros]
        expressao = None
    else:
        ambiente, resposta = _calcular(modelo, base, None)
        for restricao in modelo.restricoes:
            try:
                satisfeita = bool(_avaliar(restricao, ambiente))
            except TypeError as exc:  # comparação que o SymPy não decide (ex.: com ∞)
                raise ModeloInvalido(f"restrição indecidível: {restricao}") from exc
            if not satisfeita:
                raise ModeloInvalido(f"restrição não satisfeita: {restricao}")
        correta = _texto_resposta(resposta, modelo.formato)
        no_enunciado.update(
            {n: ambiente[n] for n in modelo.passos if getattr(ambiente[n], "is_number", False) and _real(ambiente[n])}
        )
        for erro in modelo.erros:
            try:
                candidatos.append((erro, _texto_resposta(_calcular(modelo, base, erro)[1], modelo.formato)))
            except ModeloInvalido:
                continue  # esse erro não se aplica a esses números (ex.: divisão por zero)
        expressao = sp.sstr(_avaliar(modelo.expressao, ambiente)) if modelo.expressao else None

    # Uma alternativa por lacuna, na ordem do modelo; erros repetidos da mesma lacuna
    # são variantes de reserva, usadas quando a primeira colide com outra alternativa.
    escolhidas = [(correta, None)]
    usados, lacunas = {correta}, set()
    for erro, texto in candidatos:
        if len(escolhidas) == modelo.quantidade:
            break
        if texto in usados or erro.lacuna in lacunas:
            continue
        escolhidas.append((texto, erro))
        usados.add(texto)
        lacunas.add(erro.lacuna)
    if len(escolhidas) < modelo.quantidade:
        raise ModeloInvalido(f"só {len(escolhidas)} alternativas distintas")

    rng.shuffle(escolhidas)
    alternativas = tuple(
        Alternativa(
            id=letra,
            texto=texto,
            lacuna=erro.lacuna if erro else None,
            habilidade_base=erro.habilidade_base if erro else None,
            descricao=erro.descricao if erro else "",
        )
        for letra, (texto, erro) in zip(LETRAS, escolhidas)
    )
    try:
        enunciado = _FormatadorEnunciado().vformat(modelo.enunciado, (), no_enunciado)
    except (KeyError, IndexError, ValueError) as exc:
        raise ModeloInvalido(f"enunciado usa parâmetro desconhecido: {exc}") from exc
    return QuestaoGerada(
        modelo_id=modelo.id,
        materia=modelo.materia,
        habilidade_id=modelo.habilidade_id,
        enunciado=enunciado,
        expressao=expressao,
        valores=dict(valores),
        alternativas=alternativas,
    )


def gerar_questao(
    modelo: ModeloQuestao,
    valores: Mapping[str, Any] | None = None,
    rng: random.Random | None = None,
) -> QuestaoGerada:
    """Gera a questão. `valores` fixa parâmetros (ex.: os a, b, c da professora);
    os que faltarem são sorteados até a questão render alternativas distintas."""
    rng = rng or random.SystemRandom()
    fixos = dict(valores or {})
    desconhecidos = set(fixos) - set(modelo.parametros)
    if desconhecidos:
        raise ModeloInvalido(f"{modelo.id}: parâmetros desconhecidos {desconhecidos}")

    sorteia = any(isinstance(spec, Mapping) for nome, spec in modelo.parametros.items() if nome not in fixos)
    ultimo: ModeloInvalido | None = None
    for _ in range(TENTATIVAS_SORTEIO if sorteia else 1):
        escolhidos = {
            nome: fixos[nome] if nome in fixos else _sortear(spec, rng)
            for nome, spec in modelo.parametros.items()
        }
        try:
            return _montar(modelo, escolhidos, rng)
        except ModeloInvalido as exc:
            ultimo = exc
    raise ModeloInvalido(f"{modelo.id}: {ultimo}")
