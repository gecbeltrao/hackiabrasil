import secrets

from fastapi import APIRouter, Depends, HTTPException
from starlette.concurrency import run_in_threadpool

from app.db import Repo, get_repo
from app.schemas import NovaTurmaIn, Painel, Professor, TurmaCriada, TurmaDaProfessora
from app.services.painel import montar_painel
from app.services.questoes import CONTEUDOS

router = APIRouter(tags=["turmas"])


def titulos(repo: Repo) -> dict[str, str]:
    """Título curto do banco; senão, o do catálogo."""
    banco = {h: linha["titulo"] for h, linha in repo.habilidades().items()}
    return {**{c.id: c.titulo for c in CONTEUDOS.values()}, **banco}


def _painel(repo: Repo, turma_id: str) -> dict:
    turma = repo.turma(turma_id)
    if turma is None:
        raise HTTPException(404, f"Turma '{turma_id}' não encontrada")
    return montar_painel(turma, repo.alunos_da_turma(turma_id), titulos(repo))


@router.get("/turma/{turma_id}/painel", response_model=Painel)
async def painel(turma_id: str, repo: Repo = Depends(get_repo, scope="function")):
    """Painel da professora. Contagens pelo código a partir da memória de cada aluno;
    alerta quando a mesma lacuna atinge >= config.ALERTA_LIMIAR da turma; a IA só escreve o texto."""
    return await run_in_threadpool(_painel, repo, turma_id)


def _professor(repo: Repo, professor_id: str) -> Professor:
    prof = repo.professor(professor_id)
    if prof is None:
        raise HTTPException(404, f"Professora '{professor_id}' não encontrada")
    nomes = titulos(repo)
    turmas = []
    for t in repo.turmas_da_professora(professor_id):
        p = montar_painel(t, repo.alunos_da_turma(t["id"]), nomes)
        turmas.append(TurmaDaProfessora(
            **t, assunto_titulo=nomes.get(t["assunto"], t["assunto"]),
            total_alunos=p["turma"]["total_alunos"], alertas=p["alertas"],
        ))
    return Professor(**prof, turmas=turmas, total_alunos=sum(t.total_alunos for t in turmas))


@router.get("/professor/{professor_id}", response_model=Professor)
async def professor(professor_id: str, repo: Repo = Depends(get_repo, scope="function")):
    """Tela Minhas turmas: as turmas da professora, com total de alunos e alertas."""
    return await run_in_threadpool(_professor, repo, professor_id)


_ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ"


def _criar_turma(repo: Repo, dados: NovaTurmaIn) -> TurmaCriada:
    if repo.professor(dados.professor_id) is None:
        raise HTTPException(404, f"Professora '{dados.professor_id}' não encontrada")
    if dados.assunto not in repo.habilidades():
        raise HTTPException(422, f"Assunto '{dados.assunto}' não existe")
    for _ in range(20):
        codigo = f"MAT{dados.ano}{secrets.choice('0123456789')}{secrets.choice(_ALFABETO)}"
        if not repo.codigo_em_uso(codigo):
            break
    else:
        raise HTTPException(409, "Não consegui gerar um código livre. Tente de novo.")
    turma_id = repo.criar_turma(dados.professor_id, dados.nome, codigo, dados.assunto)
    return TurmaCriada(id=turma_id, nome=dados.nome, codigo=codigo, assunto=dados.assunto)


@router.post("/turmas", response_model=TurmaCriada)
async def criar_turma(dados: NovaTurmaIn, repo: Repo = Depends(get_repo, scope="function")):
    """Tela Criar turma: gera o código que os alunos digitam no /entrar."""
    return await run_in_threadpool(_criar_turma, repo, dados)
