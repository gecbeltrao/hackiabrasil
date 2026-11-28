import asyncio
import json

import pytest

from app import config
from app.services import ia, preparo
from app.services.memoria import new_memory


@pytest.fixture(autouse=True)
def limpar(monkeypatch):
    for name in ("_cache", "_perfis", "_ultima_pergunta", "_tasks"):
        getattr(preparo, name).clear()
    monkeypatch.setattr(config, "PREPARO_TTL", 60)
    monkeypatch.setattr(config, "PREPARO_MAX_ENTRADAS", 256)
    monkeypatch.setattr(config, "PREPARO_CONCORRENCIA", 2)


def pacote():
    return {"enunciado": "No futebol, resolva x² − 5x + 6 = 0.", "explicacoes": {lacuna: ia.explicar_fallback(lacuna, ["futebol"]) for lacuna in ia.LACUNAS}, "pergunta": preparo._pergunta_fixa(["futebol"])["pergunta"]}


def test_uma_sessao_por_perfil_sem_bloquear_dedupe_e_copia(monkeypatch):
    calls = []
    async def gerar(prompt, schema):
        calls.append(prompt)
        assert set(schema["properties"]) == {"enunciado", "explicacoes", "pergunta"}
        assert set(schema["properties"]["explicacoes"]["properties"]) == set(ia.LACUNAS)
        await asyncio.sleep(0)
        return pacote()
    monkeypatch.setattr(preparo, "gerar_estruturado", gerar)
    async def run():
        preparo.agendar_preparo("a1", ["futebol"], "funcao_2grau")
        preparo.agendar_preparo("a1", ["futebol"], "funcao_2grau")
        preparo.agendar_preparo("a2", ["futebol"], "funcao_2grau")
        assert calls == []
        assert preparo.obter_preparado("a1", "funcao_2grau", "enunciado") is None
        assert len(preparo._tasks) == 1
        await asyncio.gather(*list(preparo._tasks.values()))
        assert preparo.obter_preparado("a2", "funcao_2grau", "enunciado") == pacote()["enunciado"]
        copy = preparo.obter_preparado("a1", "funcao_2grau", "sinal_menos_b")
        copy["teoria"] = "alterado"
        assert preparo.obter_preparado("a1", "funcao_2grau", "sinal_menos_b")["teoria"] != "alterado"
        preparo.agendar_preparo("a1", ["futebol"], "funcao_2grau")
        assert not preparo._tasks
    asyncio.run(run())
    assert len(calls) == 1


def test_partes_invalidas_caem_em_fallback_isoladamente(monkeypatch):
    data = pacote()
    data["enunciado"] = "Resolva x² − 7x + 6 = 0."
    data["explicacoes"]["sinal_menos_b"]["teoria"] = "Uma penalidade anulada faz a pontuação aumentar."
    data["explicacoes"]["delta_sinal"]["formula"] = "Δ = 99"
    data["pergunta"] = "Qual seu endereço?"
    async def gerar(*args):
        return data
    monkeypatch.setattr(preparo, "gerar_estruturado", gerar)
    async def run():
        preparo.agendar_preparo("a", ["futebol"], "funcao_2grau")
        await asyncio.gather(*list(preparo._tasks.values()))
        assert "lance de futebol" in preparo.obter_preparado("a", "funcao_2grau", "enunciado")
        assert "7x" not in preparo.obter_preparado("a", "funcao_2grau", "enunciado")
        assert preparo.obter_preparado("a", "funcao_2grau", "sinal_menos_b") == data["explicacoes"]["sinal_menos_b"]
        assert preparo.obter_preparado("a", "funcao_2grau", "delta_sinal") == ia.explicar_fallback("delta_sinal", ["futebol"])
        assert preparo.obter_preparado("a", "funcao_2grau", "divide_so_raiz") == data["explicacoes"]["divide_so_raiz"]
        assert preparo.obter_preparado("a", "funcao_2grau", "perfil") == preparo._pergunta_fixa(["futebol"])
    asyncio.run(run())


def test_ttl():
    preparo._perfis[("a", "funcao_2grau")] = (0, "k")
    preparo._cache["k"] = (0, {"enunciado": "expirado"})
    assert preparo.obter_preparado("a", "funcao_2grau", "enunciado") is None


def test_pergunta_nao_linear_e_refinamento_fechado():
    perguntas = []
    for n in range(1, 14):
        result = preparo.talvez_pergunta_perfil("a1", ["futebol"], n)
        if result:
            perguntas.append(n)
            assert result["pergunta_id"] == "futebol_preferencia"
            assert all("refinamento" in o and "gosto" not in o for o in result["opcoes"])
            assert preparo.talvez_pergunta_perfil("a1", ["futebol"], n) is None
    assert perguntas and perguntas[0] >= 3
    assert all(b - a >= 3 for a, b in zip(perguntas, perguntas[1:]))
    memoria = new_memory("Ana", ["futebol", "musica", "arte"])
    refinada = preparo.refinar_perfil(memoria, "futebol_preferencia", "jogar")
    assert refinada.gostos == memoria.gostos and refinada.refinamentos == ["futebol_jogar"]
    assert preparo.refinar_perfil(memoria, "futebol_preferencia", "TEXTO LIVRE") == memoria


def test_modelo_e_refinamentos_invalidam_preparo(monkeypatch):
    calls = []
    async def gerar(prompt, schema):
        calls.append(json.loads(prompt[prompt.index("{"):]))
        return None
    monkeypatch.setattr(preparo, "gerar_estruturado", gerar)
    async def run():
        memoria = new_memory("Ana", ["futebol"])
        preparo.agendar_preparo("a", [], "funcao_2grau", memoria=memoria)
        await asyncio.gather(*list(preparo._tasks.values()))
        refinada = preparo.refinar_perfil(memoria, "futebol_preferencia", "jogar")
        preparo.agendar_preparo("a", [], "funcao_2grau", memoria=refinada)
        assert preparo.obter_preparado("a", "funcao_2grau", "enunciado") is None
        await asyncio.gather(*list(preparo._tasks.values()))
        preparo.agendar_preparo("a", ["games"], "funcao_2grau", contexto_base="Outro modelo: x**2 - 7*x + 12 = 0.", expressao="x**2 - 7*x + 12")
        assert preparo.obter_preparado("a", "funcao_2grau", "enunciado") is None
        await asyncio.gather(*list(preparo._tasks.values()))
        novo = preparo.obter_preparado("a", "funcao_2grau", "enunciado")
        assert "videogame" in novo and "7x" in novo and "**" not in novo
    asyncio.run(run())
    assert len(calls) == 3
    assert calls[1]["refinamentos"] == ["futebol_jogar"]


def test_shutdown_limpa_tarefas_na_fila():
    async def run():
        preparo.agendar_preparo("a", ["futebol"], "funcao_2grau")
        preparo.agendar_preparo("b", ["musica"], "funcao_2grau")
        await preparo.encerrar_preparos()
        assert not preparo._tasks
    asyncio.run(run())
