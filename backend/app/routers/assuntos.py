from fastapi import APIRouter, HTTPException

from app.schemas import Prerequisito

router = APIRouter(prefix="/assuntos", tags=["assuntos"])


@router.get("/{assunto_id}/prerequisitos", response_model=list[Prerequisito])
async def prerequisitos(assunto_id: str):
    """Mapa de pré-requisitos (função do 2º grau revisado à mão; outros via IA)."""
    raise HTTPException(501, "TODO")
