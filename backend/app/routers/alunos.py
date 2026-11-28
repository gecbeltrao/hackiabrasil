import re

import httpx
from fastapi import APIRouter, Depends, HTTPException
from postgrest.exceptions import APIError
from supabase import Client

from app.db import get_db
from app.schemas import EntrarIn, EntrarOut

router = APIRouter(tags=["alunos"])

# Mesma regra da migration 20261128020000: espaços ASCII + espaço não separável (U+00A0).
_ESPACOS = re.compile(r"[ \t\n\r\f\v ]")
# O banco só aceita códigos neste formato (check turmas_codigo_normalizado).
_CODIGO_VALIDO = re.compile(r"[A-Z0-9-]+")

BANCO_INDISPONIVEL = "Não foi possível falar com o banco agora. Tente de novo em instantes."


def normalizar_codigo(codigo: str) -> str:
    """' mat 10a ' -> 'MAT10A'. Ignora maiúsculas/minúsculas e espaços.
    O banco guarda o código já normalizado (check em turmas.codigo)."""
    return _ESPACOS.sub("", codigo).upper()


def _executar(consulta) -> list[dict]:
    """Roda a consulta no Supabase; falha de rede/API vira 503 com detail em JSON."""
    try:
        return consulta.execute().data
    except (APIError, httpx.HTTPError) as e:
        raise HTTPException(503, BANCO_INDISPONIVEL) from e


def _nao_encontrada(codigo: str) -> HTTPException:
    return HTTPException(404, f"Turma com código '{codigo}' não encontrada. Confira com a professora.")


@router.post("/entrar", response_model=EntrarOut)
def entrar(dados: EntrarIn, db: Client = Depends(get_db)):
    """Tela Gostos. Código da turma + apelido + gostos; código vazio = modo livre.
    Grava só apelido, gostos e turma (alunos menores de idade)."""
    codigo = normalizar_codigo(dados.codigo_turma)
    turma = None
    if codigo:
        if not _CODIGO_VALIDO.fullmatch(codigo):
            raise _nao_encontrada(codigo)  # nunca existe no banco: nem consulta
        achadas = _executar(db.table("turmas").select("id, assunto").eq("codigo", codigo).limit(1))
        if not achadas:
            raise _nao_encontrada(codigo)
        turma = achadas[0]

    criados = _executar(
        db.table("alunos").insert(
            {"apelido": dados.apelido, "gostos": dados.gostos, "turma_id": turma["id"] if turma else None}
        )
    )
    if not criados:  # insert sem a linha de volta (RLS/permissão da chave)
        raise HTTPException(503, BANCO_INDISPONIVEL)
    return EntrarOut(
        aluno_id=criados[0]["id"],
        turma_id=turma["id"] if turma else None,
        assunto=turma["assunto"] if turma else None,
    )


@router.get("/aluno/{aluno_id}")
async def detalhe(aluno_id: str):
    """Detalhe do aluno no painel (rota menor, #15)."""
    raise HTTPException(501, "TODO(#15)")
