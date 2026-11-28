"""Cadastro com e-mail no Postgres de verdade. Só roda com TEST_DATABASE_URL."""

import os
import uuid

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
    app.dependency_overrides.pop(get_repo, None)
    monkeypatch.setattr(config, "DATABASE_URL", URL)
    sufixo = uuid.uuid4().hex[:8]
    yield sufixo
    with psycopg.connect(URL) as conn:
        conn.execute("delete from alunos where login like %s", (f"%{sufixo}%",))
        conn.execute("delete from professores where login like %s", (f"%{sufixo}%",))


def test_aluno_e_professora_com_email_no_banco(banco_real):
    email_aluno, email_prof = f"aluno-{banco_real}@teste.com", f"prof-{banco_real}@teste.com"
    r = client.post("/entrar", json={"codigo_turma": "MAT10A", "apelido": "Teste", "gostos": ["games"], "login": email_aluno})
    assert r.status_code == 200
    assert client.post("/login", json={"login": email_aluno}).json()["id"] == r.json()["aluno_id"]
    assert client.post("/entrar", json={"codigo_turma": "", "apelido": "Outro", "login": email_aluno}).status_code == 409

    p = client.post("/professores", json={"nome": "Profa. Teste", "login": email_prof})
    assert p.status_code == 201
    assert client.post("/login", json={"login": email_prof}).json()["perfil"] == "professor"
