"""OCR da resolução no caderno + onde o aluno errou, via Devin.

Regra do CONTRATO: o gabarito sai do SymPy (matematica.py); o Devin só LÊ a foto,
confere cada passo e classifica o primeiro erro numa das lacunas conhecidas.
Sem DEVIN_API_KEY/DEVIN_ORG_ID devolve um resultado falso (modo mock).

A chamada ao Devin fica aqui (e não em devin.py) porque precisa de ANEXO
(POST /attachments + attachment_urls), que o cliente do #25 ainda não tem.
TODO: depois do #25 na main, mover `_devin_com_foto` para o DevinClient.
Docs: https://docs.devin.ai/api-reference/v3/overview
"""

import asyncio
import logging
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import httpx

from app import config
from app.services import matematica

log = logging.getLogger(__name__)

# Ajustes do OCR. Lidos daqui (e não de config.py) para não conflitar com o #25/#37.
DEVIN_MODE = os.getenv("DEVIN_MODE", "fast")  # fast = 2,5x mais rápido, 2x mais caro
DEVIN_MAX_ACU = int(os.getenv("DEVIN_MAX_ACU", "2"))
OCR_TIMEOUT = int(os.getenv("OCR_TIMEOUT", "300"))  # segundos esperando o Devin
OCR_INTERVALO = int(os.getenv("OCR_INTERVALO", "5"))  # segundos entre consultas


def devin_configurado() -> bool:
    return bool(config.DEVIN_API_KEY and config.DEVIN_ORG_ID)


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


class DevinErro(RuntimeError):
    pass


async def _devin_com_foto(foto: bytes, nome: str, tipo: str, prompt: str) -> tuple[dict[str, Any], str | None]:
    """Sobe a foto, cria a sessão com o anexo e o schema, espera a saída e encerra."""
    base = f"{config.DEVIN_API_BASE}/v3/organizations/{quote(config.DEVIN_ORG_ID, safe='')}"
    async with httpx.AsyncClient(base_url=base, headers={"Authorization": f"Bearer {config.DEVIN_API_KEY}"}, timeout=60) as http:

        async def req(metodo: str, caminho: str, **kw: Any) -> dict[str, Any]:
            for tentativa in range(3):
                r = await http.request(metodo, caminho, **kw)
                if r.status_code == 429:  # rate limit: espera e tenta de novo
                    await asyncio.sleep(2 * (tentativa + 1))
                    continue
                if r.status_code >= 400:
                    # sem logar a resposta inteira: pode ter dados da sessão
                    raise DevinErro(f"{metodo} {caminho.split('?')[0]} -> HTTP {r.status_code}")
                return r.json() if r.content else {}
            raise DevinErro("rate limit do Devin")

        anexo = await req("POST", "/attachments", files={"file": (nome, foto, tipo)})
        sessao = await req(
            "POST",
            "/sessions",
            json={
                "prompt": prompt,
                "attachment_urls": [anexo["url"]],
                "structured_output_schema": SCHEMA,
                "structured_output_required": True,
                "devin_mode": DEVIN_MODE,
                "max_acu_limit": DEVIN_MAX_ACU,
                "title": "lacuna.AI · OCR da resolução",
                "tags": ["adaptia", "ocr"],
                "memory_enabled": False,
                "repos": [],
            },
        )
        sid, url = sessao["session_id"], sessao.get("url")
        if not sid.startswith("devin-"):  # o GET/DELETE usam o id com prefixo (docs v3)
            sid = "devin-" + sid
        log.info("sessão Devin do OCR: %s", url)
        try:
            limite = time.monotonic() + OCR_TIMEOUT
            while time.monotonic() < limite:
                s = await req("GET", f"/sessions/{quote(sid, safe='')}")
                saida = s.get("structured_output")
                # Só aceita a saída quando o turno acabou: durante "working" ela pode ser rascunho.
                turno_encerrado = s.get("status") == "exit" or s.get("status_detail") in ("finished", "waiting_for_user")
                if turno_encerrado and isinstance(saida, dict) and saida:
                    return saida, url
                if s.get("status") in ("exit", "error", "suspended"):
                    raise DevinErro(f"sessão terminou sem resposta ({s.get('status')}/{s.get('status_detail')})")
                await asyncio.sleep(OCR_INTERVALO)
            raise DevinErro(f"passou de {OCR_TIMEOUT}s")
        finally:
            try:  # encerra para parar de gastar ACU (continua visível no app do Devin)
                await req("DELETE", f"/sessions/{quote(sid, safe='')}?archive=true")
            except Exception:
                log.warning("não consegui encerrar a sessão do OCR %s", sid)


async def analisar_foto(
    foto: bytes, q: QuestaoOCR, nome: str = "resolucao.jpg", tipo: str = "image/jpeg"
) -> tuple[dict[str, Any], str | None]:
    """Devolve (resultado no formato do SCHEMA, url da sessão do Devin ou None no mock)."""
    if not devin_configurado():
        await asyncio.sleep(3)  # finge o tempo do Devin
        return _mock(), None
    return await _devin_com_foto(foto, nome, tipo, montar_prompt(q))
