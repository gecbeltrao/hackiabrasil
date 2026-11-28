from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="hackiabrasil")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/")
def root():
    return {"app": "AdaptIA API", "health": "/health", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
