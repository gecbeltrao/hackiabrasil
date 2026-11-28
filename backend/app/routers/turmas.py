from fastapi import APIRouter

from app import mocks
from app.schemas import Painel

router = APIRouter(tags=["turmas"])


@router.get("/turma/{turma_id}/painel", response_model=Painel)
async def painel(turma_id: str):
    """Painel da professora. Contagens pelo código; alerta quando a mesma lacuna
    atinge >= config.ALERTA_LIMIAR da turma; a IA só escreve o texto do alerta.
    TODO(#14): calcular a partir de `respostas`."""
    return mocks.painel(turma_id)
