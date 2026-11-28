"""Memória pedagógica pura, sem rede/banco/relógio nem texto de resolução.

Persistência: memoria.model_dump(mode='json'); leitura: MemoriaAluno.model_validate.
O backend chama iniciar_sessao UMA vez por sessão e remember após cada resposta.
Os gostos recebidos são os IDs selecionados/validados pelo catálogo de perfil.
"""
from typing import Annotated, Literal, get_args

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from app.schemas import Lacuna, StatusAluno

GostoId = Literal["futebol", "musica", "games", "skate", "cinema", "tecnologia", "arte"]
RefinamentoId = Literal["futebol_jogar", "futebol_assistir", "futebol_videogame", "aprender_exemplos", "aprender_passos", "aprender_visual"]
CATALOGO_GOSTOS = set(get_args(GostoId))
CATALOGO_REFINAMENTOS = set(get_args(RefinamentoId))

HABILIDADES = ("potencias", "regra_sinais", "fracoes", "equacao_2grau", "bhaskara", "funcao_2grau")
BASES = {"sinal_menos_b": "regra_sinais", "delta_sinal": "regra_sinais", "divide_so_raiz": "fracoes"}
LIMIAR_DOMINIO = 0.8
JANELA_EVENTOS = 20


def _validar_habilidade(habilidade_id: str) -> str:
    if habilidade_id in HABILIDADES:
        return habilidade_id
    from app.services.questoes import CONTEUDOS

    if habilidade_id not in CONTEUDOS:
        raise ValueError("Habilidade fora do catálogo")
    return habilidade_id


HabilidadeId = Annotated[str, AfterValidator(_validar_habilidade)]


class _Modelo(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EstadoHabilidade(_Modelo):
    dominio: float = Field(default=0.0, ge=0, le=1)
    status: StatusAluno = "aprendendo"
    tentativas: int = Field(default=0, ge=0)
    acertos: int = Field(default=0, ge=0)
    ultimo_evento: int | None = None
    ultima_sessao: int | None = None

    @model_validator(mode="after")
    def validar_dominio(self):
        if self.acertos > self.tentativas:
            raise ValueError("Acertos não podem ultrapassar tentativas")
        self.dominio = self.acertos / self.tentativas if self.tentativas else 0.0
        if self.status == "domina" and (self.tentativas < 2 or self.dominio < LIMIAR_DOMINIO):
            self.status = "aprendendo"
        return self


class EstadoLacuna(_Modelo):
    habilidade_base: HabilidadeId
    ocorrencias: int = Field(default=0, ge=0)
    ultimo_evento: int | None = None
    ultima_sessao: int | None = None
    resolvida: bool = False
    resolvida_na_sessao: int | None = None
    revisar_depois: int | None = Field(default=None, ge=0)
    confirmada: bool = False


class EventoMemoria(_Modelo):
    questao_id: str
    habilidade_id: HabilidadeId
    correta: bool
    lacuna: Lacuna | None = None
    sessao: int = Field(ge=0)
    ordem: int = Field(ge=1)


class MemoriaAluno(_Modelo):
    versao: int = 1
    apelido: str = Field(min_length=1, max_length=40)
    gostos: list[GostoId] = Field(default_factory=list, max_length=3)
    refinamentos: list[RefinamentoId] = Field(default_factory=list, max_length=3)
    contextos_que_funcionaram: list[str] = Field(default_factory=list, max_length=3)
    habilidades: dict[HabilidadeId, EstadoHabilidade] = Field(default_factory=dict)
    lacunas: dict[Lacuna, EstadoLacuna] = Field(default_factory=dict)
    eventos_recentes: list[EventoMemoria] = Field(default_factory=list, max_length=JANELA_EVENTOS)
    n_eventos: int = Field(default=0, ge=0)
    n_sessoes: int = Field(default=0, ge=0)


class ContextoAprendiz(_Modelo):
    gostos: list[GostoId] = Field(default_factory=list)
    refinamentos: list[RefinamentoId] = Field(default_factory=list, max_length=3)
    contexto_preferido: str | None = None
    habilidades_fracas: list[HabilidadeId] = Field(default_factory=list)
    lacunas_abertas: list[Lacuna] = Field(default_factory=list)
    reverificar: list[Lacuna] = Field(default_factory=list)
    proxima_habilidade: HabilidadeId | None = None
    n_sessoes: int = 0


def new_memory(apelido: str, gostos: list[str]) -> MemoriaAluno:
    return MemoriaAluno(apelido=apelido.strip(), gostos=list(dict.fromkeys(g.strip().lower() for g in gostos if isinstance(g, str) and g.strip().lower() in CATALOGO_GOSTOS))[:3])


def atualizar_refinamentos(memoria: MemoriaAluno, refinamentos: list[str]) -> MemoriaAluno:
    nova = memoria.model_copy(deep=True)
    nova.refinamentos = list(dict.fromkeys(r for r in refinamentos if r in CATALOGO_REFINAMENTOS))[-3:]
    return nova


def iniciar_sessao(memoria: MemoriaAluno) -> MemoriaAluno:
    nova = memoria.model_copy(deep=True)
    nova.n_sessoes += 1
    return nova


def remember(memoria: MemoriaAluno, questao_id: str, habilidade_id: HabilidadeId, correta: bool, *, lacuna: Lacuna | None = None, habilidade_base: HabilidadeId | None = None, contexto: str | None = None, lacuna_revisada: Lacuna | None = None) -> MemoriaAluno:
    """Recebe somente resultado do diagnóstico determinístico, nunca resolução.

    delta_sinal usa regra_sinais por padrão; habilidade_base pode
    especificar potencias. lacuna_revisada restringe qual lacuna a base testa.
    Um acerto resolve a lacuna, mas domínio requer >=80% e >=2 tentativas.
    """
    _validar_habilidade(habilidade_id)
    if lacuna is not None and lacuna not in BASES:
        raise ValueError("Lacuna fora do contrato")
    if correta and lacuna is not None:
        raise ValueError("Uma resposta correta não abre lacuna")
    if habilidade_base is not None and (lacuna is None or habilidade_base not in ({"regra_sinais", "potencias"} if lacuna == "delta_sinal" else {BASES[lacuna]})):
        raise ValueError("Habilidade-base incompatível com a lacuna")
    if lacuna_revisada is not None:
        estado = memoria.lacunas.get(lacuna_revisada)
        if estado is None or estado.habilidade_base != habilidade_id:
            raise ValueError("A questão não testa a base da lacuna revisada")
    nova = memoria.model_copy(deep=True)
    nova.n_eventos += 1
    ordem = nova.n_eventos
    estado = nova.habilidades.setdefault(habilidade_id, EstadoHabilidade())
    estado.tentativas += 1
    estado.acertos += int(correta)
    estado.dominio = estado.acertos / estado.tentativas
    estado.ultimo_evento = ordem
    estado.ultima_sessao = nova.n_sessoes
    estado.status = "domina" if estado.tentativas >= 2 and estado.dominio >= LIMIAR_DOMINIO else "travado" if not correta and estado.tentativas >= 2 else "aprendendo"

    # Errar uma base reabre a lacuna em revisão mesmo sem novo erro de Bhaskara.
    erro = lacuna or (lacuna_revisada if not correta else None)
    if erro:
        base = habilidade_base or (nova.lacunas[erro].habilidade_base if erro in nova.lacunas else BASES[erro])
        registro = nova.lacunas.setdefault(erro, EstadoLacuna(habilidade_base=base))
        registro.habilidade_base = base
        registro.ocorrencias += 1
        registro.ultimo_evento = ordem
        registro.ultima_sessao = nova.n_sessoes
        registro.resolvida = False
        registro.resolvida_na_sessao = None
        registro.revisar_depois = None
        registro.confirmada = False
        base_estado = nova.habilidades.setdefault(base, EstadoHabilidade())
        base_estado.status = "travado" if registro.ocorrencias >= 2 else "aprendendo"

    if correta:
        for chave, registro in nova.lacunas.items():
            if registro.habilidade_base != habilidade_id or lacuna_revisada is not None and chave != lacuna_revisada:
                continue
            if not registro.resolvida:
                registro.resolvida = True
                registro.resolvida_na_sessao = nova.n_sessoes
                registro.revisar_depois = nova.n_sessoes + 2
                registro.confirmada = False
            elif registro.revisar_depois is not None and nova.n_sessoes >= registro.revisar_depois:
                registro.confirmada = True
                registro.revisar_depois = None
        if contexto and contexto in nova.gostos:
            nova.contextos_que_funcionaram = [c for c in nova.contextos_que_funcionaram if c != contexto] + [contexto]
            nova.contextos_que_funcionaram = nova.contextos_que_funcionaram[-3:]
    nova.eventos_recentes.append(EventoMemoria(questao_id=questao_id, habilidade_id=habilidade_id, correta=correta, lacuna=erro, sessao=nova.n_sessoes, ordem=ordem))
    nova.eventos_recentes = nova.eventos_recentes[-JANELA_EVENTOS:]
    return nova


def recall(memoria: MemoriaAluno, assunto: str = "funcao_2grau") -> ContextoAprendiz:
    ordem = HABILIDADES if assunto == "funcao_2grau" else tuple(sorted(memoria.habilidades))
    fracas = [h for h in ordem if h in memoria.habilidades and memoria.habilidades[h].status != "domina"]
    abertas = sorted(k for k, v in memoria.lacunas.items() if not v.resolvida)
    revisoes = sorted(k for k, v in memoria.lacunas.items() if v.resolvida and v.revisar_depois is not None and memoria.n_sessoes >= v.revisar_depois)
    proxima = memoria.lacunas[(abertas or revisoes)[0]].habilidade_base if abertas or revisoes else fracas[0] if fracas else None
    contextos = [c for c in memoria.contextos_que_funcionaram if c in memoria.gostos]
    return ContextoAprendiz(gostos=memoria.gostos.copy(), refinamentos=memoria.refinamentos.copy(), contexto_preferido=contextos[-1] if contextos else memoria.gostos[0] if memoria.gostos else None, habilidades_fracas=fracas, lacunas_abertas=abertas, reverificar=revisoes, proxima_habilidade=proxima, n_sessoes=memoria.n_sessoes)
