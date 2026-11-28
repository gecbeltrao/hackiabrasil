"""Supabase falso em memória: os testes nunca tocam o banco de verdade."""

import uuid

import pytest

from app.db import get_db
from main import app

TURMA_DEMO = {"id": "t-1a-2026", "nome": "1º ano A", "codigo": "1A-2026", "assunto": "funcao_2grau"}


class _Resposta:
    def __init__(self, data):
        self.data = data


class _Consulta:
    """Imita o encadeamento do supabase-py: table().select().eq().limit().execute()."""

    def __init__(self, linhas: list[dict]):
        self._linhas = linhas
        self._filtros: list[tuple[str, object]] = []
        self._limite: int | None = None
        self._inserir: dict | None = None

    def select(self, _colunas="*"):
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
        if self._inserir is not None:
            linha = {"id": str(uuid.uuid4()), **self._inserir}
            self._linhas.append(linha)
            return _Resposta([linha])
        achadas = [l for l in self._linhas if all(l.get(c) == v for c, v in self._filtros)]
        return _Resposta(achadas[: self._limite] if self._limite else achadas)


class FakeDB:
    def __init__(self):
        self.tabelas: dict[str, list[dict]] = {"turmas": [dict(TURMA_DEMO)], "alunos": []}

    def table(self, nome: str) -> _Consulta:
        return _Consulta(self.tabelas.setdefault(nome, []))


@pytest.fixture(autouse=True)
def db():
    fake = FakeDB()
    app.dependency_overrides[get_db] = lambda: fake
    yield fake
    app.dependency_overrides.pop(get_db, None)
