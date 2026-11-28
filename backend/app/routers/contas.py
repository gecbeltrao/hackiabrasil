from fastapi import APIRouter, Depends, HTTPException
from starlette.concurrency import run_in_threadpool

from app.db import Repo, get_repo
from app.schemas import LoginIn, LoginOut

router = APIRouter(tags=["contas"])


def _login(repo: Repo, login: str) -> LoginOut:
    conta = repo.conta_por_login(login)
    if conta is None:
        raise HTTPException(404, "Conta não encontrada. Confira o e-mail.")
    return LoginOut(**{k: v for k, v in conta.items() if v is not None})


@router.post("/login", response_model=LoginOut)
async def login(dados: LoginIn, repo: Repo = Depends(get_repo, scope="function")):
    """Entra numa conta da demo pelo e-mail, SEM senha: o hackathon não tem autenticação.
    Contas do seed: mariana@adaptia.demo (professora) e ana@adaptia.demo (aluna)."""
    return await run_in_threadpool(_login, repo, dados.login)
