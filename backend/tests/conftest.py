"""Banco falso em memória: os testes de rota nunca tocam o Postgres.
O SQL de verdade é testado em test_postgres.py (só com TEST_DATABASE_URL)."""

import uuid

import pytest

from app.db import get_repo
from main import app

# Mesma turma do seed (db/init/02_seed.sql).
TURMA_DEMO = {"id": "t-mat10a", "codigo": "MAT10A", "assunto": "funcao_2grau"}


class FakeRepo:
    def __init__(self):
        self.turmas: list[dict] = [dict(TURMA_DEMO)]
        self.alunos: list[dict] = []

    def turma_por_codigo(self, codigo: str) -> dict | None:
        achada = next((t for t in self.turmas if t["codigo"] == codigo), None)
        return {"id": achada["id"], "assunto": achada["assunto"]} if achada else None

    def criar_aluno(self, apelido: str, gostos: list[str], turma_id: str | None) -> str:
        aluno = {"id": str(uuid.uuid4()), "apelido": apelido, "gostos": gostos, "turma_id": turma_id}
        self.alunos.append(aluno)
        return aluno["id"]


@pytest.fixture(autouse=True)
def db():
    fake = FakeRepo()
    app.dependency_overrides[get_repo] = lambda: fake
    yield fake
    app.dependency_overrides.pop(get_repo, None)
