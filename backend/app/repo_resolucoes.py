"""Onde ficam as análises de foto: Postgres (tabela `resolucoes`) ou memória.
Memória só serve para teste local sem Docker; no compose sempre é Postgres."""

import uuid
from typing import Any, Protocol

from app.db import banco_configurado, conexao


class Repo(Protocol):
    def criar(self, aluno_id: str, questao_id: str, foto_path: str) -> str: ...
    def concluir(self, analise_id: str, resultado: dict[str, Any], devin_url: str | None) -> None: ...
    def falhar(self, analise_id: str, mensagem: str) -> None: ...
    def obter(self, analise_id: str) -> dict[str, Any] | None: ...


class RepoMemoria:
    def __init__(self) -> None:
        self._d: dict[str, dict[str, Any]] = {}

    def criar(self, aluno_id: str, questao_id: str, foto_path: str) -> str:
        i = str(uuid.uuid4())
        self._d[i] = {"id": i, "aluno_id": aluno_id, "questao_id": questao_id, "foto_path": foto_path,
                      "status": "processando", "resultado": None, "devin_url": None, "mensagem": None}
        return i

    def concluir(self, analise_id: str, resultado: dict[str, Any], devin_url: str | None) -> None:
        self._d[analise_id].update(status="pronta", resultado=resultado, devin_url=devin_url)

    def falhar(self, analise_id: str, mensagem: str) -> None:
        self._d[analise_id].update(status="erro", mensagem=mensagem)

    def obter(self, analise_id: str) -> dict[str, Any] | None:
        return self._d.get(analise_id)


class RepoPostgres:
    def criar(self, aluno_id: str, questao_id: str, foto_path: str) -> str:
        with conexao() as db:
            linha = db.execute(
                "insert into resolucoes (aluno_id, questao_id, foto_path) values (%s, %s, %s) returning id",
                (aluno_id, questao_id, foto_path),
            ).fetchone()
        return str(linha["id"])

    def concluir(self, analise_id: str, resultado: dict[str, Any], devin_url: str | None) -> None:
        from psycopg.types.json import Jsonb

        with conexao() as db:
            db.execute(
                "update resolucoes set status = 'pronta', resultado = %s, devin_url = %s, atualizada_em = now() where id = %s",
                (Jsonb(resultado), devin_url, analise_id),
            )

    def falhar(self, analise_id: str, mensagem: str) -> None:
        with conexao() as db:
            db.execute(
                "update resolucoes set status = 'erro', mensagem = %s, atualizada_em = now() where id = %s",
                (mensagem, analise_id),
            )

    def obter(self, analise_id: str) -> dict[str, Any] | None:
        try:
            uuid.UUID(analise_id)
        except ValueError:
            return None
        with conexao() as db:
            return db.execute("select * from resolucoes where id = %s", (analise_id,)).fetchone()


_repo: Repo | None = None


def repo() -> Repo:
    global _repo
    if _repo is None:
        _repo = RepoPostgres() if banco_configurado() else RepoMemoria()
    return _repo
