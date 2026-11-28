"""/entrar contra o Postgres de verdade (schema e seed de db/init).
Só roda com TEST_DATABASE_URL apontando para um banco criado pelo docker-compose:
  docker compose up -d db
  TEST_DATABASE_URL=postgresql://hackia:hackia@localhost:5432/hackiabrasil pytest tests/test_postgres.py
Grava alunos de teste e apaga no fim."""

import os

import psycopg
import pytest
from fastapi.testclient import TestClient

from app import config
from app.db import get_repo
from main import app

URL = os.getenv("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="defina TEST_DATABASE_URL para testar no Postgres")

client = TestClient(app)


@pytest.fixture
def banco_real(monkeypatch):
    app.dependency_overrides.pop(get_repo, None)  # tira o falso do conftest
    monkeypatch.setattr(config, "DATABASE_URL", URL)
    criados: list[str] = []
    yield criados
    with psycopg.connect(URL) as conn:
        conn.execute("delete from alunos where id = any(%s::uuid[])", (criados,))


def _entrar(codigo, gostos=("futebol",)):
    return client.post("/entrar", json={"codigo_turma": codigo, "apelido": "Ana", "gostos": list(gostos)})


def test_ana_entra_na_turma_do_seed(banco_real):
    r = _entrar(" mat 10a ")
    assert r.status_code == 200
    corpo = r.json()
    banco_real.append(corpo["aluno_id"])
    assert corpo["assunto"] == "funcao_2grau"
    with psycopg.connect(URL) as conn:
        aluno = conn.execute(
            "select a.apelido, a.gostos, t.codigo from alunos a join turmas t on t.id = a.turma_id where a.id = %s",
            (corpo["aluno_id"],),
        ).fetchone()
    assert aluno == ("Ana", ["futebol"], "MAT10A")
    assert corpo["turma_id"]


def test_modo_livre_no_banco(banco_real):
    r = _entrar("", gostos=[])
    assert r.status_code == 200
    banco_real.append(r.json()["aluno_id"])
    assert r.json()["turma_id"] is None


def test_codigo_inexistente_no_banco(banco_real):
    assert _entrar("ZZ99").status_code == 404


def test_banco_recusa_codigo_fora_do_formato():
    with psycopg.connect(URL) as conn, pytest.raises(psycopg.errors.CheckViolation):
        conn.execute("insert into turmas (nome, codigo) values ('x', 'mat 11b')")
