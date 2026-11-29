import asyncio

from app.services import ia, memoria, painel


def test_alerta_reusa_texto_e_atualiza_contagens(monkeypatch):
    chamadas = []

    async def acao(lacuna):
        chamadas.append(lacuna)
        return "Revise com a reta numérica."

    monkeypatch.setattr(painel, "_textos_ia", {})
    monkeypatch.setattr(painel.config, "DEVIN_API_KEY", "teste")
    monkeypatch.setattr(painel.config, "DEVIN_ORG_ID", "teste")
    monkeypatch.setattr(painel.ia, "escrever_acao_alerta", acao)

    async def executar():
        lacuna = "sinal_menos_b"
        assert painel._texto_alerta(lacuna, 22, 38, []).startswith("22 de 38")
        assert painel._texto_alerta(lacuna, 21, 38, []).startswith("21 de 38")
        await asyncio.sleep(0)
        texto = painel._texto_alerta(lacuna, 20, 39, ["Bia"])
        assert texto.startswith("20 de 39")
        assert texto.endswith("Revise com a reta numérica.")
        assert chamadas == [lacuna]

    asyncio.run(executar())


def test_hifen_de_palavra_e_menos_matematico():
    assert ia.notacao_exibicao("Do meio-campo ao pré-jogo: x-y e 5-x") == "Do meio-campo ao pré-jogo: x−y e 5−x"


def test_memoria_ignora_gostos_que_nao_sao_texto():
    assert memoria.new_memory("Ana", [None, " Futebol ", 42, "musica"]).gostos == ["futebol", "musica"]
