"""Modelos Pydantic: o contrato com o app (CONTRATO.md).
Espelhado nos tipos de app/src/api.ts — mantenha os dois em sincronia."""

import unicodedata
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# Os 3 erros conhecidos (CONTRATO.md › Rota 3). Cada alternativa errada é um deles.
Lacuna = Literal["sinal_menos_b", "delta_sinal", "divide_so_raiz"]

StatusAluno = Literal["domina", "aprendendo", "travado"]

# Catálogo da tela Interesses do app (INTERESSES em app/src/telas.tsx); o app deixa escolher até 3.
Gosto = Literal["futebol", "musica", "games", "skate", "cinema", "tecnologia", "arte"]
MAX_GOSTOS = 3


# --- 1. POST /entrar ---------------------------------------------------------

class EntrarIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    codigo_turma: str = Field("", description="Vazio = modo livre (sem turma).")
    apelido: str = Field(min_length=1, max_length=40)
    gostos: list[Gosto] = Field(default_factory=list, max_length=MAX_GOSTOS)

    @field_validator("codigo_turma", "apelido")
    @classmethod
    def sem_caracteres_de_controle(cls, v: str) -> str:
        # O Postgres recusa \x00 em text; sem isto vira 503 em vez de 422.
        if any(unicodedata.category(c) == "Cc" and c not in "\t\n\r" for c in v):
            raise ValueError("Use só letras, números e espaços.")
        return v


class EntrarOut(BaseModel):
    aluno_id: str
    turma_id: str | None
    assunto: str | None


# --- 2. POST /questao --------------------------------------------------------

class QuestaoIn(BaseModel):
    aluno_id: str
    habilidade_id: str


class Alternativa(BaseModel):
    id: str
    texto: str


class QuestaoOut(BaseModel):
    """O gabarito NÃO vai para o app."""

    questao_id: str
    habilidade_id: str
    enunciado: str
    expressao: str
    alternativas: list[Alternativa]


# --- 3. POST /responder ------------------------------------------------------

class ResponderIn(BaseModel):
    aluno_id: str
    questao_id: str
    alternativa_id: str
    resolucao: str | None = None


class Explicacao(BaseModel):
    diagnostico: str
    teoria: str
    formula: str
    exemplo: str


class Proximo(BaseModel):
    """questao_base: app chama /questao com habilidade_id (e guarda voltar_para).
    voltar: app reabre questao_id. avancar: segue para a próxima."""

    tipo: Literal["questao_base", "voltar", "avancar"]
    habilidade_id: str | None = None
    voltar_para: str | None = None
    questao_id: str | None = None

    @model_validator(mode="after")
    def _campos_do_tipo(self) -> "Proximo":
        """Garante as combinações que o app espera (união discriminada em app/src/api.ts)."""
        exigidos = _CAMPOS_PROXIMO[self.tipo]
        preenchidos = {c for c in ("habilidade_id", "voltar_para", "questao_id") if getattr(self, c) is not None}
        if preenchidos != exigidos:
            raise ValueError(f"proximo.tipo={self.tipo} exige exatamente {sorted(exigidos)}, veio {sorted(preenchidos)}")
        return self


_CAMPOS_PROXIMO = {
    "questao_base": {"habilidade_id", "voltar_para"},
    "voltar": {"questao_id"},
    "avancar": set(),
}


class ResponderOut(BaseModel):
    """Campos None são omitidos na resposta (a rota usa response_model_exclude_none)."""

    correta: bool
    lacuna: Lacuna | None = None
    habilidade_base: str | None = None
    explicacao: Explicacao | None = None
    desenho: str | None = Field(None, description="Chave do desenho rough.js no app.")
    proximo: Proximo


# --- 4. GET /turma/{turma_id}/painel ----------------------------------------

class TurmaResumo(BaseModel):
    id: str
    nome: str
    total_alunos: int


class HabilidadeStatus(BaseModel):
    id: str
    titulo: str
    dominam: int
    aprendendo: int
    travados: int


class Alerta(BaseModel):
    lacuna: Lacuna
    afetados: int
    texto: str
    ajudantes: list[str] = Field(default_factory=list)


class AlunoResumo(BaseModel):
    id: str
    apelido: str
    taxa_acerto: float = Field(ge=0, le=1)
    status: StatusAluno


class Painel(BaseModel):
    turma: TurmaResumo
    habilidades: list[HabilidadeStatus]
    alertas: list[Alerta]
    alunos: list[AlunoResumo]


# --- Rotas menores (CONTRATO.md › só se sobrar tempo) -----------------------

class Habilidade(BaseModel):
    id: str
    titulo: str
    prerequisitos: list[str] = Field(default_factory=list)


class ModeloIn(BaseModel):
    habilidade_id: str
    a: int
    b: int
    c: int
    contexto_base: str


class Modelo(ModeloIn):
    id: str
