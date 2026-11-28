"""Modelos Pydantic: o contrato com o app (CONTRATO.md).
Espelhado nos tipos de app/src/api.ts — mantenha os dois em sincronia."""

from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, JsonValue, model_validator

from .services.questoes.catalogo import CATALOGO, CONTEUDOS

_LACUNAS_DO_CATALOGO = frozenset(erro.lacuna for modelo in CATALOGO.values() for erro in modelo.erros)


def _lacuna_catalogada(valor: str) -> str:
    if valor not in _LACUNAS_DO_CATALOGO:
        raise ValueError(f"lacuna desconhecida: {valor!r}")
    return valor


def _habilidade_catalogada(valor: str) -> str:
    if valor not in CONTEUDOS:
        raise ValueError(f"habilidade base desconhecida: {valor!r}")
    return valor


def _ausente(valor: object) -> bool:
    return valor is None


Lacuna = Annotated[str, AfterValidator(_lacuna_catalogada)]
HabilidadeBase = Annotated[str, AfterValidator(_habilidade_catalogada)]
Materia = Literal["matematica", "portugues"]
StatusAluno = Literal["domina", "aprendendo", "travado"]

# Catálogo da tela Interesses do app (INTERESSES em app/src/telas.tsx).
Gosto = Literal["futebol", "musica", "games", "skate", "cinema", "tecnologia", "arte"]
MAX_GOSTOS = 3


# --- 1. POST /entrar ---------------------------------------------------------

class EntrarIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    codigo_turma: str = Field("", description="Vazio = modo livre (sem turma).")
    apelido: str = Field(min_length=1, max_length=40)
    gostos: list[Gosto] = Field(default_factory=list, max_length=MAX_GOSTOS)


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
    expressao: str | None = Field(None, description="Texto de exibição da expressão.", exclude_if=_ausente)
    alternativas: list[Alternativa]
    materia: Materia | None = Field(None, exclude_if=_ausente)
    titulo: str | None = Field(None, exclude_if=_ausente)


# --- 3. POST /responder ------------------------------------------------------

class ResponderIn(BaseModel):
    aluno_id: str
    questao_id: str
    alternativa_id: str
    resolucao: str | None = None


class PerguntaPasso(BaseModel):
    texto: str
    alternativas: list[Alternativa]
    correta: str  # id da alternativa correta da pergunta interativa

    @model_validator(mode="after")
    def _correta_existe(self) -> "PerguntaPasso":
        if self.correta not in {alternativa.id for alternativa in self.alternativas}:
            raise ValueError("correta precisa indicar uma das alternativas da pergunta")
        return self


class Passo(BaseModel):
    fala: str
    cena: str
    parametros: dict[str, JsonValue]
    pergunta: PerguntaPasso | None = None


class Explicacao(BaseModel):
    diagnostico: str
    teoria: str
    formula: str
    exemplo: str
    calculo: str | None = None
    passos: list[Passo] | None = None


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
    habilidade_base: HabilidadeBase | None = None
    explicacao: Explicacao | None = None
    desenho: str | None = Field(None, description="Chave do desenho rough.js no app.")
    resolucao: list[str] | None = None
    proximo: Proximo


# --- 4. GET /turma/{turma_id}/painel ----------------------------------------

class TurmaResumo(BaseModel):
    id: str
    nome: str
    total_alunos: int
    materia: Materia | None = Field(None, exclude_if=_ausente)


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
    materia: Materia | None = Field(None, exclude_if=_ausente)


class Modelo(ModeloIn):
    id: str
