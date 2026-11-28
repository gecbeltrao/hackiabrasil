from fastapi import APIRouter, HTTPException

from app.schemas import Habilidade, Modelo, ModeloIn

router = APIRouter(tags=["habilidades"])


@router.get("/prerequisitos", response_model=list[Habilidade])
async def prerequisitos(assunto: str):
    """Modo livre: mapa feito à mão para funcao_2grau; outros assuntos a IA gera (#15)."""
    raise HTTPException(501, "TODO(#15)")


@router.post("/modelos", response_model=Modelo)
async def criar_modelo(dados: ModeloIn):
    """Professora anexa um modelo de questão (#15)."""
    raise HTTPException(501, "TODO(#15)")
