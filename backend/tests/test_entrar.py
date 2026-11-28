"""#11 POST /entrar: busca a turma pelo código e grava o aluno (banco falso, ver conftest)."""

import psycopg
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app import config
from app.db import BANCO_INDISPONIVEL, Repo, get_repo
from app.routers.alunos import normalizar_codigo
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
    [aluno] = db.alunos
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
    assert db.alunos == []  # não cria aluno solto


@pytest.mark.parametrize("codigo", ["", "   "])
def test_modo_livre_cria_aluno_sem_turma(db, codigo):
    r = _entrar(codigo)
    assert r.status_code == 200
    assert r.json()["turma_id"] is None
    assert r.json()["assunto"] is None
    [aluno] = db.alunos
    assert aluno["turma_id"] is None


def test_grava_so_apelido_gostos_e_turma(db):
    _entrar("MAT10A", apelido=" Ana ", gostos=["futebol", "musica"])
    [aluno] = db.alunos
    assert aluno == {**aluno, "apelido": "Ana", "gostos": ["futebol", "musica"], "turma_id": TURMA_DEMO["id"]}


def test_cada_entrada_e_um_aluno_novo(db):
    a = _entrar("MAT10A").json()["aluno_id"]
    b = _entrar("MAT10A").json()["aluno_id"]
    assert a != b
    assert len(db.alunos) == 2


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
    assert db.alunos == []


# --- banco indisponível: 503 com detail em JSON ---

@pytest.mark.parametrize("codigo", ["MAT10A", ""])
def test_banco_fora_do_ar_vira_503(monkeypatch, codigo):
    app.dependency_overrides.pop(get_repo)  # usa a conexão de verdade...
    monkeypatch.setattr(config, "DATABASE_URL", "postgresql://x:x@127.0.0.1:1/nada")  # ...num banco que não existe
    r = _entrar(codigo)
    assert r.status_code == 503
    assert r.json() == {"detail": BANCO_INDISPONIVEL}


class _ConexaoQuebrada:
    def execute(self, *_):
        raise psycopg.OperationalError("conexão caiu")


@pytest.mark.parametrize(
    "chamada",
    [lambda r: r.turma_por_codigo("MAT10A"), lambda r: r.criar_aluno("Ana", [], None)],
)
def test_erro_de_sql_vira_503(chamada):
    with pytest.raises(HTTPException) as erro:
        chamada(Repo(_ConexaoQuebrada()))
    assert erro.value.status_code == 503
    assert erro.value.detail == BANCO_INDISPONIVEL


def test_normalizar_codigo():
    assert normalizar_codigo(" mat 10a\n") == "MAT10A"
    assert normalizar_codigo("MAT 10A") == "MAT10A"
    assert normalizar_codigo("   ") == ""


@pytest.mark.parametrize("campo", ["apelido", "codigo_turma"])
def test_caractere_de_controle_vira_422_e_nao_chega_no_banco(db, campo):
    corpo = {"codigo_turma": "", "apelido": "Ana", "gostos": [], campo: "A\x00na"}
    r = client.post("/entrar", json=corpo)
    assert r.status_code == 422
    assert db.alunos == []
