from fastapi import APIRouter, HTTPException

from app.schemas import Aluno, AlunoIn

router = APIRouter(prefix="/alunos", tags=["alunos"])


@router.post("", response_model=Aluno)
async def criar_aluno(dados: AlunoIn):
    """Modo livre: aluno sem turma."""
    raise HTTPException(501, "TODO")


@router.get("/{aluno_id}")
async def detalhe(aluno_id: str):
    """Detalhe para o painel: dominados, com dificuldade, taxa de acerto."""
    raise HTTPException(501, "TODO")
