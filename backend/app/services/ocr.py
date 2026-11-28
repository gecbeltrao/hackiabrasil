"""OCR da resolução no caderno + onde o aluno errou, via Devin.

Divisão de trabalho (regra do CONTRATO): o gabarito sai do SymPy (matematica.py);
o Devin só LÊ a foto, confere cada passo e classifica o primeiro erro numa das
lacunas conhecidas. Sem DEVIN_API_KEY, devolve um resultado falso (modo mock).
"""

import asyncio
from dataclasses import dataclass
from typing import Any

from app import config
from app.services import matematica
from app.services.devin import DevinClient

LACUNAS = {
    "sinal_menos_b": "usou −b com o sinal trocado (ex.: b = −5 e escreveu −b = −5)",
    "delta_sinal": "errou o sinal dentro do Δ = b² − 4ac (ex.: somou 4ac)",
    "divide_so_raiz": "dividiu só a raiz por 2a, e não o numerador inteiro (−b ± √Δ)",
}

# JSON Schema (Draft 7) que o Devin é obrigado a seguir na resposta.
SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["legivel", "passos", "erro"],
    "properties": {
        "legivel": {"type": "boolean", "description": "false se a foto não dá para ler"},
        "passos": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["n", "texto", "correto"],
                "properties": {
                    "n": {"type": "integer"},
                    "texto": {"type": "string", "description": "a linha como o aluno escreveu"},
                    "correto": {"type": "boolean"},
                },
            },
        },
        "erro": {
            "oneOf": [
                {"type": "null"},
                {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["passo", "descricao", "lacuna"],
                    "properties": {
                        "passo": {"type": "integer"},
                        "descricao": {"type": "string"},
                        "lacuna": {"enum": [*LACUNAS, None]},
                    },
                },
            ]
        },
    },
}


@dataclass
class QuestaoOCR:
    """O que o Devin precisa saber da questão para conferir a resolução."""

    expressao: str
    a: int
    b: int
    c: int


QUESTAO_DEMO = QuestaoOCR(expressao="t² − 5t + 6 = 0", a=1, b=-5, c=6)


def montar_prompt(q: QuestaoOCR) -> str:
    raizes = ", ".join(str(r) for r in matematica.raizes(q.a, q.b, q.c))
    erros = "\n".join(f"- {k}: {v}" for k, v in LACUNAS.items())
    return f"""Tarefa curta de OCR e correção. NÃO abra repositórios, NÃO rode código, NÃO crie PR.

A imagem anexada é a foto do caderno de um aluno do 1º ano do ensino médio resolvendo:
  {q.expressao}   (a = {q.a}, b = {q.b}, c = {q.c})
Gabarito calculado pelo sistema (confie nele): raízes = {raizes}.

1. Transcreva cada linha da resolução, na ordem, exatamente como o aluno escreveu.
2. Marque cada linha como correta ou não (confira a conta da linha).
3. Ache o PRIMEIRO passo errado e classifique em uma lacuna conhecida, ou null se nenhuma servir:
{erros}
4. Em "descricao", fale com o aluno em português, em 1 ou 2 frases curtas, apontando
   o que mudou naquele passo. Não dê a resposta final da questão.
Se a foto estiver ilegível, responda legivel = false e passos = [].

Responda APENAS pela saída estruturada (provide_structured_output), uma única vez."""


def _mock() -> dict[str, Any]:
    return {
        "legivel": True,
        "passos": [
            {"n": 1, "texto": "t² − 5t + 6 = 0", "correto": True},
            {"n": 2, "texto": "a = 1, b = −5, c = 6", "correto": True},
            {"n": 3, "texto": "Δ = 25 − 24 = 1", "correto": True},
            {"n": 4, "texto": "t = (−5 ± 1) / 2", "correto": False},
            {"n": 5, "texto": "t = −2 e t = −3", "correto": False},
        ],
        "erro": {
            "passo": 4,
            "descricao": "Você usou −b = −5. Como b = −5, o oposto é −(−5) = +5.",
            "lacuna": "sinal_menos_b",
        },
    }


async def analisar_foto(foto: bytes, q: QuestaoOCR, nome: str = "resolucao.jpg") -> tuple[dict[str, Any], str | None]:
    """Devolve (resultado no formato do SCHEMA, url da sessão do Devin ou None no mock)."""
    if not config.USAR_DEVIN:
        await asyncio.sleep(3)  # finge o tempo do Devin
        return _mock(), None
    async with DevinClient() as devin:
        url_foto = await devin.anexar(foto, nome)
        saida, sessao = await devin.executar(
            montar_prompt(q), SCHEMA, anexos=[url_foto], titulo="AdaptIA · OCR da resolução", tags=["adaptia", "ocr"]
        )
        return saida, sessao.get("url")
