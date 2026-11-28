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

    def _todos(self, sql: str, params: tuple = ()) -> list[dict]:
        try:
            return self.conn.execute(sql, params).fetchall()
        except psycopg.Error as e:
            raise _indisponivel(e) from e

    # --- contas da demo (sem senha) ---

    def conta_por_login(self, login: str) -> dict | None:
        """Professora ou aluno com esse login (sem diferenciar maiúsculas)."""
        prof = self._um(
            "select 'professor' as perfil, id::text as id, nome from professores where lower(login) = lower(%s)",
            (login,),
        )
        if prof:
            return prof
        return self._um(
            """
            select 'aluno' as perfil, a.id::text as id, a.apelido as nome, a.gostos,
                   a.turma_id::text as turma_id, t.assunto
              from alunos a left join turmas t on t.id = a.turma_id
             where lower(a.login) = lower(%s)
            """,
            (login,),
        )

    def professor(self, professor_id: str) -> dict | None:
        return self._um(
            "select id::text as id, nome, materia, escola, cidade, uf from professores where id::text = %s",
            (professor_id,),
        )

    def turmas_da_professora(self, professor_id: str) -> list[dict]:
        return self._todos(
            """
            select id::text as id, nome, codigo, assunto from turmas
             where professor_id::text = %s order by codigo
            """,
            (professor_id,),
        )

    def turma(self, turma_id: str) -> dict | None:
        return self._um(
            """
            select t.id::text as id, t.nome, t.codigo, t.assunto, p.nome as professor, p.escola
              from turmas t left join professores p on p.id = t.professor_id
             where t.id::text = %s
            """,
            (turma_id,),
        )

    def codigo_em_uso(self, codigo: str) -> bool:
        return self._um("select 1 as x from turmas where codigo = %s", (codigo,)) is not None

    def criar_turma(self, professor_id: str, nome: str, codigo: str, assunto: str) -> str:
        return self._um(
            """
            insert into turmas (professor_id, nome, codigo, assunto)
            values (%s::uuid, %s, %s, %s) returning id::text as id
            """,
            (professor_id, nome, codigo, assunto),
        )["id"]

    def alunos_da_turma(self, turma_id: str) -> list[dict]:
        return self._todos(
            """
            select id::text as id, apelido, gostos, memoria from alunos
             where turma_id::text = %s order by criado_em, id
            """,
            (turma_id,),
        )

    def aluno(self, aluno_id: str) -> dict | None:
        return self._um(
            "select id::text as id, apelido, gostos, memoria, turma_id::text as turma_id from alunos where id::text = %s",
            (aluno_id,),
        )

    # --- habilidades e modelos ---

    def habilidades(self) -> dict[str, dict]:
        """{id: {id, titulo, descricao, prerequisitos}} do mapa no banco."""
        linhas = self._todos("select id, titulo, descricao, prerequisitos from habilidades")
        return {h["id"]: h for h in linhas}

    def criar_modelo(self, dados: dict) -> str:
        return self._um(
            """
            insert into modelos (habilidade_id, a, b, c, contexto_base, turma_id)
            values (%s, %s, %s, %s, %s, %s::uuid) returning id::text as id
            """,
            (dados["habilidade_id"], dados["a"], dados["b"], dados["c"], dados["contexto_base"] or None, dados["turma_id"]),
        )["id"]

    def modelos_da_turma(self, turma_id: str) -> list[dict]:
        return self._todos(
            """
            select id::text as id, habilidade_id, contexto_base from modelos
             where turma_id::text = %s order by criado_em desc
            """,
            (turma_id,),
        )

    def turma_por_codigo(self, codigo: str) -> dict | None:
        """{'id', 'assunto'} da turma com esse código (já normalizado), ou None."""
        return self._um("select id::text as id, assunto from turmas where codigo = %s", (codigo,))

    def login_em_uso(self, login: str) -> bool:
        """E-mail já usado por uma professora ou por um aluno (sem diferenciar maiúsculas)."""
        return self._um(
            "select (exists(select 1 from professores where lower(login) = lower(%s))"
            " or exists(select 1 from alunos where lower(login) = lower(%s))) as usado",
            (login, login),
        )["usado"]

    def criar_aluno(self, apelido: str, gostos: list[str], turma_id: str | None, login: str | None = None) -> str:
        linha = self._um(
            "insert into alunos (apelido, gostos, turma_id, login) values (%s, %s, %s, %s) returning id::text as id",
            (apelido, gostos, turma_id, login.lower() if login else None),
        )
        return linha["id"]

    def criar_professor(self, nome: str, login: str, escola: str | None) -> str:
        return self._um(
            "insert into professores (nome, login, escola) values (%s, %s, %s) returning id::text as id",
            (nome, login.lower(), escola),
        )["id"]


    def aluno_para_atualizar(self, aluno_id: str) -> dict | None:
        # Serializa as respostas do aluno e a leitura da revisão pendente.
        return self._um(
            "select id::text as id, apelido, gostos, memoria, turma_id::text as turma_id"
            " from alunos where id::text = %s for update",
            (aluno_id,),
        )

    def modelo_da_habilidade(self, habilidade_id: str, turma_id: str | None = None) -> dict | None:
        """O modelo mais recente que a professora publicou para a turma; senão, o geral da demo."""
        return self._um(
            """
            select a, b, c, contexto_base from modelos
             where habilidade_id = %s and (turma_id is null or turma_id::text = %s)
             order by (turma_id is not null) desc, criado_em desc, id limit 1
            """,
            (habilidade_id, turma_id),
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


def get_repo(conn: psycopg.Connection = Depends(get_db, scope="function")) -> Repo:
    return Repo(conn)
