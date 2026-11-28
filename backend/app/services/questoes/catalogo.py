"""Catálogo: junta os conteúdos e modelos de cada matéria e os entrega ao motor.

Cada matéria é um arquivo só de dados (``matematica.py``, ``portugues.py``) com
duas listas: ``CONTEUDOS`` (o mapa da BNCC, com pré-requisitos) e ``MODELOS``
(os modelos de questão). Este arquivo:

1. carrega as duas listas de cada matéria;
2. valida cada modelo com o motor (``modelo_de_dict``);
3. confere a integridade entre elas (ids únicos, ``habilidade_base`` e
   pré-requisitos existentes, sem ciclos, todo conteúdo com pelo menos um
   modelo), falhando já na importação se algo estiver errado;
4. expõe a consulta que o backend usa: gerar questão de uma habilidade e
   listar os pré-requisitos de um conteúdo.

Para incluir uma matéria nova, basta criar o arquivo e somá-lo a ``MATERIAS``.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any, Mapping

from . import matematica, portugues
from .motor import ModeloQuestao, QuestaoGerada, gerar_questao, modelo_de_dict

MATERIAS = (matematica, portugues)


@dataclass(frozen=True)
class Conteudo:
    id: str
    materia: str
    titulo: str
    etapa: str  # "EF" ou "EM"
    anos: tuple[int, ...]
    unidade: str  # unidade temática (matemática) ou eixo (português)
    bncc: tuple[str, ...]  # habilidades da BNCC que o conteúdo cobre
    prerequisitos: tuple[str, ...]


def _carregar() -> tuple[dict[str, Conteudo], dict[str, ModeloQuestao]]:
    conteudos: dict[str, Conteudo] = {}
    modelos: dict[str, ModeloQuestao] = {}
    problemas: list[str] = []
    for materia in MATERIAS:
        for c in materia.CONTEUDOS:
            if c["id"] in conteudos:
                problemas.append(f"conteúdo repetido: {c['id']}")
            conteudos[c["id"]] = Conteudo(
                id=c["id"], materia=c["materia"], titulo=c["titulo"], etapa=c["etapa"],
                anos=tuple(c["anos"]), unidade=c["unidade"], bncc=tuple(c["bncc"]),
                prerequisitos=tuple(c["prerequisitos"]),
            )
        for dados in materia.MODELOS:
            if dados["id"] in modelos:
                problemas.append(f"modelo repetido: {dados['id']}")
            modelos[dados["id"]] = modelo_de_dict(dados)
    problemas += _problemas(conteudos, modelos)
    if problemas:
        raise ValueError("catálogo inconsistente:\n- " + "\n- ".join(problemas))
    return conteudos, modelos


def _problemas(conteudos: Mapping[str, Conteudo], modelos: Mapping[str, ModeloQuestao]) -> list[str]:
    problemas = []
    for c in conteudos.values():
        for pre in c.prerequisitos:
            if pre not in conteudos:
                problemas.append(f"{c.id}: pré-requisito inexistente {pre!r}")
    for m in modelos.values():
        conteudo = conteudos.get(m.habilidade_id)
        if conteudo is None:
            problemas.append(f"{m.id}: habilidade inexistente {m.habilidade_id!r}")
        elif conteudo.materia != m.materia:
            problemas.append(f"{m.id}: matéria {m.materia!r} diferente da do conteúdo ({conteudo.materia!r})")
        for erro in m.erros:
            if erro.habilidade_base is not None and erro.habilidade_base not in conteudos:
                problemas.append(f"{m.id}: habilidade_base inexistente {erro.habilidade_base!r} ({erro.lacuna})")
            if not erro.descricao:
                problemas.append(f"{m.id}: erro {erro.lacuna!r} sem descrição")
    com_modelo = {m.habilidade_id for m in modelos.values()}
    problemas += [f"{c}: conteúdo sem nenhum modelo de questão" for c in conteudos if c not in com_modelo]
    problemas += _ciclos(conteudos)
    return problemas


def _ciclos(conteudos: Mapping[str, Conteudo]) -> list[str]:
    estado: dict[str, int] = {}  # 1 = visitando, 2 = pronto

    def visitar(cid: str, caminho: list[str]) -> str | None:
        if estado.get(cid) == 1:
            return " -> ".join(caminho + [cid])
        if estado.get(cid) == 2 or cid not in conteudos:
            return None
        estado[cid] = 1
        for pre in conteudos[cid].prerequisitos:
            if ciclo := visitar(pre, caminho + [cid]):
                return ciclo
        estado[cid] = 2
        return None

    return [f"ciclo de pré-requisitos: {c}" for cid in conteudos if (c := visitar(cid, []))]


CONTEUDOS, CATALOGO = _carregar()


# --------------------------------------------------------------------------- #
# Consultas
# --------------------------------------------------------------------------- #


def conteudos(materia: str | None = None, ano: int | None = None, etapa: str | None = None) -> list[Conteudo]:
    """Conteúdos filtrados por matéria, ano (1–9 no EF) e/ou etapa ("EF" ou "EM")."""
    return [
        c for c in CONTEUDOS.values()
        if (materia is None or c.materia == materia)
        and (etapa is None or c.etapa == etapa)
        and (ano is None or ano in c.anos)
    ]


def prerequisitos(conteudo_id: str, recursivo: bool = True) -> list[Conteudo]:
    """Pré-requisitos de um conteúdo, do mais básico para o mais avançado.
    Usado pelo /prerequisitos e para montar a trilha de revisão."""
    if conteudo_id not in CONTEUDOS:
        raise KeyError(f"conteúdo desconhecido: {conteudo_id!r}")
    if not recursivo:
        return [CONTEUDOS[p] for p in CONTEUDOS[conteudo_id].prerequisitos]
    ordem: list[str] = []

    def visitar(cid: str) -> None:
        for pre in CONTEUDOS[cid].prerequisitos:
            if pre not in ordem:
                visitar(pre)
                ordem.append(pre)

    visitar(conteudo_id)
    return [CONTEUDOS[c] for c in ordem]


def modelos_da_habilidade(habilidade_id: str) -> list[ModeloQuestao]:
    return [m for m in CATALOGO.values() if m.habilidade_id == habilidade_id]


def gerar_para_habilidade(
    habilidade_id: str,
    valores: Mapping[str, Any] | None = None,
    rng: random.Random | None = None,
) -> QuestaoGerada:
    """Ponto de entrada do /questao: escolhe um modelo da habilidade e gera a questão.
    Com ``valores`` (ex.: os a, b, c da professora), usa só modelos que tenham esses parâmetros."""
    modelos = modelos_da_habilidade(habilidade_id)
    if not modelos:
        raise KeyError(f"nenhum modelo para a habilidade {habilidade_id!r}")
    if valores:
        modelos = [m for m in modelos if set(valores) <= set(m.parametros)]
        if not modelos:
            raise KeyError(f"nenhum modelo de {habilidade_id!r} aceita os parâmetros {sorted(valores)}")
    rng = rng or random.SystemRandom()
    return gerar_questao(rng.choice(modelos), valores, rng)
