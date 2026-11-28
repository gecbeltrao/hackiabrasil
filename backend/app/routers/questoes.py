from fastapi import APIRouter, Depends, HTTPException
from starlette.concurrency import run_in_threadpool

from app.db import Repo, get_repo
from app.schemas import Alternativa, Explicacao, Proximo, QuestaoIn, QuestaoOut, ResponderIn, ResponderOut
from app.services import ia, memoria, preparo
from app.services.questoes import (
    CATALOGO, CONTEUDOS, ModeloInvalido, QuestaoGerada, gerar_para_habilidade, modelos_da_habilidade,
)

router = APIRouter(tags=["questoes"])

_FORMULAS = {
    "sinal_menos_b": "−b",
    "delta_sinal": "Δ = b² − 4ac",
    "divide_so_raiz": "x = (−b ± √Δ) / (2a)",
}


# Rótulos para as fórmulas simbólicas já definidas no modelo da demo.
_ROTULOS_PASSOS = {"menos_b": "−b", "delta": "Δ", "x1": "x₁", "x2": "x₂"}


def _formatar_passo(nome: str, expressao: str) -> str:
    expressao = expressao.replace("sqrt(delta)", "√Δ").replace("menos_b", "(−b)").replace("delta", "Δ")
    return f"{_ROTULOS_PASSOS[nome]} = {ia.notacao_exibicao(expressao)}"


def _detalhes_do_motor(gerada: QuestaoGerada) -> tuple[list[str] | None, dict[str, str]]:
    if gerada.habilidade_id != "funcao_2grau":
        return None, {}
    modelo = CATALOGO[gerada.modelo_id]
    passos = [_formatar_passo(nome, expr) for nome, expr in modelo.passos.items() if nome in _ROTULOS_PASSOS]
    calculos = {}
    for alternativa in gerada.alternativas:
        erros = [
            erro for erro in modelo.erros
            if (erro.lacuna, erro.habilidade_base) == (alternativa.lacuna, alternativa.habilidade_base)
        ]
        if len(erros) == 1:
            calculos[alternativa.id] = "; ".join(
                _formatar_passo(nome, expr) for nome, expr in erros[0].passos.items() if nome in _ROTULOS_PASSOS
            )
    return passos or None, calculos


def _aluno(repo: Repo, aluno_id: str) -> dict:
    aluno = repo.aluno_para_atualizar(aluno_id)
    if aluno is None:
        raise HTTPException(404, f"Aluno '{aluno_id}' não encontrado")
    return aluno


def _memoria(aluno: dict) -> memoria.MemoriaAluno:
    if aluno["memoria"] is not None:
        return memoria.MemoriaAluno.model_validate(aluno["memoria"])
    return memoria.iniciar_sessao(memoria.new_memory(aluno["apelido"], aluno["gostos"]))


def _gostos(historico: memoria.MemoriaAluno) -> list[str]:
    perfil = memoria.recall(historico)
    if perfil.contexto_preferido in perfil.gostos:
        return [perfil.contexto_preferido, *(g for g in perfil.gostos if g != perfil.contexto_preferido)]
    return perfil.gostos


def contexto_da_questao(gerada: QuestaoGerada, modelo: dict | None) -> tuple[str, str]:
    expressao = gerada.expressao or ""
    contexto = (modelo and modelo["contexto_base"]) or gerada.enunciado
    if gerada.habilidade_id == "funcao_2grau":
        # O contexto da professora ("Altura da bola num chute") ganha sempre a pergunta com a equação.
        pergunta = f"ncontre as raízes de {ia.notacao_exibicao(expressao)} = 0."
        base = ((modelo and modelo["contexto_base"]) or "").strip().rstrip(".:")
        contexto = f"{base}: e{pergunta}" if base else f"E{pergunta}"

    return contexto, expressao


@router.post("/questao", response_model=QuestaoOut, response_model_exclude_none=True)
async def questao(dados: QuestaoIn, repo: Repo = Depends(get_repo, scope="function")):
    """Gera e persiste a questão antes de devolver somente seus campos públicos."""
    habilidade = dados.habilidade_id
    aluno = await run_in_threadpool(_aluno, repo, dados.aluno_id)
    modelo = await run_in_threadpool(repo.modelo_da_habilidade, habilidade, aluno.get("turma_id"))
    valores = {coef: modelo[coef] for coef in ("a", "b", "c")} if modelo else None
    try:
        gerada = await run_in_threadpool(gerar_para_habilidade, habilidade, valores)
    except KeyError as e:
        raise HTTPException(404, f"Sem questão para a habilidade '{habilidade}'") from e
    except ModeloInvalido as e:
        raise HTTPException(422, "O modelo desta habilidade não gerou uma questão válida") from e

    contexto, expressao = contexto_da_questao(gerada, modelo)

    historico = _memoria(aluno)
    gostos = _gostos(historico)
    enunciado = preparo.obter_preparado(
        aluno["id"], habilidade, "enunciado", contexto_base=contexto, expressao=expressao,
    )
    falta_preparo = not isinstance(enunciado, str)
    if falta_preparo:
        enunciado = ia.contextualizar_fallback(contexto, expressao, gostos)

    revisao = await run_in_threadpool(repo.ultima_revisao, aluno["id"])
    if revisao and revisao["habilidade_id"] != habilidade:
        revisao = None

    passos, calculos = _detalhes_do_motor(gerada)
    alternativas = {
        alt.id: {
            "texto": alt.texto, "lacuna": alt.lacuna,
            "habilidade_base": alt.habilidade_base, "descricao": alt.descricao,
            "calculo": calculos.get(alt.id) or None,
        }
        for alt in gerada.alternativas
    }
    questao_id = await run_in_threadpool(repo.criar_questao, aluno["id"], {
        "modelo_id": gerada.modelo_id,
        "habilidade_id": habilidade,
        "enunciado": enunciado,
        "contexto_base": contexto,
        "expressao": expressao,
        "alternativas": alternativas,
        "gabarito": gerada.gabarito,
        "resolucao": passos,
        "origem_id": revisao["origem_id"] if revisao else None,
        "lacuna_revisada": revisao["lacuna_revisada"] if revisao else None,
    })
    if falta_preparo:
        preparo.agendar_preparo(
            aluno["id"], gostos, habilidade, contexto_base=contexto, expressao=expressao, memoria=historico,
        )

    return QuestaoOut(
        questao_id=questao_id, habilidade_id=habilidade, enunciado=enunciado,
        expressao=expressao, titulo=CONTEUDOS[habilidade].titulo,
        alternativas=[Alternativa(id=alt.id, texto=alt.texto) for alt in gerada.alternativas],
    )


def _explicacao(aluno_id: str, salva: dict, alternativa: dict, gostos: list[str]) -> Explicacao:
    lacuna = alternativa["lacuna"]
    dados = preparo.obter_preparado(
        aluno_id, salva["habilidade_id"], lacuna,
        contexto_base=salva["contexto_base"], expressao=salva["expressao"],
    )
    if not isinstance(dados, dict):
        dados = ia.explicar_fallback(lacuna, gostos)
    if lacuna not in ia.LACUNAS and alternativa["descricao"]:
        dados["diagnostico"] = alternativa["descricao"]
    elif lacuna in _FORMULAS and salva["expressao"] != "x**2 - 5*x + 6":
        dados["formula"] = _FORMULAS[lacuna]
    return Explicacao(**dados, calculo=alternativa.get("calculo"))


@router.post("/responder", response_model=ResponderOut, response_model_exclude_none=True)
async def responder(dados: ResponderIn, repo: Repo = Depends(get_repo, scope="function")):
    """Compara com o gabarito salvo e atualiza a memória na transação da resposta."""
    aluno = await run_in_threadpool(_aluno, repo, dados.aluno_id)
    salva = await run_in_threadpool(repo.questao_do_aluno, aluno["id"], dados.questao_id)
    if salva is None:
        raise HTTPException(404, f"Questão '{dados.questao_id}' não encontrada")
    alternativa = salva["alternativas"].get(dados.alternativa_id)
    if alternativa is None:
        raise HTTPException(422, f"Alternativa '{dados.alternativa_id}' inválida para esta questão")

    correta = dados.alternativa_id == salva["gabarito"]
    habilidade = salva["habilidade_id"]
    origem = salva["origem_id"]
    lacuna = alternativa["lacuna"]
    base = alternativa["habilidade_base"]
    historico = _memoria(aluno)
    gostos = _gostos(historico)
    lacuna_memoria = lacuna if lacuna in memoria.BASES else None
    revisada = salva["lacuna_revisada"]
    estado = historico.lacunas.get(revisada)
    if estado is None or estado.habilidade_base != habilidade:
        revisada = None

    if correta:
        proximo = Proximo(tipo="voltar", questao_id=origem) if origem else Proximo(tipo="avancar")
        resultado = ResponderOut(correta=True, proximo=proximo, resolucao=salva["resolucao"])
    else:
        # O app deixa repetir a questão de revisão e voltar para a mesma original.
        proxima_base = habilidade if origem or not base or not modelos_da_habilidade(base) else base
        proximo = Proximo(tipo="questao_base", habilidade_id=proxima_base, voltar_para=origem or dados.questao_id)
        tem_desenho = lacuna in ia.LACUNAS
        resultado = ResponderOut(
            correta=False,
            lacuna=lacuna if tem_desenho or not origem else None,
            habilidade_base=proxima_base,
            explicacao=_explicacao(aluno["id"], salva, alternativa, gostos),
            desenho=lacuna if tem_desenho else None,
            proximo=proximo,
        )

    nova_memoria = memoria.remember(
        historico, dados.questao_id, habilidade, correta,
        lacuna=lacuna_memoria, habilidade_base=base if lacuna_memoria else None,
        contexto=gostos[0] if gostos else None, lacuna_revisada=revisada,
    )
    await run_in_threadpool(
        repo.registrar_resposta, aluno["id"], dados.questao_id,
        {
            "alternativa_id": dados.alternativa_id,
            "correta": correta,
            "lacuna": lacuna,
            "proxima_habilidade": proximo.habilidade_id,
            "resolucao": dados.resolucao,
        },
        nova_memoria.model_dump(mode="json"),
    )
    return resultado
