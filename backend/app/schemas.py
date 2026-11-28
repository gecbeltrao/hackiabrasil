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

# Catálogo da tela Interesses do app (INTERESSES em app/src/telas.tsx); o app deixa escolher até 3.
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
    titulo: str | None = None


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
    lacuna: str | None = None
    habilidade_base: str | None = None
    explicacao: Explicacao | None = None
    desenho: str | None = Field(None, description="Chave do desenho rough.js no app.")
    resolucao: list[str] | None = None
    proximo: Proximo
    resolucao: list[str] | None = None


# --- 4. GET /turma/{turma_id}/painel ----------------------------------------

class TurmaResumo(BaseModel):
    id: str
    nome: str
    total_alunos: int
    materia: Materia | None = Field(None, exclude_if=_ausente)
    # Extras (não estão no contrato original): o app mostra código e assunto.
    codigo: str | None = None
    assunto: str | None = None
    assunto_titulo: str | None = None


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
    # Extras: contexto pedagógico da lacuna (conteúdo revisado, sem cálculo).
    habilidade_base: str | None = None
    total: int | None = None
    evidencia: str | None = None
    raciocinio: str | None = None
    acao: str | None = None
    passos: list[str] = Field(default_factory=list)


class AlunoResumo(BaseModel):
    id: str
    apelido: str
    taxa_acerto: float = Field(ge=0, le=1)
    status: StatusAluno
    questoes_feitas: int = 0
    habilidades: dict[str, StatusAluno] = Field(default_factory=dict)


class Painel(BaseModel):
    turma: TurmaResumo
    habilidades: list[HabilidadeStatus]
    alertas: list[Alerta]
    alunos: list[AlunoResumo]


# --- Contas da demo (sem senha) e professora ------------------------------------

class LoginIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    login: str = Field(min_length=1, max_length=120)


class LoginOut(BaseModel):
    perfil: Literal["aluno", "professor"]
    id: str
    nome: str
    # aluno
    gostos: list[str] = Field(default_factory=list)
    turma_id: str | None = None
    assunto: str | None = None


class TurmaDaProfessora(BaseModel):
    id: str
    nome: str
    codigo: str
    assunto: str
    assunto_titulo: str
    total_alunos: int
    alertas: list[Alerta] = Field(default_factory=list)


class Professor(BaseModel):
    id: str
    nome: str
    materia: str
    escola: str | None = None
    cidade: str | None = None
    uf: str | None = None
    total_alunos: int
    turmas: list[TurmaDaProfessora]


class NovaTurmaIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    professor_id: str
    nome: str = Field(min_length=1, max_length=60)
    ano: int = Field(1, ge=1, le=3)
    assunto: str = "funcao_2grau"


class TurmaCriada(BaseModel):
    id: str
    nome: str
    codigo: str
    assunto: str


# --- Detalhe do aluno -------------------------------------------------------------

class HabilidadeDoAluno(BaseModel):
    id: str
    titulo: str
    descricao: str | None = None
    status: StatusAluno


class TurmaDoAluno(BaseModel):
    id: str
    nome: str
    codigo: str
    assunto: str
    assunto_titulo: str
    professor: str | None = None
    escola: str | None = None


class AtividadeDoAluno(BaseModel):
    id: str
    titulo: str
    habilidade_id: str


class AlunoDetalhe(BaseModel):
    id: str
    apelido: str
    gostos: list[str]
    turma: TurmaDoAluno | None
    assunto: str
    assunto_titulo: str
    questoes_feitas: int
    acertos: int
    taxa_acerto: float
    status: StatusAluno
    habilidades: list[HabilidadeDoAluno]
    lacunas_abertas: list[Lacuna]
    atividades: list[AtividadeDoAluno] = Field(default_factory=list)


# --- Rotas menores (CONTRATO.md › só se sobrar tempo) -----------------------

class Habilidade(BaseModel):
    id: str
    titulo: str
    descricao: str | None = None
    prerequisitos: list[str] = Field(default_factory=list)


class Assunto(BaseModel):
    id: str
    titulo: str
    descricao: str | None = None
    prerequisitos: list[Habilidade]


class ModeloIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    habilidade_id: str = Field(min_length=1, max_length=60)
    a: int = Field(ge=-100, le=100)
    b: int = Field(ge=-100, le=100)
    c: int = Field(ge=-100, le=100)
    contexto_base: str = Field("", max_length=500)  # opcional: sem ele, entra o contexto da demo
    turma_id: str | None = None  # modelo da turma; None = geral
    materia: Materia | None = Field(None, exclude_if=_ausente)


class Modelo(ModeloIn):
    id: str


class AlternativaPrevia(BaseModel):
    id: str
    texto: str
    correta: bool
    lacuna: str | None = None


class PreviaModelo(BaseModel):
    expressao: str
    alternativas: list[AlternativaPrevia]
