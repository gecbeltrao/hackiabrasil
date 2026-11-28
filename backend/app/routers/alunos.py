from fastapi import APIRouter, Depends, HTTPException
from supabase import Client

from app.db import get_db
from app.schemas import EntrarIn, EntrarOut

router = APIRouter(tags=["alunos"])


def normalizar_codigo(codigo: str) -> str:
    """'1a - 2026 ' -> '1A-2026'. Ignora maiúsculas/minúsculas e qualquer espaço.
    O banco guarda o código já normalizado (check em turmas.codigo)."""
    return "".join(codigo.split()).upper()


@router.post("/entrar", response_model=EntrarOut)
def entrar(dados: EntrarIn, db: Client = Depends(get_db)):
    """Tela Gostos. Código da turma + apelido + gostos; código vazio = modo livre.
    Grava só apelido, gostos e turma (alunos menores de idade)."""
    codigo = normalizar_codigo(dados.codigo_turma)
    turma = None
    if codigo:
        achadas = db.table("turmas").select("id, assunto").eq("codigo", codigo).limit(1).execute().data
        if not achadas:
            raise HTTPException(404, f"Turma com código '{codigo}' não encontrada. Confira com a professora.")
        turma = achadas[0]

    aluno = (
        db.table("alunos")
        .insert({"apelido": dados.apelido, "gostos": dados.gostos, "turma_id": turma["id"] if turma else None})
        .execute()
        .data[0]
    )
    return EntrarOut(
        aluno_id=aluno["id"],
        turma_id=turma["id"] if turma else None,
        assunto=turma["assunto"] if turma else None,
    )


@router.get("/aluno/{aluno_id}")
async def detalhe(aluno_id: str):
    """Detalhe do aluno no painel (rota menor, #15)."""
    raise HTTPException(501, "TODO(#15)")
