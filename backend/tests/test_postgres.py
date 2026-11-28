"""/entrar contra o Postgres de verdade (schema e seed de db/init).
Só roda com TEST_DATABASE_URL apontando para um banco criado pelo docker-compose:
  docker compose up -d db
  TEST_DATABASE_URL=postgresql://hackia:hackia@localhost:5432/hackiabrasil pytest tests/test_postgres.py
Grava alunos de teste e apaga no fim."""

import os

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from app import config
from app.db import Repo, get_repo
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


# --- Rotas menores (#15) ---

def test_prerequisitos_do_mapa_feito_a_mao(banco_real):
    r = client.get("/prerequisitos", params={"assunto": "funcao_2grau"})
    assert r.status_code == 200
    assert {h["id"] for h in r.json()} == {"funcao_2grau", "bhaskara", "equacao_2grau", "regra_sinais", "potencias", "fracoes"}


def test_modelo_salvo_e_reenviado_mantem_id(banco_real):
    corpo = {"habilidade_id": "funcao_2grau", "a": 1, "b": -7, "c": 12, "contexto_base": "teste #15"}
    try:
        r1 = client.post("/modelos", json=corpo)
        r2 = client.post("/modelos", json={**corpo, "contexto_base": "teste #15 de novo"})
        assert r1.status_code == r2.status_code == 200
        assert r1.json()["id"] == r2.json()["id"]
    finally:
        with psycopg.connect(URL) as conn:
            conn.execute("delete from modelos where habilidade_id = 'funcao_2grau' and a = 1 and b = -7 and c = 12")


def test_questao_usa_o_modelo_salvo_mais_recente(banco_real):
    def modelo_atual():
        with psycopg.connect(URL, row_factory=dict_row) as conn:
            return Repo(conn).modelo_da_habilidade("funcao_2grau")

    corpos = [
        {"habilidade_id": "funcao_2grau", "a": 1, "b": -7, "c": 12, "contexto_base": "primeiro"},
        {"habilidade_id": "funcao_2grau", "a": 2, "b": -3, "c": 1, "contexto_base": "segundo"},
    ]
    try:
        for corpo in corpos:
            assert client.post("/modelos", json=corpo).status_code == 200
            assert modelo_atual() == {k: corpo[k] for k in ("a", "b", "c", "contexto_base")}
        assert client.post("/modelos", json=corpos[0]).status_code == 200
        assert modelo_atual()["contexto_base"] == "primeiro"
    finally:
        with psycopg.connect(URL) as conn:
            conn.execute("delete from modelos where habilidade_id = 'funcao_2grau' and (a, b, c) in ((1, -7, 12), (2, -3, 1))")


def test_detalhe_do_aluno_no_banco(banco_real):
    aluno_id = _entrar("MAT10A").json()["aluno_id"]
    banco_real.append(aluno_id)
    q = client.post("/questao", json={"aluno_id": aluno_id, "habilidade_id": "funcao_2grau"}).json()
    with psycopg.connect(URL) as conn:
        gabarito = conn.execute("select gabarito from questoes where id = %s", (q["questao_id"],)).fetchone()[0]
    client.post("/responder", json={"aluno_id": aluno_id, "questao_id": q["questao_id"], "alternativa_id": gabarito})
    r = client.get(f"/aluno/{aluno_id}")
    assert r.status_code == 200
    assert r.json()["questoes_feitas"] == 1 and r.json()["taxa_acerto"] == 1.0
    assert client.get("/aluno/00000000-0000-0000-0000-000000000000").status_code == 404
