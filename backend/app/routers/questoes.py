from fastapi import APIRouter, HTTPException

from app import mocks
from app.schemas import QuestaoIn, QuestaoOut, ResponderIn, ResponderOut

router = APIRouter(tags=["questoes"])


@router.post("/questao", response_model=QuestaoOut)
async def questao(dados: QuestaoIn):
    """Tela Questão (e Revisão). Gabarito e alternativas pelo SymPy; a IA só reescreve
    o enunciado com os gostos. O gabarito não vai para o app.
    TODO(#12): montar a partir de um modelo (SymPy + Devin) e salvar em `questoes`."""
    q = mocks.questao(dados.habilidade_id)
    if q is None:
        raise HTTPException(404, f"Sem questão para a habilidade '{dados.habilidade_id}'")
    return q


@router.post("/responder", response_model=ResponderOut, response_model_exclude_none=True)
async def responder(dados: ResponderIn):
    """Tela Diagnóstico. A lacuna vem da alternativa escolhida (cada errada = um erro).
    TODO(#13): comparar com o gabarito salvo, explicação via Devin, gravar em `respostas`."""
    try:
        r = mocks.responder(dados)
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    if r is None:
        raise HTTPException(404, f"Questão '{dados.questao_id}' não encontrada")
    return r
