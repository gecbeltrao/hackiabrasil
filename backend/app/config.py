"""Configuração lida do backend/.env."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Postgres do docker-compose.yml na raiz do repo.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://hackia:hackia@localhost:5432/hackiabrasil")

DEVIN_API_KEY =os.getenv("DEVIN_API_KEY", "")
DEVIN_ORG_ID = os.getenv("DEVIN_ORG_ID", "")
DEVIN_API_BASE = os.getenv("DEVIN_API_BASE", "https://api.devin.ai")

# Fração da turma com a mesma lacuna que dispara alerta (escopo sugere 30%).
ALERTA_LIMIAR = float(os.getenv("ALERTA_LIMIAR", "0.3"))
