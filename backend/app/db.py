"""Acesso ao Postgres da demo (docker-compose.yml na raiz). Sem autenticação na demo.

Uma conexão por requisição: commit se a rota terminar bem, rollback se der erro.
Banco fora do ar ou erro de SQL vira 503 com `detail` em JSON."""

from collections.abc import Iterator

import psycopg
from fastapi import Depends, HTTPException
from psycopg.rows import dict_row

from app import config

BANCO_INDISPONIVEL = "Não foi possível falar com o banco agora. Tente de novo em instantes."


def _indisponivel(e: Exception) -> HTTPException:
    return HTTPException(503, BANCO_INDISPONIVEL)


def get_db() -> Iterator[psycopg.Connection]:
    try:
        conn = psycopg.connect(config.DATABASE_URL, row_factory=dict_row, connect_timeout=3)
    except psycopg.Error as e:
        raise _indisponivel(e) from e
    with conn:  # commit/rollback e fecha
        yield conn


class Repo:
    """As consultas que as rotas usam. Nos testes, trocado por um falso (tests/conftest.py)."""

    def __init__(self, conn: psycopg.Connection):
        self.conn = conn

    def _um(self, sql: str, params: tuple) -> dict | None:
        try:
            return self.conn.execute(sql, params).fetchone()
        except psycopg.Error as e:
            raise _indisponivel(e) from e

    def turma_por_codigo(self, codigo: str) -> dict | None:
        """{'id', 'assunto'} da turma com esse código (já normalizado), ou None."""
        return self._um("select id::text as id, assunto from turmas where codigo = %s", (codigo,))

    def criar_aluno(self, apelido: str, gostos: list[str], turma_id: str | None) -> str:
        linha = self._um(
            "insert into alunos (apelido, gostos, turma_id) values (%s, %s, %s) returning id::text as id",
            (apelido, gostos, turma_id),
        )
        return linha["id"]


def get_repo(conn: psycopg.Connection = Depends(get_db)) -> Repo:
    return Repo(conn)
