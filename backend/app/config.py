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

# Geração é feita fora da requisição do aluno (services/preparo.py).
DEVIN_TIMEOUT = float(os.getenv("DEVIN_TIMEOUT", "180"))
DEVIN_HTTP_TIMEOUT = float(os.getenv("DEVIN_HTTP_TIMEOUT", "15"))
DEVIN_POLL_INTERVAL = float(os.getenv("DEVIN_POLL_INTERVAL", "2"))
DEVIN_MAX_ACU = float(os.getenv("DEVIN_MAX_ACU", "1"))
PREPARO_TTL = float(os.getenv("PREPARO_TTL", "3600"))
PREPARO_MAX_ENTRADAS = int(os.getenv("PREPARO_MAX_ENTRADAS", "256"))
PREPARO_CONCORRENCIA = int(os.getenv("PREPARO_CONCORRENCIA", "2"))
# Quanto o /questao espera o Devin escrever o enunciado antes de usar o texto pronto (s).
PREPARO_ESPERA = float(os.getenv("PREPARO_ESPERA", "25"))
