from fastapi import APIRouter, HTTPException

from app import mocks
from app.schemas import EntrarIn, EntrarOut

router = APIRouter(tags=["alunos"])


@router.post("/entrar", response_model=EntrarOut)
async def entrar(dados: EntrarIn):
    """Tela Gostos. Código da turma + apelido + gostos; código vazio = modo livre.
    TODO(#11): buscar a turma pelo código e gravar o aluno (só apelido e gostos)."""
    return mocks.entrar(dados)


@router.get("/aluno/{aluno_id}")
async def detalhe(aluno_id: str):
    """Detalhe do aluno no painel (rota menor, #15)."""
    raise HTTPException(501, "TODO(#15)")
