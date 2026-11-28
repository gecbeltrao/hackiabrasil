import asyncio

import pytest

from app.services import ia

BASE = "Resolva x**2 - 5*x + 6 = 0."
EXPRESSAO = "x**2 - 5*x + 6"


@pytest.mark.parametrize("texto", [
    "Resolva x**2 - 7*x + 6 = 0.",
    "Resolva x**2 + 5*x + 6 = 0.",
    "Resolva x**2 - 5*x + 6 = 0. A resposta é 2.",
    "Resolva x*2 - 5*x + 6 = 0.",
])
def test_rejeita_matematica_alterada(monkeypatch, texto):
    async def gerar(prompt, schema):
        assert schema["required"] == ["enunciado"]
        return {"enunciado": texto}
    monkeypatch.setattr(ia, "gerar_estruturado", gerar)
    assert asyncio.run(ia.contextualizar(BASE, EXPRESSAO, ["futebol"])) == ia.contextualizar_fallback(BASE, EXPRESSAO, ["futebol"])


def test_aceita_redacao_valida_e_unicode(monkeypatch):
    texto = "Num lance de futebol, resolva x² − 5x + 6 = 0."
    async def gerar(prompt, schema):
        assert "DADO_PRIVADO" not in prompt
        return {"enunciado": texto}
    monkeypatch.setattr(ia, "gerar_estruturado", gerar)
    assert asyncio.run(ia.contextualizar(BASE, EXPRESSAO, ["futebol", "DADO_PRIVADO"])) == texto


@pytest.mark.parametrize("gosto,trecho", [("futebol", "gols"), ("games", "videogame"), ("musica", "apresentação"), ("skate", "skate"), ("cinema", "cinema"), ("tecnologia", "tecnologia"), ("arte", "arte")])
def test_fallback_por_lacuna_e_gosto(monkeypatch, gosto, trecho):
    async def gerar(prompt, schema):
        return None
    monkeypatch.setattr(ia, "gerar_estruturado", gerar)
    for lacuna in ia.LACUNAS:
        result = asyncio.run(ia.explicar(lacuna, [gosto]))
        assert set(result) == {"diagnostico", "teoria", "formula", "exemplo"}
        assert result["formula"] == ia.explicar_fallback(lacuna, [])["formula"]
    assert trecho in asyncio.run(ia.explicar("sinal_menos_b", [gosto]))["exemplo"]
    assert ia.validar_enunciado(asyncio.run(ia.contextualizar(BASE, EXPRESSAO, [gosto])), BASE, EXPRESSAO)


def test_explicacao_rejeita_calculo_novo(monkeypatch):
    async def gerar(prompt, schema):
        return {**ia.explicar_fallback("sinal_menos_b", ["futebol"]), "formula": "-(-5) = -5"}
    monkeypatch.setattr(ia, "gerar_estruturado", gerar)
    assert asyncio.run(ia.explicar("sinal_menos_b", ["futebol"])) == ia.explicar_fallback("sinal_menos_b", ["futebol"])


def test_alerta_fallback_e_contagens(monkeypatch):
    async def gerar(prompt, schema):
        assert "Bia" not in prompt
        return {"texto": "99 de 38 alunos precisam revisar."}
    monkeypatch.setattr(ia, "gerar_estruturado", gerar)
    text = asyncio.run(ia.escrever_alerta("sinal_menos_b", 22, 38, ["Bia"]))
    assert "22 de 38" in text and "duplas" in text


def test_explicacao_e_alerta_validos(monkeypatch):
    async def gerar(prompt, schema):
        if "diagnostico" in schema["properties"]:
            return ia.explicar_fallback("delta_sinal", ["futebol"])
        return {"texto": "22 de 38 alunos trocam os sinais no Δ. Retome a regra com um exemplo."}
    monkeypatch.setattr(ia, "gerar_estruturado", gerar)
    assert asyncio.run(ia.explicar("delta_sinal", ["futebol"])) == ia.explicar_fallback("delta_sinal", ["futebol"])
    assert asyncio.run(ia.escrever_alerta("delta_sinal", 22, 38)).startswith("22 de 38")


def test_catalogo_e_notacao_display():
    assert ia.CATALOGO_GOSTOS == {"futebol", "musica", "games", "skate", "cinema", "tecnologia", "arte"}
    for base, expressao, esperado in [(BASE, EXPRESSAO, "x² − 5x + 6"), ("Calcule -(-3).", "-(-3)", "−(−3)"), ("Calcule (-5)**2.", "(-5)**2", "(−5)²"), ("Calcule (5 + 1) / 2.", "(5 + 1) / 2", "(5 + 1) / 2")]:
        texto = ia.contextualizar_fallback(base, expressao, ["skate"])
        assert esperado in texto and "**" not in texto and "5*x" not in texto
        assert ia.validar_enunciado(texto, base, expressao)


def test_enunciado_igual_a_base_vira_texto_com_gosto():
    """O Devin às vezes devolve a pergunta sem cenário: aí o texto pronto (com o gosto) é melhor."""
    from app.services import ia
    base, expr = "Encontre as raízes de x² − 5x + 6 = 0.", "x**2 - 5*x + 6"
    texto = ia.selecionar_enunciado({"enunciado": "Encontre as raízes de x² − 5x + 6 = 0."}, base, expr, ["skate"])
    assert texto == ia.contextualizar_fallback(base, expr, ["skate"])
    com_cenario = "Na pista de skate, a Ana fez uma manobra. Encontre as raízes de x² − 5x + 6 = 0."
    assert ia.selecionar_enunciado({"enunciado": com_cenario}, base, expr, ["skate"]) == com_cenario
