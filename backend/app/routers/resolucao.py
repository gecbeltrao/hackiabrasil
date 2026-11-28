"""Foto da resolução (botão de câmera abaixo das alternativas no app).

POST /resolucao/foto  -> grava a foto, devolve { analise_id, status: "processando" } na hora
                         e manda a foto para o Devin em segundo plano (BackgroundTasks).
GET  /resolucao/{id}  -> o app consulta a cada 3 s até status "pronta" ou "erro".

O Devin trabalha em sessões assíncronas (pode levar minutos), por isso envio + consulta.
"""

import logging
import os
import uuid
from pathlib import Path
from typing import Any

import psycopg
from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app import config
from app.db import BANCO_INDISPONIVEL
from app.schemas_resolucao import AnaliseOut
from app.services import ocr

log = logging.getLogger(__name__)
router = APIRouter(tags=["resolucao"])

FOTOS_DIR = Path(os.getenv("FOTOS_DIR", str(Path(__file__).resolve().parents[2] / "fotos")))
FOTO_MAX_BYTES = int(os.getenv("FOTO_MAX_BYTES", str(8 * 1024 * 1024)))
TIPOS_ACEITOS = {"image/jpeg", "image/png", "image/webp", "image/heic"}
_BLOCO = 64 * 1024
_MIME = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp", "heic": "image/heic"}


# ---------- Banco: tabela resolucoes (db/init/04_resolucoes.sql) ----------
# Conexão própria por operação: a análise termina depois que a requisição acabou.

class RepoResolucoes:
    def _sql(self, sql: str, params: tuple) -> dict[str, Any] | None:
        try:
            with psycopg.connect(config.DATABASE_URL, row_factory=dict_row, connect_timeout=3) as conn:
                return conn.execute(sql, params).fetchone()
        except psycopg.Error as e:
            raise HTTPException(503, BANCO_INDISPONIVEL) from e

    def criar(self, aluno_id: str, questao_id: str, foto_path: str) -> str:
        linha = self._sql(
            "insert into resolucoes (aluno_id, questao_id, foto_path) values (%s, %s, %s) returning id::text as id",
            (aluno_id, questao_id, foto_path),
        )
        return linha["id"]

    def concluir(self, analise_id: str, resultado: dict[str, Any], devin_url: str | None) -> None:
        self._sql(
            "update resolucoes set status = 'pronta', resultado = %s, devin_url = %s, atualizada_em = now()"
            " where id = %s returning id",
            (Jsonb(resultado), devin_url, analise_id),
        )

    def falhar(self, analise_id: str, mensagem: str) -> None:
        self._sql(
            "update resolucoes set status = 'erro', mensagem = %s, atualizada_em = now() where id = %s returning id",
            (mensagem, analise_id),
        )

    def obter(self, analise_id: str) -> dict[str, Any] | None:
        try:
            uuid.UUID(analise_id)
        except ValueError:
            return None
        return self._sql(
            "select id::text as id, status, resultado, mensagem, devin_url from resolucoes where id = %s",
            (analise_id,),
        )


_repo = RepoResolucoes()


def repo() -> RepoResolucoes:
    """Nos testes, trocado por um repositório em memória (tests/test_resolucao.py)."""
    return _repo


# ---------- Foto ----------

def _extensao_pela_assinatura(dados: bytes) -> str | None:
    """Confere os bytes iniciais: o content_type vem do cliente e pode mentir."""
    if dados.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if dados.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
        return "webp"
    if dados[4:8] == b"ftyp" and dados[8:12] in (b"heic", b"heix", b"mif1", b"msf1", b"heif"):
        return "heic"
    return None


async def _ler_com_limite(foto: UploadFile) -> bytes:
    partes, total = [], 0
    while bloco := await foto.read(_BLOCO):
        total += len(bloco)
        if total > FOTO_MAX_BYTES:
            raise HTTPException(413, "Foto grande demais. O app já reduz para 1280 px; confira o envio.")
        partes.append(bloco)
    return b"".join(partes)


def _questao_para_ocr(questao_id: str) -> ocr.QuestaoOCR:
    """TODO(#37): quando /questao gravar as questões com o modelo (a, b, c), buscar aqui
    pelo questao_id. Até lá, todas as fotos são conferidas contra a questão da demo."""
    return ocr.QUESTAO_DEMO


async def _processar(analise_id: str, foto: bytes, extensao: str, questao: ocr.QuestaoOCR) -> None:
    try:
        resultado, url = await ocr.analisar_foto(foto, questao, f"resolucao.{extensao}", _MIME[extensao])
        if not resultado.get("legivel", True):
            repo().falhar(analise_id, "Não consegui ler a foto. Tente com mais luz e o caderno reto.")
            return
        repo().concluir(analise_id, resultado, url)
    except Exception as e:  # o app precisa saber que falhou, não ficar esperando
        log.exception("análise %s falhou", analise_id)
        try:
            repo().falhar(analise_id, f"A IA não conseguiu analisar a foto agora ({type(e).__name__}).")
        except Exception:
            log.exception("nem consegui marcar a análise %s como erro", analise_id)


@router.post("/resolucao/foto", response_model=AnaliseOut, response_model_exclude_none=True)
async def enviar_foto(
    tarefas: BackgroundTasks,
    foto: UploadFile = File(...),
    aluno_id: str = Form(...),
    questao_id: str = Form(...),
):
    if foto.content_type and foto.content_type not in TIPOS_ACEITOS:
        raise HTTPException(415, f"Envie uma foto (jpeg/png). Recebi {foto.content_type}.")
    conteudo = await _ler_com_limite(foto)
    if not conteudo:
        raise HTTPException(422, "Foto vazia.")
    extensao = _extensao_pela_assinatura(conteudo)
    if extensao is None:
        raise HTTPException(415, "O arquivo não parece uma foto (jpeg/png/webp/heic).")

    FOTOS_DIR.mkdir(parents=True, exist_ok=True)
    caminho = FOTOS_DIR / f"{uuid.uuid4()}.{extensao}"
    caminho.write_bytes(conteudo)
    try:
        analise_id = repo().criar(aluno_id, questao_id, str(caminho))
    except BaseException:
        caminho.unlink(missing_ok=True)  # sem registro no banco a foto ficaria órfã
        raise
    tarefas.add_task(_processar, analise_id, conteudo, extensao, _questao_para_ocr(questao_id))
    return AnaliseOut(analise_id=analise_id, status="processando", fonte="devin" if ocr.devin_configurado() else "mock")


@router.get("/resolucao/{analise_id}", response_model=AnaliseOut, response_model_exclude_none=True)
async def consultar(analise_id: str):
    a = repo().obter(analise_id)
    if a is None:
        raise HTTPException(404, "Análise não encontrada.")
    r = a.get("resultado") or {}
    return AnaliseOut(
        analise_id=a["id"],
        status=a["status"],
        passos=r.get("passos"),
        erro=r.get("erro"),
        mensagem=a.get("mensagem"),
        fonte="devin" if a.get("devin_url") else ("mock" if a["status"] == "pronta" else None),
        devin_url=a.get("devin_url"),
    )
