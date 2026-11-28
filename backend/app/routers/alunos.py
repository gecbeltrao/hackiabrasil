import re

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from starlette.concurrency import run_in_threadpool

from app.db import Repo, get_repo
from app.routers import questoes as rotas_questoes
from app.schemas import AlunoDetalhe, AtividadeDoAluno, EntrarIn, EntrarOut, HabilidadeDoAluno, TurmaDoAluno
from app.services.painel import memoria_de, prerequisitos_do_assunto, resumo_do_aluno
from app.services.questoes import CONTEUDOS

ASSUNTO_PADRAO = "funcao_2grau"  # modo livre sem assunto escolhido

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
def entrar(dados: EntrarIn, tarefas: BackgroundTasks, repo: Repo = Depends(get_repo)):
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

    if dados.login and repo.login_em_uso(dados.login):
        raise HTTPException(409, "Esse e-mail já tem conta. Use Entrar.")
    aluno_id = repo.criar_aluno(dados.apelido, list(dados.gostos), turma["id"] if turma else None, dados.login)
    if turma:  # assunto conhecido: o Devin já começa a escrever a 1ª questão
        tarefas.add_task(rotas_questoes.pre_aquecer, aluno_id, turma["assunto"])
    return EntrarOut(
        aluno_id=aluno_id,
        turma_id=turma["id"] if turma else None,
        assunto=turma["assunto"] if turma else None,
    )


def _detalhe(repo: Repo, aluno_id: str) -> AlunoDetalhe:
    aluno = repo.aluno(aluno_id)
    if aluno is None:
        raise HTTPException(404, f"Aluno '{aluno_id}' não encontrado")
    banco = repo.habilidades()
    nomes = {**{c.id: c.titulo for c in CONTEUDOS.values()}, **{h: r["titulo"] for h, r in banco.items()}}
    turma = repo.turma(aluno["turma_id"]) if aluno["turma_id"] else None
    assunto = turma["assunto"] if turma else ASSUNTO_PADRAO
    habilidades = prerequisitos_do_assunto(assunto)
    m = memoria_de(aluno)
    r = resumo_do_aluno(m, habilidades)
    return AlunoDetalhe(
        id=aluno["id"], apelido=aluno["apelido"], gostos=aluno["gostos"],
        turma=TurmaDoAluno(**turma, assunto_titulo=nomes.get(turma["assunto"], turma["assunto"])) if turma else None,
        assunto=assunto, assunto_titulo=nomes.get(assunto, assunto),
        questoes_feitas=r["questoes_feitas"], acertos=r["acertos"], taxa_acerto=r["taxa_acerto"], status=r["status"],
        habilidades=[
            HabilidadeDoAluno(
                id=h, titulo=nomes.get(h, h), descricao=(banco.get(h) or {}).get("descricao"), status=r["habilidades"][h],
            )
            for h in habilidades
        ],
        lacunas_abertas=r["lacunas_abertas"],
        atividades=[
            AtividadeDoAluno(id=mo["id"], habilidade_id=mo["habilidade_id"],
                             titulo=mo["contexto_base"] or nomes.get(mo["habilidade_id"], mo["habilidade_id"]))
            for mo in (repo.modelos_da_turma(turma["id"]) if turma else [])
        ],
    )


@router.get("/aluno/{aluno_id}", response_model=AlunoDetalhe)
async def detalhe(aluno_id: str, repo: Repo = Depends(get_repo, scope="function")):
    """Detalhe do aluno: no painel da professora e nas telas do próprio aluno (início, trilha, progresso)."""
    return await run_in_threadpool(_detalhe, repo, aluno_id)
