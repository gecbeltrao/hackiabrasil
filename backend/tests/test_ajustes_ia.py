import asyncio

import main
from app.services import ia, memoria, painel


def test_preparo_demo_usa_modelo_da_turma(monkeypatch):
    aluno = {"id": "ana-id", "apelido": "Ana", "gostos": ["futebol"], "memoria": None, "turma_id": "t1"}

    class Repo:
        def conta_por_login(self, login):
            assert login == "ana@adaptia.demo"
            return {"id": aluno["id"], "perfil": "aluno"}

        def aluno(self, aluno_id):
            assert aluno_id == aluno["id"]
            return aluno

        def modelo_da_habilidade(self, habilidade, turma):
            assert (habilidade, turma) == ("funcao_2grau", "t1")
            return {"a": 1, "b": -5, "c": 6, "contexto_base": "Num chute"}

    def conexoes():
        yield object()

    monkeypatch.setattr(main, "Repo", lambda conn: Repo())
    monkeypatch.setattr(main, "get_db", conexoes)
    chamadas = []
    monkeypatch.setattr(main.preparo, "agendar_preparo", lambda *args, **kw: chamadas.append((args, kw)))
    asyncio.run(main._aquecer_demo())
    [(args, kw)] = chamadas
    assert args == ("ana-id", ["futebol"], "funcao_2grau")
    assert kw["expressao"] == "x**2 - 5*x + 6"
    assert kw["contexto_base"] == "Num chute: encontre as raízes de x² − 5x + 6 = 0."


def test_falha_no_preparo_da_demo_nao_propaga(monkeypatch, caplog):
    def falhar():
        raise RuntimeError("banco indisponível")

    monkeypatch.setattr(main, "_dados_preparo_demo", falhar)
    asyncio.run(main._aquecer_demo())
    assert "Pré-aquecimento da demo indisponível" in caplog.text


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
