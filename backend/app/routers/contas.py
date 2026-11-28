from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from starlette.concurrency import run_in_threadpool

from app.db import Repo, get_repo
from app.routers import questoes as rotas_questoes
from app.schemas import LoginIn, LoginOut, ProfessoraIn

router = APIRouter(tags=["contas"])


def _login(repo: Repo, login: str) -> LoginOut:
    conta = repo.conta_por_login(login)
    if conta is None:
        raise HTTPException(404, "Conta não encontrada. Confira o e-mail.")
    return LoginOut(**{k: v for k, v in conta.items() if v is not None})


@router.post("/login", response_model=LoginOut)
async def login(dados: LoginIn, tarefas: BackgroundTasks, repo: Repo = Depends(get_repo, scope="function")):
    """Entra numa conta da demo pelo e-mail, SEM senha: o hackathon não tem autenticação.
    Contas do seed: mariana@adaptia.demo (professora) e ana@adaptia.demo (aluna)."""
    conta = await run_in_threadpool(_login, repo, dados.login)
    if conta.perfil == "aluno":  # o Devin já começa a escrever a 1ª questão
        tarefas.add_task(rotas_questoes.pre_aquecer, conta.id, getattr(conta, "assunto", None) or "funcao_2grau")
    return conta


def _criar_professora(repo: Repo, dados: ProfessoraIn) -> LoginOut:
    if repo.login_em_uso(dados.login):
        raise HTTPException(409, "Esse e-mail já tem conta. Use Entrar.")
    professor_id = repo.criar_professor(dados.nome, dados.login, dados.escola)
    return LoginOut(perfil="professor", id=professor_id, nome=dados.nome)


@router.post("/professores", response_model=LoginOut, status_code=201)
async def criar_professora(dados: ProfessoraIn, repo: Repo = Depends(get_repo, scope="function")):
    """Cadastro da professora (sem senha, como o resto da demo). Depois ela entra pelo e-mail."""
    return await run_in_threadpool(_criar_professora, repo, dados)
