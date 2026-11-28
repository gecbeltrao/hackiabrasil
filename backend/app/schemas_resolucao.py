"""Modelos da foto da resolução (CONTRATO.md › 3b). Espelhados em app/src/api-foto.ts.
Separados de schemas.py para não conflitar com o #37."""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas import Lacuna


class PassoLido(BaseModel):
    n: int
    texto: str = Field(description="A linha como o aluno escreveu (OCR).")
    correto: bool


class ErroResolucao(BaseModel):
    passo: int
    descricao: str = Field(description="Fala com o aluno: o que mudou naquele passo.")
    lacuna: Lacuna | None = None


class AnaliseOut(BaseModel):
    analise_id: str
    status: Literal["processando", "pronta", "erro"]
    passos: list[PassoLido] | None = None
    erro: ErroResolucao | None = None
    mensagem: str | None = Field(None, description="Motivo quando status = erro.")
    fonte: Literal["devin", "mock"] | None = None
    devin_url: str | None = Field(None, description="Sessão no app do Devin, para depurar.")
