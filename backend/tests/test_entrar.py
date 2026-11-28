"""#11 POST /entrar: busca a turma pelo código e grava o aluno (Supabase falso, ver conftest)."""

import httpx
import pytest
from fastapi.testclient import TestClient
from postgrest.exceptions import APIError

from app.routers.alunos import BANCO_INDISPONIVEL, normalizar_codigo
from main import app
from tests.conftest import TURMA_DEMO

client = TestClient(app)


def _entrar(codigo, apelido="Ana", gostos=("futebol",)):
    return client.post("/entrar", json={"codigo_turma": codigo, "apelido": apelido, "gostos": list(gostos)})


def test_ana_entra_na_turma_e_recebe_o_assunto(db):
    r = _entrar("MAT10A")
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["turma_id"] == TURMA_DEMO["id"]
    assert corpo["assunto"] == "funcao_2grau"
    [aluno] = db.tabelas["alunos"]
    assert corpo["aluno_id"] == aluno["id"]


@pytest.mark.parametrize("codigo", ["mat10a", " MAT10A ", "mat 10a", "MAT\t10A", "MAT 10A"])
def test_codigo_ignora_maiusculas_e_espacos(codigo):
    r = _entrar(codigo)
    assert r.status_code == 200
    assert r.json()["turma_id"] == TURMA_DEMO["id"]


@pytest.mark.parametrize("codigo", ["9Z-0000", "MAT10A%", "MAT_10A", "MAT10Á"])
def test_codigo_inexistente_ou_invalido_404_com_mensagem(db, codigo):
    r = _entrar(codigo)
    assert r.status_code == 404
    assert "não encontrada" in r.json()["detail"]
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
    _entrar("MAT10A", apelido=" Ana ", gostos=["futebol", "musica"])
    [aluno] = db.tabelas["alunos"]
    assert set(aluno) == {"id", "apelido", "gostos", "turma_id"}
    assert aluno == {**aluno, "apelido": "Ana", "gostos": ["futebol", "musica"], "turma_id": TURMA_DEMO["id"]}


def test_cada_entrada_e_um_aluno_novo(db):
    a = _entrar("MAT10A").json()["aluno_id"]
    b = _entrar("MAT10A").json()["aluno_id"]
    assert a != b
    assert len(db.tabelas["alunos"]) == 2


# --- gostos: catálogo do app, até 3 ---

def test_ate_tres_gostos_do_catalogo():
    assert _entrar("", gostos=["futebol", "games", "arte"]).status_code == 200
    assert _entrar("", gostos=[]).status_code == 200


@pytest.mark.parametrize(
    "gostos",
    [["futebol", "games", "arte", "skate"], ["música"], ["xadrez"], [""]],
)
def test_gostos_fora_do_catalogo_ou_demais_422(db, gostos):
    assert _entrar("", gostos=gostos).status_code == 422
    assert db.tabelas["alunos"] == []


# --- banco indisponível: 503 com detail em JSON ---

@pytest.mark.parametrize(
    "falha",
    [httpx.ConnectError("sem rede"), APIError({"message": "boom", "code": "500", "hint": None, "details": None})],
)
@pytest.mark.parametrize("codigo", ["MAT10A", ""])
def test_falha_do_banco_vira_503(db, falha, codigo):
    db.falha = falha
    r = _entrar(codigo)
    assert r.status_code == 503
    assert r.json() == {"detail": BANCO_INDISPONIVEL}


def test_insert_sem_retorno_vira_503(db):
    db.insert_sem_retorno = True
    r = _entrar("MAT10A")
    assert r.status_code == 503
    assert r.json() == {"detail": BANCO_INDISPONIVEL}


def test_normalizar_codigo():
    assert normalizar_codigo(" mat 10a\n") == "MAT10A"
    assert normalizar_codigo("MAT 10A") == "MAT10A"
    assert normalizar_codigo("   ") == ""
