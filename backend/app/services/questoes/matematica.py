"""Matemática: conteúdos básicos da BNCC e modelos de questão.

Foco nos conteúdos introdutórios que mais geram lacunas e travam o resto do
currículo: valor posicional, as quatro operações, frações, decimais,
porcentagem, números negativos, potências, proporção, equação do 1º grau e
medidas. As exceções são ``bhaskara`` e ``funcao_2grau``, a questão-alvo da
demo (caso da Ana), cujos erros apontam de volta para esses conteúdos básicos.

Os ids ``funcao_2grau``, ``bhaskara``, ``regra_sinais``, ``potencias`` e
``fracoes`` e as lacunas ``sinal_menos_b``, ``delta_sinal`` e ``divide_so_raiz``
são os mesmos do CONTRATO.md e do app (``app/src/api.ts``, ``data/demo.ts``).

Os códigos em ``bncc`` são habilidades oficiais da BNCC (MEC). Este arquivo é só
dado: quem executa é o motor (``motor.py``), via ``catalogo.py``.

Como ler um modelo:
- ``calc(...)``: questão com conta. Cada erro é ``(lacuna, habilidade_base,
  descrição, conta_errada)``. ``conta_errada`` é a resposta a que o aluno chega
  cometendo aquele erro (texto) ou um ``{passo: conta}`` que troca um passo.
- ``texto(...)``: questão sem conta, com as alternativas prontas.
``habilidade_base`` é o conteúdo que o aluno precisa revisar (um id daqui ou de
português); o catálogo confere que ele existe.
"""

from __future__ import annotations

from typing import Any

MATERIA = "matematica"
CONTEUDOS: list[dict[str, Any]] = []
MODELOS: list[dict[str, Any]] = []


def _anos(anos: str) -> tuple[str, list[int]]:
    if anos == "EM":
        return "EM", [1, 2, 3]
    inicio, _, fim = anos.partition("-")
    return "EF", list(range(int(inicio), int(fim or inicio) + 1))


def conteudo(id: str, titulo: str, anos: str, unidade: str, bncc: str, *prerequisitos: str) -> None:
    etapa, lista = _anos(anos)
    CONTEUDOS.append({
        "id": id, "materia": MATERIA, "titulo": titulo, "etapa": etapa, "anos": lista,
        "unidade": unidade, "bncc": bncc.split(), "prerequisitos": list(prerequisitos),
    })


def _proximo_id(habilidade: str) -> str:
    return f"{habilidade}_{sum(m['habilidade_id'] == habilidade for m in MODELOS) + 1}"


def calc(habilidade: str, enunciado: str, parametros: dict, resposta: Any, erros: list[tuple], **extra: Any) -> None:
    lista = []
    for lacuna, base, descricao, conta in erros:
        erro = {"lacuna": lacuna, "habilidade_base": base, "descricao": descricao}
        erro["passos" if isinstance(conta, dict) else "resposta"] = conta
        lista.append(erro)
    MODELOS.append({
        "id": _proximo_id(habilidade), "materia": MATERIA, "habilidade_id": habilidade,
        "enunciado": enunciado, "parametros": parametros, "resposta": resposta, "erros": lista, **extra,
    })


def texto(habilidade: str, enunciado: str, correta: str, erros: list[tuple]) -> None:
    MODELOS.append({
        "id": _proximo_id(habilidade), "materia": MATERIA, "habilidade_id": habilidade,
        "enunciado": enunciado, "texto_correto": correta,
        "erros": [{"lacuna": l, "habilidade_base": b, "descricao": d, "texto": t} for l, b, d, t in erros],
    })


def faixa(de: int, ate: int, **extra: Any) -> dict[str, Any]:
    return {"de": de, "ate": ate, **extra}


def opcoes(*valores: Any) -> dict[str, Any]:
    return {"opcoes": list(valores)}


def unidade(sufixo: str = "", casas: int | None = None) -> dict[str, Any]:
    formato: dict[str, Any] = {"modelo": f"{{}} {sufixo}" if sufixo else "{}"}
    if casas is not None:
        formato.update(casas=casas, aparar_zeros=True)
    return formato


REAIS = {"modelo": "R$ {}", "casas": 2}
X = {"modelo": "x = {}"}


# =========================================================================== #
# CONTEÚDOS
# =========================================================================== #
conteudo("sistema_numeracao_decimal", "Sistema de numeração decimal: valor posicional, composição e decomposição",
         "1-5", "Números",
         "EF01MA05 EF01MA07 EF02MA01 EF02MA04 EF03MA01 EF03MA02 EF04MA01 EF04MA02 EF05MA01")
conteudo("adicao_subtracao", "Adição e subtração (com reagrupamento)", "1-4", "Números",
         "EF01MA08 EF02MA05 EF02MA06 EF03MA03 EF03MA05 EF03MA06 EF04MA03 EF04MA04",
         "sistema_numeracao_decimal")
conteudo("multiplicacao", "Multiplicação: tabuada, parcelas iguais e algoritmo", "2-4", "Números",
         "EF02MA07 EF02MA08 EF03MA07 EF04MA06", "adicao_subtracao")
conteudo("divisao", "Divisão: repartir, quociente e resto", "3-4", "Números",
         "EF03MA08 EF03MA09 EF04MA07 EF04MA13", "multiplicacao")
conteudo("expressoes_numericas", "Expressões numéricas e ordem das operações", "6", "Números",
         "EF06MA03", "multiplicacao", "divisao")
conteudo("multiplos_divisores", "Múltiplos, divisores, números primos, MMC e MDC", "6-7", "Números",
         "EF06MA05 EF06MA06 EF07MA01", "divisao")
conteudo("fracoes_nocao", "Frações: parte-todo, leitura e fração de uma quantidade", "4-6", "Números",
         "EF04MA09 EF05MA03 EF06MA09", "divisao")
conteudo("fracoes_equivalentes", "Frações equivalentes, simplificação e comparação", "5-7", "Números",
         "EF05MA04 EF05MA05 EF06MA07 EF07MA08", "fracoes_nocao", "multiplos_divisores")
conteudo("fracoes", "Operações com frações", "6-7", "Números", "EF06MA10 EF07MA12",
         "fracoes_equivalentes")
conteudo("numeros_decimais", "Números decimais: leitura, valor posicional e operações", "4-6", "Números",
         "EF04MA10 EF05MA02 EF05MA07 EF05MA08 EF06MA01 EF06MA11", "sistema_numeracao_decimal", "fracoes_nocao")
conteudo("porcentagem", "Porcentagem: cálculo, acréscimo e desconto", "5-7", "Números",
         "EF05MA06 EF06MA13 EF07MA02", "fracoes_nocao", "numeros_decimais")
conteudo("regra_sinais", "Números inteiros: reta numérica e operações (regra de sinais)", "7", "Números",
         "EF07MA03 EF07MA04", "adicao_subtracao", "multiplicacao")
conteudo("potencias", "Potenciação e raiz quadrada", "8-9", "Números", "EF08MA01 EF08MA02 EF09MA03",
         "multiplicacao", "regra_sinais")
conteudo("proporcionalidade", "Proporcionalidade direta e inversa (regra de três)", "5-9", "Álgebra",
         "EF05MA12 EF07MA17 EF08MA12 EF08MA13 EF09MA08", "multiplicacao", "divisao", "fracoes_nocao")
conteudo("linguagem_algebrica", "Linguagem algébrica: variável e valor numérico", "7-8", "Álgebra",
         "EF07MA13 EF08MA06", "expressoes_numericas", "regra_sinais")
conteudo("equacao_1grau", "Equação do 1º grau", "7", "Álgebra", "EF07MA18",
         "linguagem_algebrica", "regra_sinais")
conteudo("medidas", "Medidas e conversão de unidades (comprimento, massa, capacidade, tempo)", "3-7",
         "Grandezas e medidas", "EF03MA19 EF03MA20 EF03MA22 EF04MA20 EF04MA22 EF05MA19 EF06MA24 EF07MA29",
         "multiplicacao", "numeros_decimais")
conteudo("perimetro_area", "Perímetro e área de figuras planas", "4-7", "Grandezas e medidas",
         "EF04MA20 EF04MA21 EF05MA20 EF06MA29 EF07MA31", "multiplicacao", "medidas")
# Questão-alvo da demo: os erros dela levam de volta aos conteúdos básicos acima.
# Os pré-requisitos diretos de funcao_2grau são os mesmos que o app mostra.
conteudo("bhaskara", "Fórmula de Bhaskara: Δ = b² − 4ac e x = (−b ± √Δ) / 2a", "9", "Álgebra", "EF09MA09",
         "regra_sinais", "potencias", "fracoes", "equacao_1grau")
conteudo("funcao_2grau", "Função do 2º grau: raízes", "EM", "Números e Álgebra",
         "EM13MAT302 EM13MAT402", "potencias", "regra_sinais", "fracoes", "bhaskara")


# =========================================================================== #
# MODELOS — Sistema de numeração decimal
# =========================================================================== #
calc("sistema_numeracao_decimal", "Qual é o valor do algarismo das dezenas no número {n}?",
     {"n": faixa(102, 998)}, "dezenas * 10", [
         ("algarismo_sem_valor", "sistema_numeracao_decimal",
          "Deu só o algarismo, sem o valor da posição que ele ocupa.", "dezenas"),
         ("total_de_dezenas", "sistema_numeracao_decimal", "Contou todas as dezenas do número.", "floor(n / 10)"),
         ("confundiu_posicao", "sistema_numeracao_decimal", "Confundiu dezenas com centenas.",
          "floor(n / 100) * 100"),
     ], passos={"dezenas": "floor(n / 10) % 10"}, restricoes=("dezenas > 0",))
calc("sistema_numeracao_decimal", "Que número tem {c} centenas, {d} dezenas e {u} unidades?",
     {"c": faixa(1, 9), "d": faixa(0, 9), "u": faixa(1, 9)}, "100*c + 10*d + u", [
         ("somou_algarismos", "sistema_numeracao_decimal", "Somou os algarismos em vez de compor o número.",
          "c + d + u"),
         ("inverteu_ordens", "sistema_numeracao_decimal", "Escreveu as ordens ao contrário.", "100*u + 10*d + c"),
         ("desceu_ordens", "sistema_numeracao_decimal",
          "Desceu cada ordem uma casa: centenas viraram dezenas e dezenas viraram unidades.", "10*c + d + u"),
     ], restricoes=("Ne(c, u)",))
calc("sistema_numeracao_decimal", "Qual número vem logo depois de {n}?", {"n": opcoes(99, 199, 299, 499, 999, 1099)},
     "n + 1", [
         ("nao_trocou_ordem", "sistema_numeracao_decimal",
          "Escreveu o '10' ao lado em vez de trocar de ordem (99 virou 910).", "(n - 9) / 10 * 100 + 10"),
         ("antecessor", "sistema_numeracao_decimal", "Deu o número que vem antes.", "n - 1"),
         ("pulou_dezena", "sistema_numeracao_decimal", "Somou uma dezena em vez de uma unidade.", "n + 10"),
     ])

# --- Adição e subtração ------------------------------------------------------ #
calc("adicao_subtracao", "Quanto é {a} + {b}?", {"a": faixa(15, 69), "b": faixa(15, 29)}, "a + b", [
    ("esqueceu_vai_um", "sistema_numeracao_decimal", "Esqueceu o 'vai um' das unidades para as dezenas.",
     "a + b - 10"),
    ("subtraiu", "adicao_subtracao", "Fez subtração em vez de adição.", "a - b"),
    ("vai_um_duas_vezes", "sistema_numeracao_decimal", "Contou o 'vai um' duas vezes.", "a + b + 10"),
], restricoes=("a % 10 + b % 10 >= 10",))
calc("adicao_subtracao", "Quanto é {a} − {b}?", {"a": faixa(31, 98), "b": faixa(12, 29)}, "a - b", [
    ("menor_do_maior", "sistema_numeracao_decimal",
     "Nas unidades, tirou o menor do maior em vez de emprestar uma dezena.",
     "Abs(a % 10 - b % 10) + 10*(floor(a/10) - floor(b/10))"),
    ("esqueceu_emprestimo", "sistema_numeracao_decimal",
     "Emprestou a dezena mas esqueceu de tirá-la da casa das dezenas.", "a - b + 10"),
    ("somou", "adicao_subtracao", "Somou em vez de subtrair.", "a + b"),
], restricoes=("a % 10 < b % 10",))
calc("adicao_subtracao", "Quanto é {a} − {b}?", {"c": faixa(2, 9), "b": faixa(11, 99)}, "a - b", [
    ("menor_do_maior", "sistema_numeracao_decimal",
     "Nas casas com zero, tirou o menor do maior em vez de emprestar (300 − 47 virou 347).", "a + b"),
    ("esqueceu_centena", "sistema_numeracao_decimal", "Emprestou, mas esqueceu de tirar 1 da centena.",
     "a - b + 100"),
    ("esqueceu_dezena", "sistema_numeracao_decimal", "Emprestou, mas esqueceu de tirar 1 da dezena.",
     "a - b + 10"),
], passos={"a": "100 * c"}, restricoes=("Ne(b % 10, 0)",))
calc("adicao_subtracao", "Ana tinha {a} figurinhas e ganhou {b} do irmão. Depois deu {c} para a prima. Com quantas ficou?",
     {"a": faixa(20, 60), "b": faixa(5, 30), "c": faixa(3, 15)}, "a + b - c", [
         ("ignorou_ultima", "adicao_subtracao", "Fez só a primeira operação.", "a + b"),
         ("somou_tudo", "adicao_subtracao", "Somou tudo, sem perceber que 'deu' é tirar.", "a + b + c"),
         ("subtraiu_tudo", "adicao_subtracao", "Achou que 'ganhou' também é tirar.", "a - b - c"),
     ])

# --- Multiplicação ----------------------------------------------------------- #
calc("multiplicacao", "Quanto é {a} × {b}?", {"a": faixa(3, 9), "b": faixa(3, 9)}, "a * b", [
    ("somou", "adicao_subtracao", "Somou em vez de multiplicar.", "a + b"),
    ("parcela_a_mais", "multiplicacao", "Somou uma parcela a mais na tabuada.", "a * (b + 1)"),
    ("parcela_a_menos", "multiplicacao", "Somou uma parcela a menos na tabuada.", "a * (b - 1)"),
])
calc("multiplicacao", "Há {g} caixas com {n} lápis em cada uma. Quantos lápis há ao todo?",
     {"g": faixa(3, 9), "n": faixa(4, 12)}, "g * n", [
         ("somou", "adicao_subtracao", "Somou o número de caixas e de lápis.", "g + n"),
         ("uma_caixa", "multiplicacao", "Contou os lápis de uma caixa só.", "n"),
         ("caixa_a_mais", "multiplicacao", "Contou uma caixa a mais.", "(g + 1) * n"),
     ])
calc("multiplicacao", "Quanto é {a} × {b}?", {"a": faixa(12, 49), "b": faixa(3, 9)}, "a * b", [
    ("esqueceu_reserva", "multiplicacao", "Esqueceu de somar a reserva (o 'vai') na dezena.",
     "(a % 10 * b) % 10 + 10 * (floor(a / 10) * b)"),
    ("so_unidade", "sistema_numeracao_decimal", "Multiplicou só o algarismo das unidades.",
     "(a % 10) * b + floor(a / 10) * 10"),
    ("somou", "adicao_subtracao", "Somou em vez de multiplicar.", "a + b"),
], restricoes=("(a % 10) * b >= 10",))
calc("multiplicacao", "Quanto é {a} × {b}?", {"a": faixa(11, 39), "b": faixa(11, 29)}, "a * b", [
    ("esqueceu_deslocar", "sistema_numeracao_decimal",
     "Na segunda linha da conta, esqueceu de deslocar uma casa (multiplicar pela dezena).",
     "a * (b % 10) + a * floor(b / 10)"),
    ("so_correspondentes", "multiplicacao", "Multiplicou unidade com unidade e dezena com dezena.",
     "(a % 10)*(b % 10) + 100*floor(a/10)*floor(b/10)"),
    ("somou", "adicao_subtracao", "Somou os números.", "a + b"),
], restricoes=("Ne(b % 10, 0)", "Ne(a % 10, 0)"))

# --- Divisão ----------------------------------------------------------------- #
calc("divisao", "{total} figurinhas foram repartidas igualmente entre {n} crianças. Quantas cada uma ganhou?",
     {"n": faixa(2, 9), "q": faixa(3, 12)}, "q", [
         ("subtraiu", "adicao_subtracao", "Subtraiu em vez de dividir.", "total - n"),
         ("multiplicou", "multiplicacao", "Multiplicou em vez de dividir.", "total * n"),
         ("divisor_como_resposta", "divisao", "Deu o número de crianças como resposta.", "n"),
         ("somou", "adicao_subtracao", "Somou em vez de dividir.", "total + n"),
     ], passos={"total": "n * q"})
calc("divisao", "Qual é o resto da divisão de {a} por {b}?", {"a": faixa(20, 99), "b": faixa(3, 9)}, "a % b", [
    ("deu_quociente", "divisao", "Deu o quociente em vez do resto.", "floor(a / b)"),
    ("quanto_falta", "divisao", "Calculou quanto falta para a próxima divisão exata.", "b - a % b"),
    ("achou_exata", "divisao", "Achou que a divisão era exata (resto zero).", "0"),
], restricoes=("Ne(a % b, 0)", "Ne(2 * (a % b), b)"))
calc("divisao", "Quanto é {a} ÷ {b}?", {"b": faixa(2, 4), "q1": faixa(1, 4), "q2": faixa(1, 4)}, "q", [
    ("esqueceu_zero", "sistema_numeracao_decimal",
     "Esqueceu o zero no quociente quando a dezena não dava para dividir (618 ÷ 6 virou 13).", "10*q1 + q2"),
    ("subtraiu", "adicao_subtracao", "Subtraiu em vez de dividir.", "a - b"),
    ("multiplicou", "multiplicacao", "Multiplicou em vez de dividir.", "a * b"),
], passos={"q": "100*q1 + q2", "a": "b * q"}, restricoes=("b*q1 < 10", "b*q2 < 10"))
calc("divisao", "Uma van leva {c} pessoas. Quantas vans são necessárias para levar {p} pessoas?",
     {"c": faixa(6, 15), "k": faixa(2, 6), "sobra": faixa(1, 5)}, "k + 1", [
         ("ignorou_resto", "divisao", "Ignorou o resto: as pessoas que sobram também precisam de van.", "k"),
         ("deu_o_resto", "divisao", "Deu o resto da divisão.", "sobra"),
         ("multiplicou", "multiplicacao", "Multiplicou em vez de dividir.", "p * c"),
     ], passos={"p": "c * k + sobra"}, restricoes=("sobra < c", "Ne(sobra, k)", "Ne(sobra, k + 1)"))

# --- Expressões numéricas ---------------------------------------------------- #
calc("expressoes_numericas", "Quanto vale {a} + {b} × {c}?", {"a": faixa(2, 20), "b": faixa(2, 9), "c": faixa(2, 9)},
     "a + b * c", [
         ("esquerda_para_direita", "expressoes_numericas",
          "Fez as contas da esquerda para a direita, sem a multiplicação primeiro.", "(a + b) * c"),
         ("trocou_operacoes", "expressoes_numericas", "Trocou as operações de lugar.", "a * b + c"),
         ("somou_tudo", "adicao_subtracao", "Somou todos os números.", "a + b + c"),
     ])
calc("expressoes_numericas", "Quanto vale ({a} + {b}) × {c} − {d}?",
     {"a": faixa(2, 9), "b": faixa(2, 9), "c": faixa(2, 6), "d": faixa(1, 9)}, "(a + b) * c - d", [
         ("ignorou_parenteses", "expressoes_numericas", "Ignorou os parênteses.", "a + b * c - d"),
         ("subtraiu_antes", "expressoes_numericas", "Subtraiu antes de multiplicar.", "(a + b) * (c - d)"),
         ("esqueceu_subtracao", "expressoes_numericas", "Esqueceu a última operação.", "(a + b) * c"),
     ], restricoes=("Ne(c, d)",))
calc("expressoes_numericas", "Quanto vale {a} − {b} ÷ {c}?", {"a": faixa(10, 40), "c": faixa(2, 5), "k": faixa(2, 6)},
     "a - b / c", [
         ("esquerda_para_direita", "expressoes_numericas", "Subtraiu antes de dividir.", "(a - b) / c"),
         ("ignorou_divisao", "expressoes_numericas", "Esqueceu a divisão.", "a - b"),
         ("dividiu_o_errado", "divisao", "Dividiu o primeiro número em vez do segundo.", "a / c - b"),
     ], passos={"b": "c * k"}, formato=unidade(casas=2), restricoes=("a > b",))

# --- Múltiplos e divisores --------------------------------------------------- #
calc("multiplos_divisores", "Qual é o {k}º múltiplo positivo de {n}? (o 1º é o próprio {n})",
     {"n": faixa(3, 12), "k": faixa(3, 9)}, "n * k", [
         ("somou", "adicao_subtracao", "Somou em vez de multiplicar.", "n + k"),
         ("comecou_do_zero", "multiplos_divisores", "Começou a contar do zero.", "n * (k - 1)"),
         ("pulou_um", "multiplos_divisores", "Pulou um múltiplo na contagem.", "n * (k + 1)"),
     ])
calc("multiplos_divisores", "Qual é o MMC de {a} e {b}?", {"a": faixa(4, 12), "b": faixa(6, 18)}, "lcm(a, b)", [
    ("multiplicou_direto", "multiplos_divisores", "Multiplicou os números sem ver os fatores em comum.", "a * b"),
    ("confundiu_com_mdc", "multiplos_divisores", "Calculou o MDC em vez do MMC.", "gcd(a, b)"),
    ("somou", "adicao_subtracao", "Somou os números.", "a + b"),
], restricoes=("gcd(a, b) > 1", "Ne(a, b)", "Ne(lcm(a, b), Max(a, b))"))
calc("multiplos_divisores", "Qual é o MDC de {a} e {b}?", {"a": faixa(8, 40), "b": faixa(12, 60)}, "gcd(a, b)", [
    ("confundiu_com_mmc", "multiplos_divisores", "Calculou o MMC em vez do MDC.", "lcm(a, b)"),
    ("pegou_menor", "multiplos_divisores", "Achou que o MDC é sempre o menor número.", "Min(a, b)"),
    ("primos_entre_si", "multiplos_divisores", "Achou que os números não têm divisor em comum.", "1"),
], restricoes=("gcd(a, b) > 1", "gcd(a, b) < Min(a, b)"))
texto("multiplos_divisores", "Qual destes números é primo?", "13", [
    ("acha_1_primo", "multiplos_divisores", "Achou que 1 é primo (ele tem um divisor só).", "1"),
    ("impar_e_primo", "multiplos_divisores", "Achou que todo número ímpar é primo (9 = 3 × 3).", "9"),
    ("nao_testou_3", "divisao", "Não testou a divisão por 3 (51 = 3 × 17).", "51"),
])

# --- Frações: noção ---------------------------------------------------------- #
calc("fracoes_nocao", "Uma pizza foi cortada em {d} pedaços iguais e João comeu {n}. Que fração da pizza ele comeu?",
     {"d": faixa(3, 12), "n": faixa(1, 11)}, "n / d", [
         ("inverteu", "fracoes_nocao", "Inverteu numerador e denominador.", "d / n"),
         ("parte_que_sobrou", "fracoes_nocao", "Deu a fração que sobrou, não a que foi comida.", "(d - n) / d"),
         ("comparou_partes", "fracoes_nocao", "Comparou o que comeu com o que sobrou, não com o todo.",
          "n / (d - n)"),
     ], restricoes=("n < d", "Eq(gcd(n, d), 1)", "Ne(2*n, d)"))
calc("fracoes_nocao", "Quanto é {n}/{d} de {total}?", {"n": faixa(2, 5), "d": faixa(3, 8), "k": faixa(2, 10)},
     "n * k", [
         ("so_dividiu", "fracoes_nocao", "Dividiu pelo denominador e esqueceu de multiplicar.", "k"),
         ("so_multiplicou", "fracoes_nocao", "Multiplicou pelo numerador sem dividir.", "total * n"),
         ("subtraiu", "adicao_subtracao", "Subtraiu o numerador do total.", "total - n"),
     ], passos={"total": "d * k"}, restricoes=("n < d", "Eq(gcd(n, d), 1)"))
calc("fracoes_nocao", "Qual é a metade de {total}?", {"n": faixa(4, 50)}, "n", [
    ("calculou_dobro", "multiplicacao", "Calculou o dobro em vez da metade.", "total * 2"),
    ("tirou_dois", "adicao_subtracao", "Tirou 2 em vez de dividir por 2.", "total - 2"),
    ("terca_parte", "fracoes_nocao", "Calculou a terça parte.", "total / 3"),
], passos={"total": "2 * n"}, formato=unidade(casas=2))
texto("fracoes_nocao", "Numa fração, o que indica o denominador (o número de baixo)?",
      "Em quantas partes iguais o inteiro foi dividido", [
          ("confunde_com_numerador", "fracoes_nocao", "Confundiu com o numerador.", "Quantas partes foram tomadas"),
          ("tamanho_da_parte", "fracoes_nocao", "Achou que denominador maior dá parte maior.",
           "O tamanho de cada parte: quanto maior, maior a parte"),
          ("sem_relacao", "fracoes_nocao", "Não relacionou o denominador com a divisão do todo.",
           "Quantos inteiros existem"),
      ])

# --- Frações equivalentes ---------------------------------------------------- #
calc("fracoes_equivalentes", "Complete para as frações serem equivalentes: {a}/{b} = x/{novo}. Qual é x?",
     {"a": faixa(1, 8), "b": faixa(2, 9), "k": faixa(2, 6)}, "a * k", [
         ("somou_diferenca", "fracoes_equivalentes",
          "Somou ao numerador o que foi somado ao denominador, em vez de multiplicar.", "a + novo - b"),
         ("manteve_numerador", "fracoes_equivalentes", "Mudou só o denominador.", "a"),
         ("multiplicou_pelo_denominador", "fracoes_equivalentes", "Multiplicou pelo denominador novo.",
          "a * novo"),
     ], passos={"novo": "b * k"}, restricoes=("a < b", "Eq(gcd(a, b), 1)"))
calc("fracoes_equivalentes", "Qual a forma mais simples (irredutível) da fração {p}/{q}?",
     {"a": faixa(1, 8), "b": faixa(2, 9), "k": faixa(2, 6)}, "p / q", [
         ("dividiu_so_um", "fracoes_equivalentes", "Dividiu só o numerador pelo fator comum.", "a / q"),
         ("subtraiu", "fracoes_equivalentes", "Subtraiu o mesmo número em cima e embaixo.", "(p - k) / (q - k)"),
         ("inverteu", "fracoes_nocao", "Inverteu a fração.", "q / p"),
     ], passos={"p": "a * k", "q": "b * k"}, restricoes=("a < b", "Eq(gcd(a, b), 1)", "p > k"))
texto("fracoes_equivalentes", "Qual fração é maior: 1/3 ou 1/5?", "1/3", [
    ("denominador_maior", "fracoes_nocao", "Achou que denominador maior significa fração maior.", "1/5"),
    ("iguais", "fracoes_equivalentes", "Achou que, com o mesmo numerador, as frações são iguais.", "São iguais"),
    ("nao_compara", "fracoes_equivalentes", "Achou que não dá para comparar frações diferentes.",
     "Não dá para comparar"),
])

# --- Operações com frações --------------------------------------------------- #
calc("fracoes", "Quanto é {a}/{b} + {c}/{d}?", {"a": faixa(1, 5), "b": faixa(2, 7), "c": faixa(1, 5), "d": faixa(2, 7)},
     "a/b + c/d", [
         ("somou_tudo", "fracoes_equivalentes", "Somou numeradores e denominadores.", "(a + c)/(b + d)"),
         ("multiplicou_denominadores", "multiplos_divisores",
          "Multiplicou os denominadores mas não ajustou os numeradores.", "(a + c)/(b * d)"),
         ("multiplicou", "fracoes", "Multiplicou as frações em vez de somar.", "(a * c)/(b * d)"),
     ], restricoes=("a < b", "c < d", "Ne(b, d)", "Eq(gcd(a, b), 1)", "Eq(gcd(c, d), 1)"))
calc("fracoes", "Quanto vale ({p} + {q}) / {r}?", {"p": faixa(1, 9), "q": faixa(1, 9), "r": faixa(2, 5)},
     "(p + q) / r", [
         ("divide_so_segundo", "fracoes", "Dividiu só o segundo termo do numerador.", "p + q/r"),
         ("esqueceu_dividir", "fracoes", "Somou o numerador e esqueceu de dividir.", "p + q"),
         ("so_ultimo_termo", "fracoes", "Dividiu só o segundo termo e esqueceu o primeiro.", "q / r"),
         ("divide_so_primeiro", "fracoes", "Dividiu só o primeiro termo do numerador.", "p/r + q"),
         ("multiplicou", "fracoes", "Multiplicou pelo denominador em vez de dividir.", "(p + q) * r"),
     ], formato=unidade(casas=2))
calc("fracoes", "Quanto é {a}/{b} × {c}/{d}?", {"a": faixa(1, 5), "b": faixa(2, 7), "c": faixa(1, 5), "d": faixa(2, 7)},
     "(a*c)/(b*d)", [
         ("so_numeradores", "fracoes", "Multiplicou só os numeradores e manteve um denominador.", "(a*c)/b"),
         ("somou", "fracoes", "Somou em vez de multiplicar.", "a/b + c/d"),
         ("cruzou", "fracoes", "Multiplicou em cruz, como se fosse divisão.", "(a*d)/(b*c)"),
     ], restricoes=("a < b", "c < d", "Eq(gcd(a, b), 1)", "Eq(gcd(c, d), 1)", "Ne(a*d, b*c)", "Ne(b, d)"))
calc("fracoes", "Quanto é ({a}/{b}) ÷ ({c}/{d})?", {"a": faixa(1, 5), "b": faixa(2, 7), "c": faixa(1, 5), "d": faixa(2, 7)},
     "(a/b) / (c/d)", [
         ("multiplicou_sem_inverter", "fracoes", "Multiplicou sem inverter a segunda fração.", "(a*c)/(b*d)"),
         ("inverteu_primeira", "fracoes", "Inverteu a primeira fração em vez da segunda.", "(b/a) * (c/d)"),
         ("inverteu_as_duas", "fracoes", "Inverteu as duas frações.", "(b/a) * (d/c)"),
     ], restricoes=("a < b", "c < d", "Ne(a*d, b*c)", "Eq(gcd(a, b), 1)", "Eq(gcd(c, d), 1)"))

# --- Números decimais -------------------------------------------------------- #
calc("numeros_decimais", "Escreva {a} décimos e {b} centésimos como número decimal.",
     {"a": faixa(1, 9), "b": faixa(1, 9)}, "a/10 + b/100", [
         ("centesimo_como_decimo", "numeros_decimais", "Tratou os centésimos como décimos.", "a/10 + b/10"),
         ("trocou_casas", "numeros_decimais", "Trocou a casa dos décimos com a dos centésimos.", "a/100 + b/10"),
         ("juntou_sem_virgula", "sistema_numeracao_decimal", "Juntou os algarismos sem a vírgula.", "10*a + b"),
     ], formato=unidade(casas=2), restricoes=("Ne(a, b)",))
calc("numeros_decimais", "Quanto é {x} + {y}?", {"p": faixa(11, 99), "q": faixa(1, 9)}, "x + y", [
    ("nao_alinhou_virgula", "numeros_decimais", "Alinhou os números pela direita, sem alinhar a vírgula.",
     "p/10 + q/10"),
    ("tudo_centesimos", "numeros_decimais", "Tratou tudo como centésimos.", "(p + q)/100"),
    ("ignorou_virgula", "numeros_decimais", "Ignorou as vírgulas.", "p + q"),
], passos={"x": "p / 10", "y": "q / 100"}, formato=unidade(casas=2))
calc("numeros_decimais", "Quanto é {x} × {m}?", {"p": faixa(11, 99), "m": faixa(2, 9)}, "x * m", [
    ("esqueceu_virgula", "numeros_decimais", "Fez a conta e esqueceu de colocar a vírgula.", "p * m"),
    ("virgula_errada", "numeros_decimais", "Colocou a vírgula duas casas para a esquerda.", "p * m / 100"),
    ("somou", "adicao_subtracao", "Somou em vez de multiplicar.", "x + m"),
], passos={"x": "p / 10"}, formato=unidade(casas=2), restricoes=("Ne(p % 10, 0)",))
texto("numeros_decimais", "Qual número é maior: 0,5 ou 0,25?", "0,5", [
    ("mais_algarismos", "numeros_decimais", "Achou que mais algarismos depois da vírgula é número maior.",
     "0,25"),
    ("iguais", "numeros_decimais", "Achou que os dois valem o mesmo.", "São iguais"),
    ("comparou_como_inteiros", "sistema_numeracao_decimal", "Comparou 5 com 25 como se fossem inteiros.",
     "0,25, porque 25 é maior que 5"),
])

# --- Porcentagem ------------------------------------------------------------- #
calc("porcentagem", "Quanto é {pct}% de {n}?", {"pct": opcoes(10, 25, 50, 75), "k": faixa(1, 15)},
     "n * pct / 100", [
         ("subtraiu_porcentagem", "porcentagem", "Tirou o número da porcentagem do total.", "n - pct"),
         ("porcentagem_como_valor", "porcentagem", "Deu o próprio número da porcentagem.", "pct"),
         ("dividiu_por_dez", "numeros_decimais", "Dividiu por 10 em vez de por 100.", "n * pct / 10"),
     ], passos={"n": "20 * k"}, formato=unidade(casas=2))
calc("porcentagem", "Um tênis custa R$ {preco} e está com {pct}% de desconto. Quanto você paga?",
     {"preco": faixa(60, 400, passo=20), "pct": opcoes(10, 15, 20, 25, 30, 40)}, "preco - desconto", [
         ("parou_no_desconto", "porcentagem", "Calculou o desconto e parou: esse não é o preço final.",
          "desconto"),
         ("porcentagem_como_reais", "porcentagem", "Tirou a porcentagem como se fosse reais.", "preco - pct"),
         ("somou_desconto", "adicao_subtracao", "Somou o desconto em vez de subtrair.", "preco + desconto"),
     ], passos={"desconto": "preco * pct / 100"}, formato=REAIS)
calc("porcentagem", "Um salário de R$ {s} teve aumento de {pct}%. Qual o novo salário?",
     {"s": faixa(1200, 3000, passo=100), "pct": opcoes(5, 8, 10, 12, 15)}, "s * (1 + pct/100)", [
         ("deu_so_aumento", "porcentagem", "Deu só o valor do aumento.", "s * pct / 100"),
         ("somou_pct_como_reais", "porcentagem", "Somou a porcentagem como se fosse reais.", "s + pct"),
         ("calculou_desconto", "porcentagem", "Tirou a porcentagem em vez de somar.", "s * (1 - pct/100)"),
     ], formato=REAIS)
calc("porcentagem", "Numa turma de {t} alunos, {a} usam óculos. Que porcentagem da turma usa óculos?",
     {"t": opcoes(20, 25, 40, 50), "a": faixa(2, 18)}, "a / t * 100", [
         ("deu_quantidade", "porcentagem", "Deu a quantidade de alunos como se fosse porcentagem.", "a"),
         ("inverteu", "fracoes_nocao", "Dividiu o total pela parte.", "t / a * 100"),
         ("esqueceu_100", "numeros_decimais", "Fez a divisão e esqueceu de multiplicar por 100.", "a / t"),
     ], formato=unidade("%", 2), restricoes=("a < t",))

# --- Regra de sinais --------------------------------------------------------- #
calc("regra_sinais", "Se b = {b}, quanto vale −b?", {"b": faixa(-12, -2)}, "-b", [
    ("manteve_sinal", "regra_sinais", "Manteve o sinal: o oposto de um número negativo é positivo.", "b"),
    ("anulou", "regra_sinais", "Achou que 'menos com menos' dá zero.", "0"),
    ("somou_sinais", "regra_sinais", "Juntou os dois sinais de menos e somou o número.", "2*b"),
], formato={"sinal": True})
calc("regra_sinais", "Quanto vale ({p}) · ({q})?", {"p": faixa(-9, -2), "q": faixa(-9, -1)}, "p * q", [
    ("produto_sinal_trocado", "regra_sinais", "Achou que menos vezes menos dá menos.", "-p * q"),
    ("somou_no_lugar", "regra_sinais", "Somou em vez de multiplicar.", "p + q"),
    ("somou_e_trocou_sinal", "regra_sinais", "Somou e aplicou 'menos com menos dá mais' na soma.", "-(p + q)"),
])
calc("regra_sinais", "Quanto vale ({p}) + {q}?", {"p": faixa(-15, -2), "q": faixa(1, 15)}, "p + q", [
    ("ignorou_sinal", "regra_sinais", "Ignorou o sinal de menos.", "Abs(p) + q"),
    ("somou_e_deu_negativo", "regra_sinais", "Somou os valores e pôs o sinal de menos.", "-(Abs(p) + q)"),
    ("sinal_do_resultado", "regra_sinais", "Acertou a diferença, mas trocou o sinal do resultado.", "-(p + q)"),
], restricoes=("Ne(p + q, 0)",))
calc("regra_sinais", "Quanto vale {p} − ({q})?", {"p": faixa(2, 15), "q": faixa(-12, -1)}, "p - q", [
    ("menos_com_menos", "regra_sinais", "Não trocou o sinal ao tirar um número negativo.", "p + q"),
    ("resultado_negativo", "regra_sinais", "Acertou o valor mas deixou negativo.", "-(p - q)"),
    ("so_valores", "regra_sinais", "Tirou o menor do maior, ignorando os sinais.", "Abs(q) - p"),
], restricoes=("p < Abs(q)",))
calc("regra_sinais", "De manhã fazia {t} °C e a temperatura caiu {c} °C. Qual a temperatura agora?",
     {"t": faixa(1, 8), "c": faixa(3, 15)}, "t - c", [
         ("subiu", "regra_sinais", "Somou em vez de subtrair.", "t + c"),
         ("ignorou_negativo", "regra_sinais", "Fez c − t e esqueceu que ficou abaixo de zero.", "c - t"),
         ("somou_e_negativo", "regra_sinais", "Somou os valores e pôs o sinal de menos.", "-(t + c)"),
     ], formato=unidade("°C"), restricoes=("t - c < 0",))

# --- Potências --------------------------------------------------------------- #
calc("potencias", "Quanto vale ({n})²?", {"n": faixa(-9, -3)}, "n**2", [
    ("quadrado_negativo", "potencias", "Achou que o quadrado de um negativo continua negativo.", "-n**2"),
    ("base_vezes_expoente", "potencias", "Multiplicou a base pelo expoente.", "2*n"),
    ("base_vezes_expoente_sem_sinal", "potencias", "Multiplicou pelo expoente e tirou o sinal.", "-2*n"),
])
calc("potencias", "Quanto vale {b} elevado a {e}?", {"b": faixa(2, 5), "e": faixa(3, 4)}, "potencia(b, e)", [
    ("base_vezes_expoente", "potencias", "Multiplicou a base pelo expoente.", "b * e"),
    ("inverteu", "potencias", "Inverteu base e expoente.", "potencia(e, b)"),
    ("somou", "adicao_subtracao", "Somou base e expoente.", "b + e"),
], restricoes=("Ne(b, e)", "Ne(potencia(b, e), potencia(e, b))"))
calc("potencias", "Quanto vale √{q}?", {"n": faixa(4, 15)}, "n", [
    ("dividiu_por_dois", "potencias", "Dividiu por 2 em vez de tirar a raiz.", "q / 2"),
    ("nao_extraiu", "potencias", "Não extraiu a raiz.", "q"),
    ("elevou_ao_quadrado", "potencias", "Elevou ao quadrado em vez de tirar a raiz.", "q * q"),
], passos={"q": "n * n"}, formato=unidade(casas=2))
calc("potencias", "Quanto vale −{n}²? (atenção: sem parênteses)", {"n": faixa(2, 9)}, "-(n**2)", [
    ("tratou_como_parenteses", "potencias", "Elevou o sinal junto, como se fosse (−n)².", "n**2"),
    ("base_vezes_expoente", "potencias", "Multiplicou pelo expoente.", "-2*n"),
    ("sem_sinal", "regra_sinais", "Multiplicou por 2 e perdeu o sinal.", "2*n"),
])

# --- Proporcionalidade ------------------------------------------------------- #
calc("proporcionalidade", "{n} cadernos custam R$ {p}. Quanto custam {m} cadernos?",
     {"n": faixa(2, 5), "u": faixa(3, 15), "m": faixa(6, 12)}, "m * u", [
         ("raciocinio_aditivo", "proporcionalidade", "Somou a diferença de quantidades ao preço.", "p + (m - n)"),
         ("multiplicou_tudo", "multiplicacao", "Multiplicou o preço total pela nova quantidade.", "p * m"),
         ("preco_unitario", "divisao", "Calculou o preço de um caderno e parou.", "u"),
     ], passos={"p": "n * u"}, formato=REAIS)
calc("proporcionalidade", "{w} pedreiros constroem um muro em {d} dias. Em quantos dias {w2} pedreiros constroem o mesmo muro?",
     {"w": faixa(2, 6), "d": faixa(4, 12), "w2": faixa(3, 12)}, "w * d / w2", [
         ("tratou_como_direta", "proporcionalidade", "Tratou como proporção direta (mais pedreiros, mais dias).",
          "w2 * d / w"),
         ("raciocinio_aditivo", "proporcionalidade", "Tirou dos dias a diferença de pedreiros.", "d - (w2 - w)"),
         ("nao_mudou", "proporcionalidade", "Achou que o tempo não muda.", "d"),
     ], restricoes=("w2 > w", "Eq((w * d) % w2, 0)", "d - (w2 - w) > 0"), formato=unidade("dias", 2))
calc("proporcionalidade", "Uma receita usa {o} ovos para {p} pessoas. Quantos ovos são necessários para {p2} pessoas?",
     {"o": faixa(2, 4), "p": faixa(2, 4), "k": faixa(2, 4)}, "o * k", [
         ("aditivo", "proporcionalidade", "Somou a diferença de pessoas aos ovos.", "o + p2 - p"),
         ("multiplicou_pessoas", "multiplicacao", "Multiplicou ovos pelo novo número de pessoas.", "o * p2"),
         ("inverteu", "proporcionalidade", "Fez a regra de três invertida.", "p * p2 / o"),
     ], passos={"p2": "p * k"}, formato=unidade(casas=2), restricoes=("Ne(o, p)",))
calc("proporcionalidade", "Um carro anda {d} km com {l} litros. Quantos km anda com {l2} litros?",
     {"l": faixa(2, 5), "kml": faixa(8, 15), "l2": faixa(6, 20)}, "kml * l2", [
         ("aditivo", "proporcionalidade", "Somou a diferença de litros aos km.", "d + l2 - l"),
         ("dividiu", "divisao", "Dividiu em vez de multiplicar.", "d / l2"),
         ("so_unitario", "divisao", "Calculou os km por litro e parou.", "kml"),
     ], passos={"d": "kml * l"}, formato=unidade("km", 2))

# --- Linguagem algébrica ----------------------------------------------------- #
calc("linguagem_algebrica", "Qual é o valor de {a}x + {b} para x = {v}?",
     {"a": faixa(2, 9), "b": faixa(1, 15), "v": faixa(2, 9)}, "a*v + b", [
         ("somou_tudo", "linguagem_algebrica", "Tratou 'ax' como soma (a + x).", "a + v + b"),
         ("prioridade", "expressoes_numericas", "Somou antes de multiplicar.", "a * (v + b)"),
         ("concatenou", "linguagem_algebrica", "Juntou os algarismos (3x com x = 2 virou 32).", "10*a + v + b"),
     ])
calc("linguagem_algebrica", "Qual é o valor de x² − {b}x para x = {v}?", {"b": faixa(2, 9), "v": faixa(-6, -1)},
     "v**2 - b*v", [
         ("quadrado_negativo", "potencias", "Fez (−x)² dar negativo.", "-(v**2) - b*v"),
         ("sinal_produto", "regra_sinais", "Errou o sinal de −b · x com x negativo.", "v**2 + b*v"),
         ("dobrou", "potencias", "Calculou 2x em vez de x².", "2*v - b*v"),
     ])
texto("linguagem_algebrica", "Como se escreve 'o dobro de um número somado com 5'?", "2x + 5", [
    ("ordem_errada", "linguagem_algebrica", "Somou antes de dobrar.", "2(x + 5)"),
    ("dobro_como_quadrado", "potencias", "Confundiu dobro com quadrado.", "x² + 5"),
    ("dobro_como_soma", "linguagem_algebrica", "Escreveu 'dobro' como somar 2.", "x + 2 + 5"),
])

# --- Equação do 1º grau ------------------------------------------------------ #
calc("equacao_1grau", "Resolva: {a}x + {b} = {c}", {"a": faixa(2, 9), "b": faixa(1, 20), "s": faixa(-5, 12)}, "s", [
    ("sinal_ao_mudar_de_lado", "equacao_1grau", "Passou o termo para o outro lado sem trocar o sinal.",
     "(c + b) / a"),
    ("dividiu_antes", "equacao_1grau", "Dividiu só o c por a antes de tirar o b.", "c / a - b"),
    ("subtraiu_coeficiente", "equacao_1grau", "Subtraiu o coeficiente em vez de dividir.", "c - b - a"),
], passos={"c": "a*s + b"}, formato=X)
calc("equacao_1grau", "Resolva: {a}(x − {b}) = {c}", {"a": faixa(2, 6), "b": faixa(1, 9), "s": faixa(2, 15)}, "s", [
    ("distributiva_parcial", "linguagem_algebrica", "Multiplicou só o x pelo número de fora.", "c/a + b/a"),
    ("sinal", "equacao_1grau", "Trocou o sinal ao isolar o x.", "c/a - b"),
    ("esqueceu_dividir", "equacao_1grau", "Esqueceu de dividir pelo número de fora.", "c + b"),
], passos={"c": "a*(s - b)"}, formato=X)
calc("equacao_1grau", "Resolva: x + {b} = {c}", {"b": faixa(3, 30), "s": faixa(-10, 30)}, "s", [
    ("somou", "equacao_1grau", "Passou o número para o outro lado sem trocar o sinal.", "c + b"),
    ("copiou", "equacao_1grau", "Copiou o resultado da equação.", "c"),
    ("dividiu", "divisao", "Dividiu em vez de subtrair.", "c / b"),
], passos={"c": "s + b"}, formato={"modelo": "x = {}", "casas": 2, "aparar_zeros": True},
     restricoes=("Ne(s, 0)", "Ne(c, 0)"))
calc("equacao_1grau", "O triplo de um número, menos {b}, é igual a {c}. Qual é o número?",
     {"b": faixa(1, 15), "s": faixa(2, 20)}, "s", [
         ("sinal", "equacao_1grau", "Subtraiu o b em vez de somar ao passar para o outro lado.", "(c - b) / 3"),
         ("sem_dividir", "equacao_1grau", "Isolou 3x e esqueceu de dividir por 3.", "c + b"),
         ("traducao_errada", "linguagem_algebrica", "Traduziu 'triplo' como somar 3.", "c + b - 3"),
     ], passos={"c": "3*s - b"}, formato=unidade(casas=2))

# --- Medidas ----------------------------------------------------------------- #
calc("medidas", "Quantos centímetros há em {m} metros?", {"m": faixa(2, 30)}, "100*m", [
    ("usou_10", "medidas", "Achou que 1 m = 10 cm.", "10*m"),
    ("usou_1000", "medidas", "Achou que 1 m = 1000 cm.", "1000*m"),
    ("dividiu", "medidas", "Dividiu em vez de multiplicar.", "m / 100"),
], formato=unidade("cm", 2))
calc("medidas", "Quanto é {c} cm em metros?", {"c": faixa(105, 990, passo=5)}, "c / 100", [
    ("multiplicou", "medidas", "Multiplicou em vez de dividir.", "c * 100"),
    ("dividiu_por_10", "medidas", "Dividiu por 10.", "c / 10"),
    ("dividiu_por_1000", "medidas", "Dividiu por 1000.", "c / 1000"),
], formato=unidade("m", 3))
calc("medidas", "Quantos gramas há em {k} kg?", {"k": faixa(2, 20)}, "1000*k", [
    ("usou_100", "medidas", "Achou que 1 kg = 100 g.", "100*k"),
    ("usou_10", "medidas", "Achou que 1 kg = 10 g.", "10*k"),
    ("dividiu", "medidas", "Dividiu em vez de multiplicar.", "k / 1000"),
], formato=unidade("g", 3))
calc("medidas", "Quantos minutos há em {h} h e {m} min?", {"h": faixa(1, 5), "m": faixa(5, 55, passo=5)}, "60*h + m", [
    ("hora_de_100", "medidas", "Achou que uma hora tem 100 minutos.", "100*h + m"),
    ("somou", "adicao_subtracao", "Somou horas e minutos direto.", "h + m"),
    ("esqueceu_minutos", "medidas", "Esqueceu os minutos.", "60*h"),
], formato=unidade("min"))
calc("medidas", "Um filme começa às {h}h e dura {d} minutos. A que horas ele termina?",
     {"h": faixa(13, 20), "d": faixa(100, 170, passo=10)}, ["h + floor(d/60)", "d % 60"], [
         ("hora_de_100", "medidas", "Contou a hora como se tivesse 100 minutos.", ["h + floor(d/100)", "d % 100"]),
         ("nao_converteu", "medidas", "Somou os minutos sem converter em horas.", ["h", "d"]),
         ("hora_a_mais", "medidas", "Contou uma hora a mais.", ["h + floor(d/60) + 1", "d % 60"]),
     ], formato={"ordem": "original", "juntar": "h", "envolver": "{}min", "unicos": False},
     restricoes=("Ne(d % 60, 0)",))

# --- Perímetro e área -------------------------------------------------------- #
calc("perimetro_area", "Qual o perímetro de um retângulo de {a} cm por {b} cm?",
     {"a": faixa(2, 20), "b": faixa(2, 20)}, "2*(a + b)", [
         ("area", "perimetro_area", "Calculou a área (a × b) em vez do perímetro.", "a * b"),
         ("dois_lados", "perimetro_area", "Somou só dois lados.", "a + b"),
         ("um_lado_so", "perimetro_area", "Multiplicou só um lado por 4.", "4 * a"),
     ], restricoes=("Ne(a, b)",), formato=unidade("cm"))
calc("perimetro_area", "Qual a área de um retângulo de {a} m por {b} m?", {"a": faixa(2, 20), "b": faixa(2, 20)},
     "a * b", [
         ("perimetro", "perimetro_area", "Calculou o perímetro em vez da área.", "2*(a + b)"),
         ("somou", "perimetro_area", "Somou os lados.", "a + b"),
         ("formula_triangulo", "perimetro_area", "Dividiu por 2 como na área do triângulo.", "a * b / 2"),
     ], restricoes=("Ne(a, b)",), formato=unidade("m²", 2))
calc("perimetro_area", "Qual a área de um triângulo de base {b} cm e altura {h} cm?",
     {"b": faixa(2, 20), "h": faixa(2, 20)}, "b * h / 2", [
         ("esqueceu_dividir", "perimetro_area", "Esqueceu de dividir por 2.", "b * h"),
         ("somou", "perimetro_area", "Somou base e altura.", "b + h"),
         ("dividiu_soma", "perimetro_area", "Dividiu a soma por 2.", "(b + h)/2"),
     ], formato=unidade("cm²", 2))
calc("perimetro_area", "O lado de um quadrado de {l} cm dobra. Qual a nova área?", {"l": faixa(2, 12)}, "(2*l)**2", [
    ("dobrou_area", "proporcionalidade", "Achou que a área só dobra.", "2 * l**2"),
    ("perimetro", "perimetro_area", "Calculou o perímetro do novo quadrado.", "4 * 2 * l"),
    ("area_antiga", "perimetro_area", "Deu a área antiga.", "l**2"),
], formato=unidade("cm²"))

# =========================================================================== #
# Questão-alvo da demo (caso da Ana): cada erro aponta para um conteúdo básico
# =========================================================================== #
calc("funcao_2grau", "Encontre as raízes da equação do 2º grau com a = {a}, b = {b} e c = {c}.",
     {"a": opcoes(1, 1, 1, 2, -1), "b": faixa(-9, 9, exceto=[0]), "c": faixa(-9, 9, exceto=[0])}, ["x1", "x2"], [
         ("sinal_menos_b", "regra_sinais", "Usou b no lugar de −b na fórmula de Bhaskara.", {"menos_b": "b"}),
         ("delta_sinal", "regra_sinais", "Errou o sinal de −4ac no Δ.", {"delta": "b**2 + 4*a*c"}),
         ("delta_sinal", "potencias", "Fez b² negativo no Δ: (−5)² virou −25.", {"delta": "-b**2 - 4*a*c"}),
         ("divide_so_raiz", "fracoes", "Dividiu só a √Δ por 2a, e não −b ± √Δ inteiro.",
          {"x1": "menos_b + sqrt(delta) / (2*a)", "x2": "menos_b - sqrt(delta) / (2*a)"}),
     ],
     passos={"menos_b": "-b", "delta": "b**2 - 4*a*c",
             "x1": "(menos_b + sqrt(delta)) / (2*a)", "x2": "(menos_b - sqrt(delta)) / (2*a)"},
     restricoes=("delta > 0", "Eq(floor(sqrt(delta))**2, delta)"),
     expressao="a*x**2 + b*x + c",
     formato={"modelo": "x = {}", "casas": 2, "aparar_zeros": True, "sem_solucao": "Não há raiz real"},
     exemplo={"a": 1, "b": -5, "c": 6})

# --- Bhaskara (os passos da fórmula, um de cada vez) ------------------------ #
calc("bhaskara", "Na equação {a}x² + ({b})x + ({c}) = 0, quanto vale Δ = b² − 4ac?",
     {"a": faixa(1, 3), "b": faixa(-9, 9, exceto=[0]), "c": faixa(-9, 9, exceto=[0])}, "b**2 - 4*a*c", [
         ("delta_sinal", "regra_sinais", "Errou o sinal de −4ac.", "b**2 + 4*a*c"),
         ("delta_sinal", "potencias", "Fez b² negativo: (−5)² virou −25.", "-b**2 - 4*a*c"),
         ("esqueceu_quadrado", "potencias", "Não elevou o b ao quadrado.", "b - 4*a*c"),
         ("esqueceu_o_a", "linguagem_algebrica", "Esqueceu o a no 4ac.", "b**2 - 4*c"),
     ], restricoes=("b < 0",))
calc("bhaskara", "Na fórmula de Bhaskara, x = (−b ± √Δ) / 2a. Se b = {b}, quanto vale −b?",
     {"b": faixa(-12, -2)}, "-b", [
         ("sinal_menos_b", "regra_sinais", "Manteve o sinal: o oposto de um negativo é positivo.", "b"),
         ("anulou", "regra_sinais", "Achou que 'menos com menos' se anula.", "0"),
         ("somou_sinais", "regra_sinais", "Somou o número com ele mesmo.", "2*b"),
     ], formato={"sinal": True})
calc("bhaskara", "Com a = {a}, b = {b} e Δ = {d}, qual é a maior raiz, x = (−b + √Δ) / 2a?",
     {"a": opcoes(1, 2), "r": faixa(1, 6), "s": faixa(1, 9)}, "(-b + r) / (2*a)", [
         ("sinal_menos_b", "regra_sinais", "Usou b no lugar de −b.", "(b + r) / (2*a)"),
         ("divide_so_raiz", "fracoes", "Dividiu só a √Δ por 2a.", "-b + r / (2*a)"),
         ("esqueceu_raiz", "potencias", "Usou Δ sem tirar a raiz.", "(-b + d) / (2*a)"),
     ], passos={"b": "-s", "d": "r * r"}, formato=unidade(casas=2), restricoes=("Ne(r, 1)",))
