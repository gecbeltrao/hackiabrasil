"""A 1ª questão já vem escrita pelo Devin (com o gosto do aluno), com espera limitada."""

import asyncio

import pytest

from fastapi.testclient import TestClient

from app import config
from app.routers import questoes as rotas_questoes
from app.services import preparo
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def cache_limpo():
    """O texto preparado é guardado por perfil (gostos + modelo), não por aluno: limpa entre testes."""
    for coisa in (preparo._cache, preparo._perfis, preparo._tasks):
        coisa.clear()
    yield

TEXTO_DEVIN = "Na pista de skate, a Ana treina uma manobra nova. Encontre as raízes de x² − 5x + 6 = 0."


def _novo_aluno(codigo="MAT10A", gostos=("skate",)):
    return client.post("/entrar", json={"codigo_turma": codigo, "apelido": "Ana", "gostos": list(gostos)}).json()


def _devin_falso(monkeypatch, demora=0.05):
    async def gerar(prompt, schema):
        await asyncio.sleep(demora)
        return {"enunciado": TEXTO_DEVIN, "explicacoes": {}, "pergunta": ""}
    monkeypatch.setattr(preparo, "gerar_estruturado", gerar)


def test_primeira_questao_ja_vem_do_devin(monkeypatch):
    _devin_falso(monkeypatch)
    aluno = _novo_aluno()["aluno_id"]
    q = client.post("/questao", json={"aluno_id": aluno, "habilidade_id": "funcao_2grau"}).json()
    assert q["enunciado"] == TEXTO_DEVIN


def test_devin_lento_usa_texto_pronto_sem_travar(monkeypatch):
    _devin_falso(monkeypatch, demora=1)
    monkeypatch.setattr(config, "PREPARO_ESPERA", 0.05)
    aluno = _novo_aluno()["aluno_id"]
    q = client.post("/questao", json={"aluno_id": aluno, "habilidade_id": "funcao_2grau"}).json()
    assert q["enunciado"] != TEXTO_DEVIN
    assert "skate" in q["enunciado"].lower()  # o texto pronto já cita o gosto


def test_entrar_na_turma_ja_comeca_a_preparar(monkeypatch):
    chamadas = []
    async def registra(aluno_id, habilidade):
        chamadas.append((aluno_id, habilidade))
    monkeypatch.setattr(rotas_questoes, "pre_aquecer", registra)
    aluno = _novo_aluno()["aluno_id"]
    assert chamadas == [(aluno, "funcao_2grau")]


def test_modo_livre_nao_prepara_assunto_que_ainda_nao_escolheu(monkeypatch):
    chamadas = []
    async def registra(*a):
        chamadas.append(a)
    monkeypatch.setattr(rotas_questoes, "pre_aquecer", registra)
    _novo_aluno(codigo="")
    assert chamadas == []


def test_segundo_aluno_com_o_mesmo_gosto_reaproveita_o_texto(monkeypatch):
    _devin_falso(monkeypatch)
    primeiro = _novo_aluno()["aluno_id"]
    client.post("/questao", json={"aluno_id": primeiro, "habilidade_id": "funcao_2grau"})

    async def nao_chamar(*a):
        raise AssertionError("não deveria chamar o Devin de novo")
    monkeypatch.setattr(preparo, "gerar_estruturado", nao_chamar)
    segundo = _novo_aluno()["aluno_id"]
    q = client.post("/questao", json={"aluno_id": segundo, "habilidade_id": "funcao_2grau"}).json()
    assert q["enunciado"] == TEXTO_DEVIN
