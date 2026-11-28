from fastapi import APIRouter, HTTPException

from app.schemas import Aluno, EntrarTurmaIn, ModeloQuestaoIn, Painel, Turma, TurmaIn

router = APIRouter(prefix="/turmas", tags=["turmas"])


@router.post("", response_model=Turma)
async def criar_turma(dados: TurmaIn):
    """Professor cria a turma e recebe um código para compartilhar."""
    raise HTTPException(501, "TODO")


@router.post("/entrar", response_model=Aluno)
async def entrar(dados: EntrarTurmaIn):
    """Aluno entra com o código, apelido e gostos."""
    raise HTTPException(501, "TODO")


@router.post("/{turma_id}/modelos")
async def anexar_modelo(turma_id: str, dados: ModeloQuestaoIn):
    """Professor anexa (e aprova) um modelo de questão."""
    raise HTTPException(501, "TODO")


@router.get("/{turma_id}/painel", response_model=Painel)
async def painel(turma_id: str):
    """Domina / aprendendo / travou por pré-requisito + alertas da turma."""
    raise HTTPException(501, "TODO")
