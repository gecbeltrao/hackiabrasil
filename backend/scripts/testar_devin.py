"""Testa o OCR do Devin com uma foto real, fora do app. RODE ISTO PRIMEIRO.

    cd backend
    python -m scripts.testar_devin caminho/da/foto.jpg          (fora do Docker)
    docker compose exec api python -m scripts.testar_devin /app/foto.jpg

Precisa de DEVIN_API_KEY e DEVIN_ORG_ID no backend/.env. Mostra o link da sessão
(abra para ver o Devin trabalhando), quanto tempo levou e o JSON devolvido.
"""

import asyncio
import json
import sys
import time

from app import config
from app.services import ocr


async def main(caminho: str) -> None:
    if not config.USAR_DEVIN:
        sys.exit("Faltam DEVIN_API_KEY e DEVIN_ORG_ID no backend/.env (sem eles o OCR é mock).")
    with open(caminho, "rb") as f:
        foto = f.read()
    print(f"Enviando {caminho} ({len(foto) // 1024} KB) para o Devin, modo {config.DEVIN_MODE}...")
    inicio = time.monotonic()
    resultado, url = await ocr.analisar_foto(foto, ocr.QUESTAO_DEMO)
    print(f"Sessão: {url}")
    print(f"Levou {time.monotonic() - inicio:.0f} s")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    asyncio.run(main(sys.argv[1]))
