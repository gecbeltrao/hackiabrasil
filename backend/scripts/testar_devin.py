"""Testa o OCR do Devin com uma foto real, fora do app. RODE ISTO PRIMEIRO.

    cd backend
    .venv/bin/python -m scripts.testar_devin caminho/da/foto.jpg

Precisa de DEVIN_API_KEY (cog_...) e DEVIN_ORG_ID no backend/.env. Mostra o link da
sessão (abra para ver o Devin trabalhando), quanto tempo levou e o JSON devolvido.
"""

import asyncio
import json
import sys
import time
from pathlib import Path

from app.routers.resolucao import _MIME, _extensao_pela_assinatura
from app.services import ocr


async def main(caminho: str) -> None:
    if not ocr.devin_configurado():
        sys.exit("Faltam DEVIN_API_KEY e DEVIN_ORG_ID no backend/.env (sem eles o OCR é mock).")
    foto = Path(caminho).read_bytes()
    ext = _extensao_pela_assinatura(foto)
    if ext is None:
        sys.exit("Esse arquivo não parece uma foto (jpeg/png/webp/heic).")
    print(f"Enviando {caminho} ({len(foto) // 1024} KB) para o Devin, modo {ocr.DEVIN_MODE}...")
    inicio = time.monotonic()
    resultado, url = await ocr.analisar_foto(foto, ocr.QUESTAO_DEMO, f"resolucao.{ext}", _MIME[ext])
    print(f"Sessão: {url}")
    print(f"Levou {time.monotonic() - inicio:.0f} s")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    asyncio.run(main(sys.argv[1]))
