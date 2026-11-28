import re

from fastapi import APIRouter, Depends, HTTPException

from app.db import Repo, get_repo
from app.schemas import EntrarIn, EntrarOut

router = APIRouter(tags=["alunos"])

# Espaços ASCII + espaço não separável (U+00A0).
_ESPACOS = re.compile(r"[ \t\n\r\f\v ]")
# Mesmo formato do check de turmas.codigo (db/init/01_schema.sql).
_CODIGO_VALIDO = re.compile(r"[A-Z0-9-]+")


def normalizar_codigo(codigo: str) -> str:
    """' mat 10a ' -> 'MAT10A'. Ignora maiúsculas/minúsculas e espaços.
    O banco guarda o código já normalizado."""
    return _ESPACOS.sub("", codigo).upper()


def _nao_encontrada(codigo: str) -> HTTPException:
    return HTTPException(404, f"Turma com código '{codigo}' não encontrada. Confira com a professora.")


@router.post("/entrar", response_model=EntrarOut)
def entrar(dados: EntrarIn, repo: Repo = Depends(get_repo)):
    """Tela Gostos. Código da turma + apelido + gostos; código vazio = modo livre.
    Grava só apelido, gostos e turma (alunos menores de idade)."""
    codigo = normalizar_codigo(dados.codigo_turma)
    turma = None
    if codigo:
        if not _CODIGO_VALIDO.fullmatch(codigo):
            raise _nao_encontrada(codigo)  # nunca existe no banco: nem consulta
        turma = repo.turma_por_codigo(codigo)
        if turma is None:
            raise _nao_encontrada(codigo)

    aluno_id = repo.criar_aluno(dados.apelido, list(dados.gostos), turma["id"] if turma else None)
    return EntrarOut(
        aluno_id=aluno_id,
        turma_id=turma["id"] if turma else None,
        assunto=turma["assunto"] if turma else None,
    )


@router.get("/aluno/{aluno_id}")
async def detalhe(aluno_id: str):
    """Detalhe do aluno no painel (rota menor, #15)."""
    raise HTTPException(501, "TODO(#15)")
