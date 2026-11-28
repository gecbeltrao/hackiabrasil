"""Conexão com o Postgres do docker-compose (psycopg 3 + pool).

Uso numa rota:

    from app.db import get_db

    @router.get("/exemplo")
    def exemplo(db = Depends(get_db)):
        turma = db.execute("select id, nome from turmas where codigo = %s", ("MAT10A",)).fetchone()
        return turma  # dict, por causa do row_factory

As tabelas estão em backend/db/init/001_schema.sql e os dados da demo em 002_seed.sql.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from fastapi import HTTPException

from app import config

BANCO_INDISPONIVEL = "Não foi possível falar com o banco agora. Tente de novo em instantes."


@lru_cache
def _pool():
    from psycopg.rows import dict_row
    from psycopg_pool import ConnectionPool

    if not config.DATABASE_URL:
        raise RuntimeError("Defina DATABASE_URL (o docker-compose já define).")
    return ConnectionPool(config.DATABASE_URL, min_size=1, max_size=10, kwargs={"row_factory": dict_row}, open=True)


@contextmanager
def conexao() -> Iterator:
    """Conexão com commit automático no fim do bloco (rollback se der erro)."""
    import psycopg

    try:
        with _pool().connection() as conn:
            yield conn
    except psycopg.OperationalError as e:
        raise HTTPException(503, BANCO_INDISPONIVEL) from e


def get_db():
    """Dependência do FastAPI: `db = Depends(get_db)`."""
    with conexao() as conn:
        yield conn


def banco_configurado() -> bool:
    return bool(config.DATABASE_URL)
