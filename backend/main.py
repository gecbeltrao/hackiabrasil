from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import alunos, assuntos, questoes, turmas

app = FastAPI(title="hackiabrasil")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

for r in (assuntos.router, turmas.router, alunos.router, questoes.router):
    app.include_router(r)


@app.get("/health")
def health():
    return {"status": "ok"}
