"""Configuração lida do backend/.env (ou das variáveis do docker-compose)."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# --- Devin (OCR da foto, diagnóstico, textos) ---
DEVIN_API_KEY = os.getenv("DEVIN_API_KEY", "")  # cog_... (service user). Vazio = modo mock.
DEVIN_ORG_ID = os.getenv("DEVIN_ORG_ID", "")
DEVIN_API_BASE = os.getenv("DEVIN_API_BASE", "https://api.devin.ai")
# "fast" = 2,5x mais rápido e 2x mais caro (docs). Para OCR, velocidade importa.
DEVIN_MODE = os.getenv("DEVIN_MODE", "fast")
DEVIN_MAX_ACU = int(os.getenv("DEVIN_MAX_ACU", "2"))  # teto de gasto por sessão
DEVIN_TIMEOUT = int(os.getenv("DEVIN_TIMEOUT", "300"))  # segundos esperando a sessão
DEVIN_INTERVALO = int(os.getenv("DEVIN_INTERVALO", "5"))  # segundos entre consultas

# --- Banco (Postgres no Docker). Vazio = guarda em memória (só para teste local). ---
DATABASE_URL = os.getenv("DATABASE_URL", "")

# --- Fotos das resoluções ---
FOTOS_DIR = Path(os.getenv("FOTOS_DIR", str(Path(__file__).resolve().parent.parent / "fotos")))
FOTO_MAX_BYTES = int(os.getenv("FOTO_MAX_BYTES", str(8 * 1024 * 1024)))

# Fração da turma com a mesma lacuna que dispara alerta (escopo sugere 30%).
ALERTA_LIMIAR = float(os.getenv("ALERTA_LIMIAR", "0.3"))

USAR_DEVIN = bool(DEVIN_API_KEY and DEVIN_ORG_ID)
