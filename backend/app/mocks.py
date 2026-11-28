"""Respostas falsas no formato do CONTRATO.md (caso da Ana), para o front integrar
antes da lógica real. Cada rota troca o mock pela implementação na sua issue
(#11 /entrar, #12 /questao, #13 /responder, #14 /painel)."""

from app.schemas import (
    Alerta,
    AlunoResumo,
    Alternativa,
    EntrarIn,
    EntrarOut,
    Explicacao,
    HabilidadeStatus,
    Painel,
    Proximo,
    QuestaoOut,
    ResponderIn,
    ResponderOut,
    TurmaResumo,
)

ASSUNTO = "funcao_2grau"
QUESTAO_ORIGINAL = "q1"
QUESTAO_BASE = "qb1"

# alternativa_id -> lacuna (None = correta). No backend real isto sai do SymPy.
_ALTERNATIVAS_Q1: dict[str, str | None] = {
    "A": None,
    "B": "sinal_menos_b",
    "C": "delta_sinal",
    "D": "divide_so_raiz",
}

# Erro -> (habilidade_base, explicação). Textos finais vêm do conteúdo + Devin.
_LACUNAS: dict[str, tuple[str, Explicacao]] = {
    "sinal_menos_b": (
        "regra_sinais",
        Explicacao(
            diagnostico="Seu caminho está certo até Bhaskara; o problema é o sinal de −b.",
            teoria="Menos com menos dá mais: se b = −5, então −b = −(−5) = 5.",
            formula="-(-5) = 5",
            exemplo="Saldo de gols: o time estava com −5 e anularam essa punição. "
            "Tirar um −5 é o mesmo que somar 5.",
        ),
    ),
    "delta_sinal": (
        "regra_sinais",
        Explicacao(
            diagnostico="O erro está no Δ: o sinal de −4ac ficou trocado.",
            teoria="Δ = b² − 4ac. Com a = 1 e c = 6, −4·1·6 = −24.",
            formula="Δ = (−5)² − 4·1·6 = 25 − 24 = 1",
            exemplo="Se o time tem 25 pontos e perde 24, fica com 1, não com 49.",
        ),
    ),
    "divide_so_raiz": (
        "fracoes",
        Explicacao(
            diagnostico="Você dividiu só a raiz por 2a; a divisão vale para −b ± √Δ inteiro.",
            teoria="A fração (−b ± √Δ) / 2a divide o numerador todo.",
            formula="x = (5 ± 1) / 2",
            exemplo="Dividir os gols de 2 jogos (5 + 1) entre 2 dá 3 por jogo, não 5 + 0,5.",
        ),
    ),
}

_QUESTOES: dict[str, QuestaoOut] = {
    ASSUNTO: QuestaoOut(
        questao_id=QUESTAO_ORIGINAL,
        habilidade_id=ASSUNTO,
        enunciado="Num chute, a altura da bola segue x² − 5x + 6 = 0. "
        "Em que instantes x ela está no chão?",
        expressao="x**2 - 5*x + 6",
        alternativas=[
            Alternativa(id="A", texto="x = 2 e x = 3"),
            Alternativa(id="B", texto="x = −2 e x = −3"),
            Alternativa(id="C", texto="x = −1 e x = 6"),
            Alternativa(id="D", texto="x = 4,5 e x = 5,5"),
        ],
    ),
    "regra_sinais": QuestaoOut(
        questao_id=QUESTAO_BASE,
        habilidade_id="regra_sinais",
        enunciado="O saldo de gols do time era −3 e a liga retirou essa punição. "
        "Quanto vale −(−3)?",
        expressao="-(-3)",
        alternativas=[
            Alternativa(id="A", texto="3"),
            Alternativa(id="B", texto="−3"),
            Alternativa(id="C", texto="0"),
            Alternativa(id="D", texto="−6"),
        ],
    ),
    "potencias": QuestaoOut(
        questao_id="qb3",
        habilidade_id="potencias",
        enunciado="No Δ de Bhaskara aparece b², com b = −5. Quanto vale (−5)²?",
        expressao="(-5)**2",
        alternativas=[
            Alternativa(id="A", texto="25"),
            Alternativa(id="B", texto="−25"),
            Alternativa(id="C", texto="−10"),
            Alternativa(id="D", texto="10"),
        ],
    ),
    "fracoes": QuestaoOut(
        questao_id="qb2",
        habilidade_id="fracoes",
        enunciado="O time fez 5 gols num jogo e 1 no outro. Qual a média de gols por jogo?",
        expressao="(5 + 1) / 2",
        alternativas=[
            Alternativa(id="A", texto="3"),
            Alternativa(id="B", texto="5,5"),
            Alternativa(id="C", texto="6"),
            Alternativa(id="D", texto="2,5"),
        ],
    ),
}

_GABARITO = {QUESTAO_ORIGINAL: "A", QUESTAO_BASE: "A", "qb2": "A", "qb3": "A"}

# Questão de base -> lacuna cuja explicação é repetida se o aluno errar a base.
_BASES = {QUESTAO_BASE: "sinal_menos_b", "qb2": "divide_so_raiz", "qb3": "delta_sinal"}


def entrar(dados: EntrarIn) -> EntrarOut:
    if not dados.codigo_turma:
        return EntrarOut(aluno_id="a1", turma_id=None, assunto=None)
    return EntrarOut(aluno_id="a1", turma_id="t1", assunto=ASSUNTO)


def questao(habilidade_id: str) -> QuestaoOut | None:
    return _QUESTOES.get(habilidade_id)


def responder(dados: ResponderIn) -> ResponderOut | None:
    gabarito = _GABARITO.get(dados.questao_id)
    if gabarito is None:
        return None
    questao_mock = next(q for q in _QUESTOES.values() if q.questao_id == dados.questao_id)
    if dados.alternativa_id not in {a.id for a in questao_mock.alternativas}:
        raise ValueError(f"Alternativa '{dados.alternativa_id}' não existe")

    if dados.alternativa_id == gabarito:
        if dados.questao_id in _BASES:
            return ResponderOut(correta=True, proximo=Proximo(tipo="voltar", questao_id=QUESTAO_ORIGINAL))
        return ResponderOut(correta=True, proximo=Proximo(tipo="avancar"))

    if dados.questao_id in _BASES:
        # Errou a questão da base: não é um erro de Bhaskara (lacuna None); reexplica a
        # base e passa outra questão dela, mantendo a volta.
        lacuna_origem = _BASES[dados.questao_id]
        _, explicacao = _LACUNAS[lacuna_origem]
        base = questao_mock.habilidade_id
        return ResponderOut(
            correta=False,
            habilidade_base=base,
            explicacao=explicacao,
            desenho=lacuna_origem,
            proximo=Proximo(tipo="questao_base", habilidade_id=base, voltar_para=QUESTAO_ORIGINAL),
        )

    lacuna = _ALTERNATIVAS_Q1[dados.alternativa_id]
    assert lacuna is not None  # a correta já retornou acima
    base, explicacao = _LACUNAS[lacuna]
    return ResponderOut(
        correta=False,
        lacuna=lacuna,
        habilidade_base=base,
        explicacao=explicacao,
        desenho=lacuna,
        proximo=Proximo(tipo="questao_base", habilidade_id=base, voltar_para=QUESTAO_ORIGINAL),
    )


_AJUDANTES = ["Bia", "Caio", "Davi", "Edu", "Fê"]


def painel(turma_id: str) -> Painel:
    return Painel(
        turma=TurmaResumo(id=turma_id, nome="1º A", total_alunos=38),
        habilidades=[
            HabilidadeStatus(id="regra_sinais", titulo="Regra de sinais", dominam=16, aprendendo=0, travados=22),
            HabilidadeStatus(id="potencias", titulo="Potências", dominam=30, aprendendo=6, travados=2),
            HabilidadeStatus(id="fracoes", titulo="Frações", dominam=28, aprendendo=7, travados=3),
            HabilidadeStatus(id="bhaskara", titulo="Bhaskara", dominam=12, aprendendo=4, travados=22),
        ],
        alertas=[
            Alerta(
                lacuna="sinal_menos_b",
                afetados=22,
                texto="22 de 38 alunos erram a regra de sinais ao aplicar Bhaskara. "
                "Revise isso antes de continuar em funções. Sugestão: 10 minutos de revisão; "
                "estes 5 alunos já dominam e podem ajudar em duplas.",
                ajudantes=_AJUDANTES,
            )
        ],
        alunos=[
            AlunoResumo(id="a1", apelido="Ana", taxa_acerto=0.4, status="travado"),
            *(
                AlunoResumo(id=f"a{i}", apelido=nome, taxa_acerto=0.9, status="domina")
                for i, nome in enumerate(_AJUDANTES, start=2)
            ),
        ],
    )
