"""Supabase falso em memória: os testes nunca tocam o banco de verdade."""

import uuid

import pytest

from app.db import get_db
from main import app

# Mesma turma do seed (supabase/migrations/20261128030000_seed_turma_demo.sql).
TURMA_DEMO = {"id": "t-mat10a", "nome": "1º Ano A", "codigo": "MAT10A", "assunto": "funcao_2grau"}


class _Resposta:
    def __init__(self, data):
        self.data = data


class _Consulta:
    """Imita o encadeamento do supabase-py: table().select().eq().limit().execute().
    Respeita as colunas do select, como o PostgREST."""

    def __init__(self, banco: "FakeDB", linhas: list[dict]):
        self._banco = banco
        self._linhas = linhas
        self._colunas: list[str] | None = None
        self._filtros: list[tuple[str, object]] = []
        self._limite: int | None = None
        self._inserir: dict | None = None

    def select(self, colunas="*"):
        if colunas.strip() != "*":
            self._colunas = [c.strip() for c in colunas.split(",")]
        return self

    def eq(self, coluna, valor):
        self._filtros.append((coluna, valor))
        return self

    def limit(self, n):
        self._limite = n
        return self

    def insert(self, linha: dict):
        self._inserir = linha
        return self

    def execute(self):
        if self._banco.falha is not None:
            raise self._banco.falha
        if self._inserir is not None:
            linha = {"id": str(uuid.uuid4()), **self._inserir}
            self._linhas.append(linha)
            return _Resposta([] if self._banco.insert_sem_retorno else [dict(linha)])
        achadas = [l for l in self._linhas if all(l.get(c) == v for c, v in self._filtros)]
        if self._limite is not None:
            achadas = achadas[: self._limite]
        if self._colunas is not None:
            achadas = [{c: l[c] for c in self._colunas if c in l} for l in achadas]
        return _Resposta(achadas)


class FakeDB:
    def __init__(self):
        self.tabelas: dict[str, list[dict]] = {"turmas": [dict(TURMA_DEMO)], "alunos": []}
        self.falha: Exception | None = None  # exceção que todo execute() levanta
        self.insert_sem_retorno = False  # simula RLS/permissão: insert não devolve a linha

    def table(self, nome: str) -> _Consulta:
        return _Consulta(self, self.tabelas.setdefault(nome, []))


@pytest.fixture(autouse=True)
def db():
    fake = FakeDB()
    app.dependency_overrides[get_db] = lambda: fake
    yield fake
    app.dependency_overrides.pop(get_db, None)
