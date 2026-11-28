"""Modelos Pydantic (contrato com o app; espelhado em app/src/api/types.ts).
TODO: ajustar os campos conforme as telas forem ficando prontas."""

from pydantic import BaseModel


class Prerequisito(BaseModel):
    id: str
    nome: str
    descricao: str = ""


class TurmaIn(BaseModel):
    nome: str
    assunto_id: str = "funcao_2grau"


class Turma(TurmaIn):
    id: str
    codigo: str


class AlunoIn(BaseModel):
    apelido: str
    gostos: list[str] = []


class EntrarTurmaIn(AlunoIn):
    codigo: str


class Aluno(AlunoIn):
    id: str
    turma_id: str | None = None


class ModeloQuestaoIn(BaseModel):
    enunciado: str
    a: int
    b: int
    c: int


class Alternativa(BaseModel):
    id: str
    texto: str


class Questao(BaseModel):
    id: str
    enunciado: str
    alternativas: list[Alternativa]
    prerequisito_id: str | None = None


class RespostaIn(BaseModel):
    aluno_id: str
    alternativa_id: str
    resolucao: str | None = None


class RespostaOut(BaseModel):
    correta: bool
    lacuna: str | None = None
    mensagem: str = ""


class Alerta(BaseModel):
    lacuna: str
    afetados: int
    total: int
    texto: str


class Painel(BaseModel):
    turma: Turma
    alertas: list[Alerta] = []
