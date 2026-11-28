"""Tabela resolucoes no Postgres de verdade (db/init/04_resolucoes.sql).
Só roda com TEST_DATABASE_URL:
  docker compose up -d db
  TEST_DATABASE_URL=postgresql://hackia:hackia@localhost:5432/hackiabrasil pytest tests/test_resolucao_postgres.py"""

import os

import psycopg
import pytest

from app import config
from app.routers import resolucao

URL = os.getenv("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="defina TEST_DATABASE_URL para testar no Postgres")


@pytest.fixture
def repo(monkeypatch):
    monkeypatch.setattr(config, "DATABASE_URL", URL)
    r = resolucao.RepoResolucoes()
    criados: list[str] = []
    yield r, criados
    with psycopg.connect(URL) as conn:
        conn.execute("delete from resolucoes where id = any(%s::uuid[])", (criados,))


def test_ciclo_completo_no_banco(repo):
    r, criados = repo
    i = r.criar("a1", "q1", "/tmp/x.jpg")
    criados.append(i)
    assert r.obter(i)["status"] == "processando"
    r.concluir(i, {"legivel": True, "passos": [], "erro": None}, "https://app.devin.ai/sessions/devin-x")
    linha = r.obter(i)
    assert linha["status"] == "pronta"
    assert linha["resultado"] == {"legivel": True, "passos": [], "erro": None}
    assert linha["devin_url"].endswith("devin-x")


def test_falha_grava_mensagem(repo):
    r, criados = repo
    i = r.criar("a1", "q1", "/tmp/x.jpg")
    criados.append(i)
    r.falhar(i, "foto ilegível")
    assert r.obter(i)["status"] == "erro"
    assert r.obter(i)["mensagem"] == "foto ilegível"


def test_id_invalido_nao_vai_ao_banco(repo):
    r, _ = repo
    assert r.obter("nao-e-uuid") is None
