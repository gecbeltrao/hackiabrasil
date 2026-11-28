from fastapi import APIRouter, Depends, HTTPException, Query
from starlette.concurrency import run_in_threadpool

from app.db import Repo, get_repo
from app.schemas import AlternativaPrevia, Assunto, Habilidade, Modelo, ModeloIn, PreviaModelo
from app.services import ia
from app.services.questoes import CONTEUDOS, ModeloInvalido, gerar_para_habilidade

router = APIRouter(tags=["habilidades"])

# Assuntos que o modo livre oferece (todos têm modelos de questão no catálogo).
ASSUNTOS_LIVRES = ("funcao_2grau", "equacao_1grau", "porcentagem", "proporcionalidade")
N_ALTERNATIVAS = 4


def _habilidade(banco: dict[str, dict], hid: str) -> Habilidade:
    """Mapa (pré-requisitos) do catálogo revisado, o mesmo do painel; título curto do banco."""
    linha = banco.get(hid) or {}
    c = CONTEUDOS.get(hid)
    return Habilidade(
        id=hid, titulo=linha.get("titulo") or c.titulo, descricao=linha.get("descricao"),
        prerequisitos=list(c.prerequisitos) if c else linha.get("prerequisitos", []),
    )


def _conhecido(banco: dict[str, dict], assunto: str) -> bool:
    return assunto in banco or assunto in CONTEUDOS


def _assunto(banco: dict[str, dict], assunto: str) -> Assunto:
    if not _conhecido(banco, assunto):
        raise HTTPException(404, f"Assunto '{assunto}' não está no mapa")
    h = _habilidade(banco, assunto)
    return Assunto(
        id=h.id, titulo=h.titulo, descricao=h.descricao,
        prerequisitos=[_habilidade(banco, p) for p in h.prerequisitos if _conhecido(banco, p)],
    )


@router.get("/prerequisitos", response_model=list[Habilidade])
async def prerequisitos(
    assunto: str = Query(min_length=1, max_length=80),
    repo: Repo = Depends(get_repo, scope="function"),
):
    """Modo livre: pré-requisitos diretos do assunto, do mapa revisado (banco + catálogo BNCC).
    Assunto fora do mapa: a IA gera na hora (sem IA no ar, 503)."""
    assunto = assunto.strip()
    if not assunto:
        raise HTTPException(422, "Informe o assunto.")
    banco = await run_in_threadpool(repo.habilidades)
    if _conhecido(banco, assunto):
        return _assunto(banco, assunto).prerequisitos
    mapa = await ia.gerar_prerequisitos(assunto)
    if not mapa:
        raise HTTPException(503, "Não consegui montar o mapa desse assunto agora. Tente de novo em instantes.")
    return mapa


@router.get("/assuntos", response_model=list[Assunto])
async def assuntos(repo: Repo = Depends(get_repo, scope="function")):
    """Assuntos do estudo livre, cada um com seus pré-requisitos."""
    banco = await run_in_threadpool(repo.habilidades)
    return [_assunto(banco, a) for a in ASSUNTOS_LIVRES]


def _gerar(dados: ModeloIn):
    """O motor SymPy precisa montar 4 alternativas distintas com esses coeficientes."""
    try:
        gerada = gerar_para_habilidade(dados.habilidade_id, {"a": dados.a, "b": dados.b, "c": dados.c})
    except KeyError as e:
        raise HTTPException(422, f"A habilidade '{dados.habilidade_id}' não aceita os coeficientes a, b, c") from e
    except (ModeloInvalido, ZeroDivisionError, ValueError) as e:
        raise HTTPException(422, f"Esses números não geram uma questão válida (ex.: Δ precisa ser > 0): {e}") from e
    if len(gerada.alternativas) != N_ALTERNATIVAS or len({a.texto for a in gerada.alternativas}) != N_ALTERNATIVAS:
        raise HTTPException(422, f"O modelo precisa gerar {N_ALTERNATIVAS} alternativas distintas.")
    return gerada


@router.post("/modelos/previa", response_model=PreviaModelo)
async def previa(dados: ModeloIn):
    """Prévia das alternativas pelo SymPy (o gabarito oficial). Não grava nada."""
    gerada = await run_in_threadpool(_gerar, dados)
    return PreviaModelo(
        expressao=ia.notacao_exibicao(gerada.expressao or ""),
        alternativas=[
            AlternativaPrevia(id=a.id, texto=a.texto, correta=a.lacuna is None, lacuna=a.lacuna)
            for a in gerada.alternativas
        ],
    )


def _criar_modelo(repo: Repo, dados: ModeloIn) -> Modelo:
    _gerar(dados)  # só grava o que o motor consegue montar
    if dados.turma_id and repo.turma(dados.turma_id) is None:
        raise HTTPException(404, f"Turma '{dados.turma_id}' não encontrada")
    modelo_id = repo.criar_modelo(dados.model_dump())
    return Modelo(id=modelo_id, **dados.model_dump())


@router.post("/modelos", response_model=Modelo)
async def criar_modelo(dados: ModeloIn, repo: Repo = Depends(get_repo, scope="function")):
    """A professora publica um modelo de questão para a turma. O /questao dos alunos dela passa a usá-lo."""
    return await run_in_threadpool(_criar_modelo, repo, dados)
