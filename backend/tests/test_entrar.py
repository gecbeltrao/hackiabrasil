"""#11 POST /entrar: busca a turma pelo código e grava o aluno (Supabase falso, ver conftest)."""

import pytest
from fastapi.testclient import TestClient

from app.routers.alunos import normalizar_codigo
from main import app
from tests.conftest import TURMA_DEMO

client = TestClient(app)


def _entrar(codigo, apelido="Ana", gostos=("futebol",)):
    return client.post("/entrar", json={"codigo_turma": codigo, "apelido": apelido, "gostos": list(gostos)})


def test_ana_entra_na_turma_e_recebe_o_assunto(db):
    r = _entrar("1A-2026")
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["turma_id"] == TURMA_DEMO["id"]
    assert corpo["assunto"] == "funcao_2grau"
    [aluno] = db.tabelas["alunos"]
    assert corpo["aluno_id"] == aluno["id"]


@pytest.mark.parametrize("codigo", ["1a-2026", " 1A-2026 ", "1a - 2026", "1A-\t2026"])
def test_codigo_ignora_maiusculas_e_espacos(codigo):
    r = _entrar(codigo)
    assert r.status_code == 200
    assert r.json()["turma_id"] == TURMA_DEMO["id"]


def test_codigo_inexistente_404_com_mensagem(db):
    r = _entrar("9Z-0000")
    assert r.status_code == 404
    assert "9Z-0000" in r.json()["detail"]
    assert db.tabelas["alunos"] == []  # não cria aluno solto


@pytest.mark.parametrize("codigo", ["", "   "])
def test_modo_livre_cria_aluno_sem_turma(db, codigo):
    r = _entrar(codigo)
    assert r.status_code == 200
    assert r.json()["turma_id"] is None
    assert r.json()["assunto"] is None
    [aluno] = db.tabelas["alunos"]
    assert aluno["turma_id"] is None


def test_grava_so_apelido_gostos_e_turma(db):
    _entrar("1A-2026", apelido=" Ana ", gostos=["futebol", "música"])
    [aluno] = db.tabelas["alunos"]
    assert set(aluno) == {"id", "apelido", "gostos", "turma_id"}
    assert aluno == {**aluno, "apelido": "Ana", "gostos": ["futebol", "música"], "turma_id": TURMA_DEMO["id"]}


def test_cada_entrada_e_um_aluno_novo(db):
    a = _entrar("1A-2026").json()["aluno_id"]
    b = _entrar("1A-2026").json()["aluno_id"]
    assert a != b
    assert len(db.tabelas["alunos"]) == 2


def test_normalizar_codigo():
    assert normalizar_codigo(" 1a - 2026\n") == "1A-2026"
    assert normalizar_codigo("   ") == ""
