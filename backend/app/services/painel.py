"""Contagens do painel a partir da memória de cada aluno (alunos.memoria).

Tudo é calculado pelo código; a IA só escreve o texto do alerta (ver textos_alerta).
Aluno sem registro numa habilidade conta como "aprendendo" (ainda não diagnosticado)."""

import asyncio
import logging

from app import config
from app.schemas import Alerta, AlunoResumo, HabilidadeStatus, StatusAluno
from app.services import ia
from app.services.memoria import BASES, MemoriaAluno
from app.services.questoes import CONTEUDOS

MAX_AJUDANTES = 5

# Conteúdo do alerta por lacuna (revisado pelo time de conteúdo; sem números).
CONTEUDO_ALERTA = {
    "sinal_menos_b": {
        "evidencia": "Com b = −5, calculam −b = −5 em vez de +5.",
        "raciocinio": "x = (−5 ± 1) / 2",
        "acao": "Revise isso antes de continuar em funções: 10 minutos de revisão.",
        "passos": [
            "Retomar o oposto de um número negativo na reta numérica.",
            "Usar o saldo de gols: anular gols contra soma pontos.",
            "Formar duplas com quem já domina a base.",
        ],
    },
    "delta_sinal": {
        "evidencia": "No Δ, somam 4ac em vez de subtrair: Δ = 25 + 24.",
        "raciocinio": "Δ = 25 + 24 = 49",
        "acao": "Revise o cálculo do discriminante com parênteses.",
        "passos": [
            "Escrever b² com parênteses antes de elevar ao quadrado.",
            "Manter o sinal de menos de −4ac.",
            "Formar duplas com quem já domina a base.",
        ],
    },
    "divide_so_raiz": {
        "evidencia": "Dividem só a raiz por 2a: x = 5 ± 1/2.",
        "raciocinio": "x = 5 ± 1/2",
        "acao": "Revise frações: a barra divide o numerador inteiro.",
        "passos": [
            "Calcular o numerador inteiro antes de dividir.",
            "Usar a média de gols de dois jogos como exemplo.",
            "Formar duplas com quem já domina a base.",
        ],
    },
}


def prerequisitos_do_assunto(assunto: str) -> list[str]:
    conteudo = CONTEUDOS.get(assunto)
    return list(conteudo.prerequisitos) if conteudo else []


def memoria_de(aluno: dict) -> MemoriaAluno | None:
    return MemoriaAluno.model_validate(aluno["memoria"]) if aluno.get("memoria") else None


def status_em(m: MemoriaAluno | None, habilidade: str) -> StatusAluno:
    estado = m.habilidades.get(habilidade) if m else None
    return estado.status if estado else "aprendendo"


def resumo_do_aluno(m: MemoriaAluno | None, habilidades: list[str]) -> dict:
    """Questões feitas, acertos, taxa e situação geral (pior status entre as habilidades)."""
    tentativas = sum(e.tentativas for e in m.habilidades.values()) if m else 0
    acertos = sum(e.acertos for e in m.habilidades.values()) if m else 0
    status = [status_em(m, h) for h in habilidades]
    geral: StatusAluno = "travado" if "travado" in status else "aprendendo" if "aprendendo" in status else "domina"
    return {
        "questoes_feitas": m.n_eventos if m else 0,
        "acertos": acertos,
        "taxa_acerto": round(acertos / tentativas, 2) if tentativas else 0.0,
        "status": geral,
        "habilidades": {h: s for h, s in zip(habilidades, status)},
        "lacunas_abertas": sorted(k for k, v in m.lacunas.items() if not v.resolvida) if m else [],
    }


# Texto do alerta escrito pela IA, gerado fora da requisição (o Devin leva minutos).
_textos_ia: dict[str, str | None] = {}
logger = logging.getLogger(__name__)


def _texto_alerta(lacuna: str, afetados: int, total: int, ajudantes: list[str]) -> str:
    if config.DEVIN_API_KEY and config.DEVIN_ORG_ID and lacuna not in _textos_ia:
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        if loop:
            _textos_ia[lacuna] = None  # Reserva a única tentativa, inclusive em caso de falha.

            async def gerar():
                try:
                    _textos_ia[lacuna] = await ia.escrever_acao_alerta(lacuna)
                except Exception:
                    logger.warning("Texto do alerta indisponível; usando fallback")

            loop.create_task(gerar())

    base = ia.escrever_alerta_fallback(lacuna, afetados, total, ajudantes)
    acao = _textos_ia.get(lacuna)
    return f"{base} {acao}" if acao else base


def montar_painel(turma: dict, alunos: list[dict], titulos: dict[str, str]) -> dict:
    """turma: {id, nome, codigo, assunto}; alunos na ordem de entrada: {id, apelido, gostos, memoria}."""
    habilidades = prerequisitos_do_assunto(turma["assunto"])
    memorias = [memoria_de(a) for a in alunos]
    total = len(alunos)

    status_hab = []
    for h in habilidades:
        cont = {"domina": 0, "aprendendo": 0, "travado": 0}
        for m in memorias:
            cont[status_em(m, h)] += 1
        status_hab.append(HabilidadeStatus(
            id=h, titulo=titulos.get(h, h), dominam=cont["domina"], aprendendo=cont["aprendendo"], travados=cont["travado"],
        ))

    alertas = []
    for lacuna, base in BASES.items():
        afetados = sum(1 for m in memorias if m and lacuna in m.lacunas and not m.lacunas[lacuna].resolvida)
        if not total or afetados / total < config.ALERTA_LIMIAR:
            continue
        ajudantes = [
            a["apelido"] for a, m in zip(alunos, memorias) if status_em(m, base) == "domina"
        ][:MAX_AJUDANTES]
        alertas.append(Alerta(
            lacuna=lacuna, afetados=afetados, texto=_texto_alerta(lacuna, afetados, total, ajudantes),
            ajudantes=ajudantes, habilidade_base=base, total=total, **CONTEUDO_ALERTA[lacuna],
        ))
    alertas.sort(key=lambda al: -al.afetados)

    resumo = []
    for a, m in zip(alunos, memorias):
        r = resumo_do_aluno(m, habilidades)
        resumo.append(AlunoResumo(
            id=a["id"], apelido=a["apelido"], taxa_acerto=r["taxa_acerto"], status=r["status"],
            questoes_feitas=r["questoes_feitas"], habilidades=r["habilidades"],
        ))

    return {
        "turma": {
            "id": turma["id"], "nome": turma["nome"], "total_alunos": total,
            "codigo": turma.get("codigo"), "assunto": turma["assunto"],
            "assunto_titulo": titulos.get(turma["assunto"], turma["assunto"]),
        },
        "habilidades": status_hab,
        "alertas": alertas,
        "alunos": resumo,
    }
