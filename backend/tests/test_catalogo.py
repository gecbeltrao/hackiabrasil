"""Catálogo de matemática e português: integridade, cobertura e questões geradas."""

import random
import re

import pytest
import sympy as sp

from app.services.questoes import (
    CATALOGO,
    CONTEUDOS,
    conteudos,
    gerar_para_habilidade,
    gerar_questao,
    prerequisitos,
)
from app.services.questoes.catalogo import _problemas
from app.services.questoes.motor import _texto_resposta

M = "−"
BHASKARA = CATALOGO["funcao_2grau_1"]
CODIGO_BNCC = re.compile(r"^(EF\d{2}(MA|LP)\d{2}|EM13(MAT\d{3}|LP\d{2}))$")


def _textos(q):
    return {alt.lacuna: alt.texto for alt in q.alternativas}


# --- Integridade ------------------------------------------------------------ #


def test_so_matematica_e_portugues():
    assert {c.materia for c in CONTEUDOS.values()} == {"matematica", "portugues"}
    assert {m.materia for m in CATALOGO.values()} == {"matematica", "portugues"}


def test_catalogo_sem_problemas():
    assert _problemas(CONTEUDOS, CATALOGO) == []


def test_todo_conteudo_tem_ao_menos_dois_modelos():
    poucos = {c: n for c in CONTEUDOS if (n := sum(m.habilidade_id == c for m in CATALOGO.values())) < 2}
    assert poucos == {"funcao_2grau": 1}  # a questão-alvo da demo tem um modelo só


def test_codigos_bncc_bem_formados():
    for c in CONTEUDOS.values():
        assert c.bncc, c.id
        for codigo in c.bncc:
            assert CODIGO_BNCC.match(codigo), (c.id, codigo)
            componente = "MA" if c.materia == "matematica" else "LP"
            assert componente in codigo, (c.id, codigo)


def test_conteudos_basicos_sao_do_fundamental():
    em = [c.id for c in CONTEUDOS.values() if c.etapa == "EM"]
    assert em == ["funcao_2grau"]


def test_ids_iguais_aos_do_app():
    # app/src/data/demo.ts (HabilidadeId) e app/src/api.ts (Lacuna, q1)
    for habilidade in ("funcao_2grau", "bhaskara", "regra_sinais", "potencias", "fracoes"):
        assert habilidade in CONTEUDOS
    lacunas = {e.lacuna for e in BHASKARA.erros}
    assert lacunas == {"sinal_menos_b", "delta_sinal", "divide_so_raiz"}


def test_problemas_sao_detectados():
    from dataclasses import replace

    quebrado = dict(CONTEUDOS)
    quebrado["fracoes"] = replace(CONTEUDOS["fracoes"], prerequisitos=("fracoes", "nao_existe"))
    problemas = _problemas(quebrado, CATALOGO)
    assert any("nao_existe" in p for p in problemas)
    assert any("ciclo" in p for p in problemas)


# --- Consultas -------------------------------------------------------------- #


def test_prerequisitos_da_demo_levam_aos_basicos():
    ids = [c.id for c in prerequisitos("funcao_2grau")]
    for base in ("regra_sinais", "potencias", "fracoes", "multiplicacao", "sistema_numeracao_decimal"):
        assert base in ids
    # do mais básico para o mais avançado
    assert ids.index("sistema_numeracao_decimal") < ids.index("adicao_subtracao") < ids.index("regra_sinais")
    # mesma lista e ordem de data/demo.ts (prerequisitos)
    assert [c.id for c in prerequisitos("funcao_2grau", recursivo=False)] == [
        "potencias", "regra_sinais", "fracoes", "bhaskara",
    ]


def test_prerequisito_desconhecido():
    with pytest.raises(KeyError):
        prerequisitos("trigonometria")


def test_filtros():
    assert all(c.materia == "portugues" for c in conteudos("portugues"))
    assert {c.id for c in conteudos("matematica", ano=7)} >= {"regra_sinais", "equacao_1grau"}
    assert [c.id for c in conteudos(etapa="EM")] == ["funcao_2grau"]


def test_gerar_para_habilidade():
    assert gerar_para_habilidade("regra_sinais").habilidade_id == "regra_sinais"
    assert gerar_para_habilidade("pontuacao").materia == "portugues"
    q = gerar_para_habilidade("funcao_2grau", {"a": 1, "b": -5, "c": 6})
    assert q.expressao == "x**2 - 5*x + 6"
    with pytest.raises(KeyError):
        gerar_para_habilidade("nao_existe")
    with pytest.raises(KeyError):  # nenhum modelo de regra de sinais tem o parâmetro "a"
        gerar_para_habilidade("regra_sinais", {"a": 1})


# --- Questões geradas -------------------------------------------------------- #


@pytest.mark.parametrize("modelo_id", sorted(CATALOGO))
def test_cada_modelo_gera_questoes_validas(modelo_id):
    modelo = CATALOGO[modelo_id]
    for semente in range(8):
        q = gerar_questao(modelo, rng=random.Random(semente))
        assert len({a.texto for a in q.alternativas}) == modelo.quantidade
        assert list(q.lacunas().values()).count(None) == 1
        assert all(a.descricao and a.habilidade_base for a in q.alternativas if a.lacuna)
        assert "{" not in q.enunciado and "}" not in q.enunciado


def test_caso_da_ana():
    q = gerar_questao(BHASKARA, {"a": 1, "b": -5, "c": 6}, random.Random(0))
    assert _textos(q) == {
        None: "x = 2 e x = 3",
        "sinal_menos_b": f"x = {M}2 e x = {M}3",
        "delta_sinal": f"x = {M}1 e x = 6",
        "divide_so_raiz": "x = 4,5 e x = 5,5",  # igual ao mock da q1 no app
    }
    bases = {a.lacuna: a.habilidade_base for a in q.alternativas}
    assert bases == {None: None, "sinal_menos_b": "regra_sinais", "delta_sinal": "regra_sinais",
                     "divide_so_raiz": "fracoes"}


@pytest.mark.parametrize("semente", range(20))
def test_bhaskara_bate_com_sympy(semente):
    q = gerar_questao(BHASKARA, rng=random.Random(semente))
    x = sp.Symbol("x")
    v = {k: int(n) for k, n in q.valores.items()}
    raizes = sp.solve(v["a"] * x**2 + v["b"] * x + v["c"], x)
    assert q.alternativa(q.gabarito).texto == _texto_resposta(raizes, BHASKARA.formato)


@pytest.mark.parametrize(
    "modelo_id,valores,esperado",
    [
        ("adicao_subtracao_1", {"a": 47, "b": 25}, {
            None: "72", "esqueceu_vai_um": "62", "subtraiu": "22", "vai_um_duas_vezes": "82"}),
        ("adicao_subtracao_3", {"c": 3, "b": 47}, {
            None: "253", "menor_do_maior": "347", "esqueceu_centena": "353", "esqueceu_dezena": "263"}),
        ("multiplicacao_4", {"a": 34, "b": 22}, {
            None: "748", "esqueceu_deslocar": "136", "so_correspondentes": "608", "somou": "56"}),
        ("divisao_3", {"b": 2, "q1": 1, "q2": 2}, {
            None: "102", "esqueceu_zero": "12", "subtraiu": "202", "multiplicou": "408"}),
        ("fracoes_1", {"a": 1, "b": 2, "c": 1, "d": 3}, {
            None: "5/6", "somou_tudo": "2/5", "multiplicou_denominadores": "1/3", "multiplicou": "1/6"}),
        ("regra_sinais_1", {"b": -8}, {  # igual ao mock qb1 do app
            None: "+8", "manteve_sinal": f"{M}8", "anulou": "0", "somou_sinais": f"{M}16"}),
        ("fracoes_2", {"p": 5, "q": 1, "r": 2}, {  # igual ao mock qb2 do app
            None: "3", "divide_so_segundo": "5,5", "esqueceu_dividir": "6", "so_ultimo_termo": "0,5"}),
        ("regra_sinais_2", {"p": -5, "q": -1}, {
            None: "5", "produto_sinal_trocado": f"{M}5", "somou_no_lugar": f"{M}6", "somou_e_trocou_sinal": "6"}),
        ("potencias_1", {"n": -5}, {
            None: "25", "quadrado_negativo": f"{M}25", "base_vezes_expoente": f"{M}10",
            "base_vezes_expoente_sem_sinal": "10"}),
        ("porcentagem_2", {"preco": 120, "pct": 25}, {
            None: "R$ 90,00", "parou_no_desconto": "R$ 30,00", "porcentagem_como_reais": "R$ 95,00",
            "somou_desconto": "R$ 150,00"}),
        ("medidas_5", {"h": 14, "d": 130}, {
            None: "16h10min", "hora_de_100": "15h30min", "nao_converteu": "14h130min", "hora_a_mais": "17h10min"}),
    ],
)
def test_exemplos_conferidos_a_mao(modelo_id, valores, esperado):
    modelo = CATALOGO[modelo_id]
    assert _textos(gerar_questao(modelo, valores, random.Random(0))) == esperado


def test_portugues_caso_tipico():
    q = gerar_questao(CATALOGO["ortografia_irregular_4"], rng=random.Random(0))
    assert q.alternativa(q.gabarito).texto == "porque"
    alt = next(a for a in q.alternativas if a.texto == "por que")
    assert alt.lacuna == "por_que_separado"
    assert "pergunta" in alt.descricao
