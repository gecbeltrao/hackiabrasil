from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import alunos, contas, habilidades, questoes, resolucao, turmas

app = FastAPI(title="hackiabrasil")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

for r in (contas.router, alunos.router, questoes.router, turmas.router, habilidades.router, resolucao.router):
    app.include_router(r)


@app.get("/")
def root():
    return {"app": "lacuna.AI API", "health": "/health", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
