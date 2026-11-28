from fastapi import APIRouter, HTTPException

from app.schemas import Questao, RespostaIn, RespostaOut

router = APIRouter(prefix="/questoes", tags=["questoes"])


@router.post("/proxima", response_model=Questao)
async def proxima(aluno_id: str):
    """Questão contextualizada com os gostos do aluno (gabarito conferido com SymPy)."""
    raise HTTPException(501, "TODO")


@router.post("/{questao_id}/responder", response_model=RespostaOut)
async def responder(questao_id: str, dados: RespostaIn):
    """Acertou: avança. Errou: diagnóstico -> revisão da base -> volta à questão."""
    raise HTTPException(501, "TODO")
