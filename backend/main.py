import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import alunos, habilidades, questoes, resolucao, turmas

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="hackiabrasil")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

for r in (alunos.router, questoes.router, turmas.router, habilidades.router, resolucao.router):
    app.include_router(r)


@app.get("/")
def root():
    return {"app": "AdaptIA API", "health": "/health", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
