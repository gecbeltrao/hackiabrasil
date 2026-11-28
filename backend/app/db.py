"""Acesso ao Postgres da demo (docker-compose.yml na raiz). Sem autenticação na demo.

Uma conexão por requisição: commit se a rota terminar bem, rollback se der erro.
Banco fora do ar ou erro de SQL vira 503 com `detail` em JSON."""

from collections.abc import Iterator

import psycopg
from fastapi import Depends, HTTPException
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app import config

BANCO_INDISPONIVEL = "Não foi possível falar com o banco agora. Tente de novo em instantes."


def _indisponivel(e: Exception) -> HTTPException:
    return HTTPException(503, BANCO_INDISPONIVEL)


def get_db() -> Iterator[psycopg.Connection]:
    try:
        conn = psycopg.connect(config.DATABASE_URL, row_factory=dict_row, connect_timeout=3)
    except psycopg.Error as e:
        raise _indisponivel(e) from e
    try:
        with conn:  # commit/rollback e fecha
            yield conn
    except psycopg.Error as e:
        raise _indisponivel(e) from e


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


    def aluno_para_atualizar(self, aluno_id: str) -> dict | None:
        # Serializa as respostas do aluno e a leitura da revisão pendente.
        return self._um(
            "select id::text as id, apelido, gostos, memoria from alunos where id::text = %s for update",
            (aluno_id,),
        )

    def modelo_da_habilidade(self, habilidade_id: str) -> dict | None:
        return self._um(
            "select a, b, c, contexto_base from modelos where habilidade_id = %s order by criado_em desc, id limit 1",
            (habilidade_id,),
        )

    def ultima_revisao(self, aluno_id: str) -> dict | None:
        return self._um(
            """
            select r.proxima_habilidade as habilidade_id, coalesce(q.origem_id, q.id)::text as origem_id,
                   case when q.origem_id is null then r.lacuna else q.lacuna_revisada end as lacuna_revisada
              from respostas r join questoes q on q.id = r.questao_id
             where r.aluno_id = %s
             order by r.ordem desc limit 1
            """,
            (aluno_id,),
        )

    def criar_questao(self, aluno_id: str, questao: dict) -> str:
        linha = self._um(
            """
            insert into questoes
                (aluno_id, modelo_id, habilidade_id, enunciado, contexto_base,
                 expressao, alternativas, gabarito, resolucao, origem_id, lacuna_revisada)
            values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            returning id::text as id
            """,
            (
                aluno_id, questao["modelo_id"], questao["habilidade_id"], questao["enunciado"],
                questao["contexto_base"], questao["expressao"], Jsonb(questao["alternativas"]),
                questao["gabarito"], Jsonb(questao["resolucao"]), questao["origem_id"], questao["lacuna_revisada"],
            ),
        )
        return linha["id"]

    def questao_do_aluno(self, aluno_id: str, questao_id: str) -> dict | None:
        return self._um(
            """
            select habilidade_id, contexto_base, expressao, alternativas, gabarito, resolucao,
                   origem_id::text as origem_id, lacuna_revisada
              from questoes where aluno_id = %s and id::text = %s
            """,
            (aluno_id, questao_id),
        )

    def registrar_resposta(
        self, aluno_id: str, questao_id: str, resposta: dict, memoria: dict
    ) -> None:
        self._um(
            """
            insert into respostas
                (aluno_id, questao_id, alternativa_id, correta, lacuna, proxima_habilidade, resolucao)
            values (%s, %s, %s, %s, %s, %s, %s) returning id
            """,
            (
                aluno_id, questao_id, resposta["alternativa_id"], resposta["correta"],
                resposta["lacuna"], resposta["proxima_habilidade"], resposta["resolucao"],
            ),
        )
        self._um(
            "update alunos set memoria = %s where id = %s returning id",
            (Jsonb(memoria), aluno_id),
        )


    def _varios(self, sql: str, params: tuple) -> list[dict]:
        try:
            return self.conn.execute(sql, params).fetchall()
        except psycopg.Error as e:
            raise _indisponivel(e) from e

    def mapa_habilidades(self, raiz: str) -> list[dict]:
        """A habilidade e todos os seus pré-requisitos (tabela habilidades, feita à mão)."""
        return self._varios(
            """
            with recursive mapa(id) as (
                select id from habilidades where id = %s
                union
                select unnest(h.prerequisitos) from habilidades h join mapa m on h.id = m.id
            )
            select h.id, h.titulo, h.prerequisitos from habilidades h join mapa m on m.id = h.id order by h.id
            """,
            (raiz,),
        )

    def criar_modelo(self, modelo: dict) -> str:
        """Mesmo (habilidade, a, b, c) já salvo: atualiza o contexto, volta a ser o mais recente e devolve o mesmo id."""
        linha = self._um(
            """
            insert into modelos (habilidade_id, a, b, c, contexto_base) values (%s, %s, %s, %s, %s)
            on conflict (habilidade_id, a, b, c) do update set contexto_base = excluded.contexto_base, criado_em = now()
            returning id::text as id
            """,
            (modelo["habilidade_id"], modelo["a"], modelo["b"], modelo["c"], modelo["contexto_base"]),
        )
        return linha["id"]

    def detalhe_aluno(self, aluno_id: str) -> dict | None:
        """{'id', 'apelido', 'turma_id', 'memoria', 'questoes_feitas', 'acertos'} ou None."""
        return self._um(
            """
            select a.id::text as id, a.apelido, a.turma_id::text as turma_id, a.memoria,
                   count(r.id)::int as questoes_feitas, count(r.id) filter (where r.correta)::int as acertos
              from alunos a left join respostas r on r.aluno_id = a.id
             where a.id::text = %s
             group by a.id
            """,
            (aluno_id,),
        )


def get_repo(conn: psycopg.Connection = Depends(get_db, scope="function")) -> Repo:
    return Repo(conn)
