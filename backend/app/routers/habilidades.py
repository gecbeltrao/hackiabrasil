from fastapi import APIRouter, Depends, HTTPException, Query
from starlette.concurrency import run_in_threadpool

from app.db import Repo, get_repo
from app.schemas import Habilidade, Modelo, ModeloIn
from app.services import ia
from app.services.questoes import CONTEUDOS, ModeloInvalido, gerar_para_habilidade, prerequisitos as pre_catalogo

router = APIRouter(tags=["habilidades"])

MAPA_FEITO_A_MAO = "funcao_2grau"
N_ALTERNATIVAS = 4


@router.get("/prerequisitos", response_model=list[Habilidade])
async def prerequisitos(
    assunto: str = Query(min_length=1, max_length=80),
    repo: Repo = Depends(get_repo, scope="function"),
):
    """Modo livre. funcao_2grau: mapa feito à mão (tabela habilidades). Conteúdo do catálogo
    (services/questoes): mapa do catálogo. Qualquer outro assunto: a IA gera na hora."""
    assunto = assunto.strip()
    if not assunto:
        raise HTTPException(422, "Informe o assunto.")
    if assunto == MAPA_FEITO_A_MAO:
        linhas = await run_in_threadpool(repo.mapa_habilidades, assunto)
        return [Habilidade(**linha) for linha in linhas]
    if assunto in CONTEUDOS:
        mapa = [*pre_catalogo(assunto), CONTEUDOS[assunto]]
        return [Habilidade(id=c.id, titulo=c.titulo, prerequisitos=list(c.prerequisitos)) for c in mapa]
    mapa = await ia.gerar_prerequisitos(assunto)
    if not mapa:
        raise HTTPException(503, "Não consegui montar o mapa desse assunto agora. Tente de novo em instantes.")
    return mapa


def validar_coeficientes(habilidade_id: str, a: int, b: int, c: int) -> None:
    """O motor SymPy precisa gerar 4 alternativas distintas com esses coeficientes."""
    try:
        gerada = gerar_para_habilidade(habilidade_id, {"a": a, "b": b, "c": c})
    except KeyError as e:
        raise HTTPException(422, f"A habilidade '{habilidade_id}' não aceita modelo com a, b e c.") from e
    except (ModeloInvalido, ZeroDivisionError, ValueError) as e:
        raise HTTPException(422, "Com esses coeficientes o modelo não gera uma questão válida (ex.: Δ precisa ser > 0).") from e
    textos = {alt.texto for alt in gerada.alternativas}
    if len(gerada.alternativas) != N_ALTERNATIVAS or len(textos) != N_ALTERNATIVAS:
        raise HTTPException(422, f"O modelo precisa gerar {N_ALTERNATIVAS} alternativas distintas.")


@router.post("/modelos", response_model=Modelo)
def criar_modelo(dados: ModeloIn, repo: Repo = Depends(get_repo)):
    """Professora anexa um modelo de questão. Só salva se o SymPy gerar 4 alternativas distintas."""
    validar_coeficientes(dados.habilidade_id, dados.a, dados.b, dados.c)
    modelo_id = repo.criar_modelo(dados.model_dump())
    return Modelo(id=modelo_id, **dados.model_dump())
