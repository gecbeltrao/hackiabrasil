"""Motor genérico: testado com modelos escritos aqui, como viriam do banco."""

import random

import pytest
import sympy as sp

from app.services.questoes import ModeloInvalido, gerar_questao, modelo_de_dict, texto_numero

M = "−"

# Escala de mapa: um conteúdo que não está no catálogo, escrito só como dado.
ESCALA = {
    "id": "geo_escala",
    "materia": "matematica",
    "habilidade_id": "escala_cartografica",
    "enunciado": "No mapa (escala 1:{escala}), duas cidades estão a {cm} cm. Qual a distância real?",
    "parametros": {"cm": {"de": 2, "ate": 9}, "escala": {"opcoes": [100000, 500000]}},
    "passos": {"centimetros": "cm * escala"},
    "resposta": "centimetros / 100000",
    "formato": {"modelo": "{} km", "casas": 1, "aparar_zeros": True},
    "erros": [
        {"lacuna": "nao_converteu", "habilidade_base": "conversao_unidades",
         "descricao": "Deixou em centímetros.", "resposta": "centimetros"},
        {"lacuna": "converteu_para_metros", "habilidade_base": "conversao_unidades",
         "descricao": "Parou em metros.", "resposta": "centimetros / 100"},
        {"lacuna": "dividiu_pela_escala", "habilidade_base": "razao",
         "descricao": "Dividiu pela escala.", "resposta": "cm / escala"},
    ],
    "exemplo": {"cm": 3, "escala": 100000},
}


def _modelo(**dados):
    return modelo_de_dict({"id": "t", "materia": "matematica", "habilidade_id": "t", **dados})


def _por_lacuna(q):
    return {alt.lacuna: alt for alt in q.alternativas}


def test_conteudo_novo_funciona_sem_codigo_novo():
    q = gerar_questao(modelo_de_dict(ESCALA), {"cm": 3, "escala": 500000}, random.Random(0))
    alts = _por_lacuna(q)
    assert q.enunciado == "No mapa (escala 1:500000), duas cidades estão a 3 cm. Qual a distância real?"
    assert alts[None].texto == "15 km"
    assert alts["nao_converteu"].texto == "1500000 km"
    assert alts["converteu_para_metros"].texto == "15000 km"
    assert alts["dividiu_pela_escala"].texto == "0 km"
    assert alts["nao_converteu"].descricao == "Deixou em centímetros."
    assert alts["dividiu_pela_escala"].habilidade_base == "razao"
    assert q.lacunas()[q.gabarito] is None
    assert [a.id for a in q.alternativas] == ["A", "B", "C", "D"]


def test_sorteio_respeita_restricoes_e_gera_distintas():
    modelo = modelo_de_dict({**ESCALA, "restricoes": ["cm > 5"]})
    for semente in range(30):
        q = gerar_questao(modelo, rng=random.Random(semente))
        assert q.valores["cm"] > 5
        assert len({a.texto for a in q.alternativas}) == 4


def test_embaralha_posicao_do_gabarito():
    modelo = modelo_de_dict(ESCALA)
    gabaritos = {gerar_questao(modelo, ESCALA["exemplo"], random.Random(s)).gabarito for s in range(40)}
    assert gabaritos == {"A", "B", "C", "D"}


def test_variante_de_reserva_quando_erro_colide():
    modelo = _modelo(
        parametros={"n": 2},
        resposta="n * 2",
        erros=[
            {"lacuna": "somou", "resposta": "n + 2", "descricao": "v1"},  # 4 == 4: colide
            {"lacuna": "somou", "resposta": "n + 3", "descricao": "v2"},  # reserva
            {"lacuna": "elevou", "resposta": "n ** 3"},
            {"lacuna": "subtraiu", "resposta": "n - 2"},
        ],
    )
    alts = _por_lacuna(gerar_questao(modelo, rng=random.Random(0)))
    assert alts["somou"].descricao == "v2"
    assert alts["somou"].texto == "5"


def test_uma_alternativa_por_lacuna_e_erros_extras_ficam_de_reserva():
    modelo = _modelo(
        parametros={"n": 5},
        resposta="n",
        quantidade=3,
        erros=[
            {"lacuna": "a", "resposta": "n+1"},
            {"lacuna": "a", "resposta": "n+2"},
            {"lacuna": "b", "resposta": "n+3"},
            {"lacuna": "c", "resposta": "n+4"},
        ],
    )
    q = gerar_questao(modelo, rng=random.Random(0))
    assert sorted(l for l in q.lacunas().values() if l) == ["a", "b"]


def test_erro_que_nao_se_aplica_aos_numeros_e_pulado():
    # Com n = 0, "1/n" não existe: o erro é ignorado e entra o próximo.
    modelo = _modelo(
        parametros={"n": 0},
        resposta="n + 1",
        erros=[
            {"lacuna": "inverteu", "resposta": "1/n"},
            {"lacuna": "a", "resposta": "n+2"},
            {"lacuna": "b", "resposta": "n+3"},
            {"lacuna": "c", "resposta": "n+4"},
        ],
    )
    assert "inverteu" not in gerar_questao(modelo, rng=random.Random(0)).lacunas().values()


def test_sem_alternativas_suficientes_descarta_modelo():
    modelo = _modelo(
        parametros={"n": 0},
        resposta="n",
        erros=[
            {"lacuna": "a", "resposta": "-n"},
            {"lacuna": "b", "resposta": "2*n"},
            {"lacuna": "c", "resposta": "n+1"},
        ],
    )
    with pytest.raises(ModeloInvalido):
        gerar_questao(modelo)


def test_modelo_sem_calculo():
    modelo = modelo_de_dict({
        "id": "port", "materia": "portugues", "habilidade_id": "crase",
        "enunciado": "Qual frase usa a crase corretamente?",
        "texto_correto": "Vou à escola.",
        "erros": [
            {"lacuna": "crase_antes_de_verbo", "texto": "Comecei à estudar."},
            {"lacuna": "crase_antes_de_masculino", "texto": "Fui à pé."},
            {"lacuna": "crase_antes_de_plural_sem_artigo", "texto": "Fui à festas."},
        ],
    })
    q = gerar_questao(modelo, rng=random.Random(0))
    assert q.alternativa(q.gabarito).texto == "Vou à escola."
    assert q.expressao is None


@pytest.mark.parametrize(
    "expressao",
    [
        "__import__('os').system('echo oi')", "n.__class__", "[n]", "lambda: 1",
        "n if n else 1", "open('x')", "9**9**9**9", "n**n", "2**100", "10**13 * n", "n" + " + n" * 200,
    ],
)
def test_expressoes_perigosas_sao_recusadas(expressao):
    with pytest.raises(ModeloInvalido):
        _modelo(
            parametros={"n": 1},
            resposta=expressao,
            erros=[{"lacuna": l, "resposta": "n"} for l in "abc"],
        )


@pytest.mark.parametrize(
    "dados",
    [
        {"resposta": "n", "erros": [{"lacuna": "a", "resposta": "n"}]},  # poucos erros
        {"resposta": "n", "erros": [{"lacuna": l, "passos": {"nao_existe": "1"}} for l in "abc"]},
        {"resposta": "", "erros": [{"lacuna": l, "resposta": "n"} for l in "abc"]},
        {"resposta": "zzz", "erros": [{"lacuna": l, "resposta": "n"} for l in "abc"]},  # nome desconhecido
        {"resposta": "n", "quantidade": 9, "erros": [{"lacuna": l, "resposta": "n"} for l in "abcdefgh"]},
        {"resposta": "n", "quantidade": "4", "erros": [{"lacuna": l, "resposta": "n"} for l in "abc"]},
        {"resposta": "n", "erros": [{"resposta": "n"}] * 3},  # erro sem lacuna
        {"resposta": "n", "formato": {"cor": "azul"}, "erros": [{"lacuna": l, "resposta": "n"} for l in "abc"]},
        # nomes reservados: sobrescreveriam funções ou os números do parser
        {"resposta": "sqrt", "passos": {"sqrt": "n"}, "erros": [{"lacuna": l, "resposta": "n"} for l in "abc"]},
        {"resposta": "n", "simbolos": ["Integer"], "erros": [{"lacuna": l, "resposta": "n"} for l in "abc"]},
    ],
)
def test_modelos_malformados(dados):
    with pytest.raises(ModeloInvalido):
        _modelo(parametros={"n": 1}, **dados)


@pytest.mark.parametrize(
    "parametros", [{"n": {"opcoes": ["abc"]}}, {"n": {"ate": 3}}, {"n": {"de": 1.5, "ate": 3}}]
)
def test_sorteio_mal_definido(parametros):
    erros = [{"lacuna": l, "resposta": f"n+{i}"} for i, l in enumerate("abc", 1)]
    modelo = _modelo(parametros=parametros, resposta="n", erros=erros)
    with pytest.raises(ModeloInvalido):
        gerar_questao(modelo)


def test_parametro_desconhecido():
    with pytest.raises(ModeloInvalido):
        gerar_questao(modelo_de_dict(ESCALA), {"km": 3})


@pytest.mark.parametrize(
    "valor,casas,texto",
    [
        (sp.Integer(3), None, "3"),
        (sp.Integer(-2), None, f"{M}2"),
        (sp.Rational(9, 2), None, "9/2"),
        (sp.Rational(-1, 3), None, f"{M}1/3"),
        (sp.sqrt(13) / 2, None, "√13/2"),
        (-sp.sqrt(13), None, f"{M}√13"),
        (2 + 2 * sp.sqrt(2), None, "2 + 2√2"),
        ((-5 - sp.sqrt(13)) / 2, None, f"({M}5 {M} √13)/2"),
        ((1 + 3 * sp.sqrt(5)) / 2, None, "(1 + 3√5)/2"),
        (2 * sp.pi, None, "2·π"),
        (sp.Rational(90), 2, "90,00"),
        (sp.Rational(-75, 2), 2, f"{M}37,50"),
        (sp.Rational(-1, 1000), 2, "0,00"),
    ],
)
def test_texto_numero(valor, casas, texto):
    assert texto_numero(valor, casas) == texto
