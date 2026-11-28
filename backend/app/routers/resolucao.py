"""Foto da resolução (botão de câmera abaixo das alternativas no app).

POST /resolucao/foto  -> grava a foto, devolve { analise_id, status: "processando" } na hora
                         e manda a foto para o Devin em segundo plano.
GET  /resolucao/{id}  -> o app consulta a cada 3 s até status "pronta" ou "erro".
"""

import logging
import uuid

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile

from app import config
from app.db import banco_configurado, conexao
from app.repo_resolucoes import repo
from app.schemas import AnaliseOut
from app.services import ocr

log = logging.getLogger(__name__)
router = APIRouter(tags=["resolucao"])

TIPOS_ACEITOS = {"image/jpeg", "image/png", "image/webp", "image/heic"}
_BLOCO = 64 * 1024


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
        if total > config.FOTO_MAX_BYTES:
            raise HTTPException(413, "Foto grande demais. O app já reduz para 1280 px; confira o envio.")
        partes.append(bloco)
    return b"".join(partes)


def _questao_para_ocr(questao_id: str) -> ocr.QuestaoOCR:
    """Busca expressão e coeficientes da questão no banco; sem banco/sem achar, usa a da demo.
    TODO(#12): quando /questao gravar as questões, isto passa a achar sempre."""
    if banco_configurado():
        try:
            uuid.UUID(questao_id)
            with conexao() as db:
                q = db.execute(
                    """select q.expressao, m.a, m.b, m.c
                       from questoes q join modelos m on m.id = q.modelo_id
                       where q.id = %s""",
                    (questao_id,),
                ).fetchone()
            if q:
                return ocr.QuestaoOCR(expressao=q["expressao"], a=q["a"], b=q["b"], c=q["c"])
        except (ValueError, HTTPException):
            pass  # id fora do formato ou banco fora do ar: segue com a questão da demo
        except Exception:
            log.exception("não consegui buscar a questão %s; usando a da demo", questao_id)
    return ocr.QUESTAO_DEMO


async def _processar(analise_id: str, foto: bytes, questao: ocr.QuestaoOCR) -> None:
    try:
        resultado, url = await ocr.analisar_foto(foto, questao)
        if not resultado.get("legivel", True):
            repo().falhar(analise_id, "Não consegui ler a foto. Tente com mais luz e o caderno reto.")
            return
        repo().concluir(analise_id, resultado, url)
    except Exception as e:  # o app precisa saber que falhou, não ficar esperando
        log.exception("análise %s falhou", analise_id)
        repo().falhar(analise_id, f"A IA não conseguiu analisar a foto agora ({type(e).__name__}).")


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

    questao = _questao_para_ocr(questao_id)
    config.FOTOS_DIR.mkdir(parents=True, exist_ok=True)
    caminho = config.FOTOS_DIR / f"{uuid.uuid4()}.{extensao}"
    caminho.write_bytes(conteudo)
    try:
        analise_id = repo().criar(aluno_id, questao_id, str(caminho))
    except BaseException:
        caminho.unlink(missing_ok=True)  # sem registro no banco a foto ficaria órfã
        raise
    tarefas.add_task(_processar, analise_id, conteudo, questao)
    return AnaliseOut(analise_id=analise_id, status="processando", fonte="devin" if config.USAR_DEVIN else "mock")


@router.get("/resolucao/{analise_id}", response_model=AnaliseOut, response_model_exclude_none=True)
async def consultar(analise_id: str):
    a = repo().obter(analise_id)
    if a is None:
        raise HTTPException(404, "Análise não encontrada.")
    r = a.get("resultado") or {}
    return AnaliseOut(
        analise_id=str(a["id"]),
        status=a["status"],
        passos=r.get("passos"),
        erro=r.get("erro"),
        mensagem=a.get("mensagem"),
        fonte="devin" if a.get("devin_url") else ("mock" if a["status"] == "pronta" else None),
        devin_url=a.get("devin_url"),
    )
