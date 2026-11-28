import asyncio
import logging
from contextlib import asynccontextmanager, closing, suppress

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from starlette.concurrency import run_in_threadpool

from app import config
from app.db import Repo, get_db
from app.services import preparo
from app.services.questoes import gerar_para_habilidade
from app.routers import alunos, contas, habilidades, questoes, resolucao, turmas

logger = logging.getLogger(__name__)


def _dados_preparo_demo():
    with closing(get_db()) as conexoes:
        repo = Repo(next(conexoes))
        conta = repo.conta_por_login("ana@adaptia.demo")
        if not conta or conta["perfil"] != "aluno":
            return None
        aluno = repo.aluno(conta["id"])
        if not aluno:
            return None
        modelo = repo.modelo_da_habilidade("funcao_2grau", aluno["turma_id"])
    valores = {coef: modelo[coef] for coef in ("a", "b", "c")} if modelo else None
    gerada = gerar_para_habilidade("funcao_2grau", valores)
    contexto, expressao = questoes.contexto_da_questao(gerada, modelo)
    return aluno, contexto, expressao


async def _aquecer_demo():
    try:
        dados = await run_in_threadpool(_dados_preparo_demo)
        if dados:
            aluno, contexto, expressao = dados
            historico = questoes._memoria(aluno)
            preparo.agendar_preparo(
                aluno["id"], questoes._gostos(historico), "funcao_2grau",
                contexto_base=contexto, expressao=expressao, memoria=historico,
            )
    except Exception:
        logger.warning("Pré-aquecimento da demo indisponível; a API segue com fallback")


@asynccontextmanager
async def lifespan(app):
    tarefa = asyncio.create_task(_aquecer_demo()) if config.DEVIN_API_KEY and config.DEVIN_ORG_ID else None
    try:
        yield
    finally:
        if tarefa:
            tarefa.cancel()
            with suppress(asyncio.CancelledError):
                await tarefa


app = FastAPI(title="hackiabrasil", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

for r in (contas.router, alunos.router, questoes.router, turmas.router, habilidades.router, resolucao.router):
    app.include_router(r)


@app.get("/")
def root():
    return {"app": "AdaptIA API", "health": "/health", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
