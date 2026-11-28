import re

from fastapi import APIRouter, Depends, HTTPException

from app.db import Repo, get_repo
from app.schemas import AlunoDetalhe, EntrarIn, EntrarOut
from app.services.memoria import MemoriaAluno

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


@router.get("/aluno/{aluno_id}", response_model=AlunoDetalhe)
def detalhe(aluno_id: str, repo: Repo = Depends(get_repo)):
    """Detalhe do aluno no painel: status por habilidade (memória) e números das respostas."""
    aluno = repo.detalhe_aluno(aluno_id)
    if aluno is None:
        raise HTTPException(404, f"Aluno '{aluno_id}' não encontrado")
    historico = MemoriaAluno.model_validate(aluno["memoria"]) if aluno["memoria"] else None
    habilidades = historico.habilidades if historico else {}
    lacunas = historico.lacunas if historico else {}

    def com_status(status: str) -> list[str]:
        return sorted(h for h, estado in habilidades.items() if estado.status == status)

    feitas = aluno["questoes_feitas"]
    return AlunoDetalhe(
        id=aluno["id"],
        apelido=aluno["apelido"],
        turma_id=aluno["turma_id"],
        dominados=com_status("domina"),
        com_dificuldade=com_status("travado"),
        aprendendo=com_status("aprendendo"),
        lacunas_abertas=sorted(l for l, estado in lacunas.items() if not estado.resolvida),
        questoes_feitas=feitas,
        taxa_acerto=round(aluno["acertos"] / feitas, 2) if feitas else 0.0,
    )
