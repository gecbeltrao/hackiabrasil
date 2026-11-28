"""Pré-geração local por perfil/modelo, substituível por persistência compartilhada.

Chamadas das rotas são síncronas e imediatas. Chamar agendar_preparo dentro do
loop async do servidor; obter_preparado nunca aguarda Devin. Tipos do cache:
'enunciado' -> str; cada ID de lacuna -> dict de explicação; 'perfil' -> dict.
Para modelos da professora, informar contexto_base/expressao; só reutilizar um
texto preparado para o MESMO modelo. Sem esses kwargs, usa o catálogo da demo.
Cache/limites/deduplicação são locais a cada processo (não entre workers).
"""
import asyncio
from collections import OrderedDict
from copy import deepcopy
import hashlib
import json
import logging
from time import monotonic

from app import config
from app.services import ia
from app.services.memoria import MemoriaAluno, atualizar_refinamentos, recall
from app.services.devin import gerar_estruturado

logger = logging.getLogger(__name__)
# Conteúdo da demo revisado (mesmos números do seed e do CONTRATO.md), sem respostas.
_MODELOS = {
    "funcao_2grau": ("Resolva x² − 5x + 6 = 0.", "x**2 - 5*x + 6"),
    "regra_sinais": ("Quanto vale −(−3)?", "-(-3)"),
    "potencias": ("Quanto vale (−5)²?", "(-5)**2"),
    "fracoes": ("Calcule (5 + 1) / 2.", "(5 + 1) / 2"),
}
_cache: OrderedDict[str, tuple[float, dict]] = OrderedDict()
_perfis: OrderedDict[tuple[str, str], tuple[float, str, str, str]] = OrderedDict()
_tasks: dict[str, asyncio.Task] = {}
_ultima_pergunta: OrderedDict[str, int] = OrderedDict()
_limiter: asyncio.Semaphore | None = None
_limiter_loop = None


def _limite() -> int:
    return max(1, config.PREPARO_MAX_ENTRADAS)


def _podar() -> None:
    agora = monotonic()
    for banco in (_cache, _perfis):
        for key in list(banco):
            if banco[key][0] <= agora:
                del banco[key]
        while len(banco) > _limite():
            banco.popitem(last=False)


def _pergunta_fixa(gostos: list[str]) -> dict:
    if any(g.startswith("futebol") for g in ia.gostos_validos(gostos)):
        return {"pergunta_id": "futebol_preferencia", "pergunta": "No futebol, você curte mais jogar, assistir ou videogame?", "opcoes": [
            {"id": "jogar", "texto": "Jogar", "refinamento": "futebol_jogar"},
            {"id": "assistir", "texto": "Assistir", "refinamento": "futebol_assistir"},
            {"id": "videogame", "texto": "Videogame", "refinamento": "futebol_videogame"}]}
    return {"pergunta_id": "forma_aprender", "pergunta": "Como você prefere começar uma explicação?", "opcoes": [
        {"id": "exemplos", "texto": "Com um exemplo", "refinamento": "aprender_exemplos"},
        {"id": "passos", "texto": "Passo a passo", "refinamento": "aprender_passos"},
        {"id": "visual", "texto": "Com um desenho", "refinamento": "aprender_visual"}]}


def _redacoes_pergunta(gostos: list[str]) -> list[str]:
    return [_pergunta_fixa(gostos)["pergunta"], "Qual destas opções combina mais com você?"]


def _selecionar_pergunta(texto: object, gostos: list[str]) -> dict:
    pergunta = _pergunta_fixa(gostos)
    if isinstance(texto, str) and texto in _redacoes_pergunta(gostos):
        pergunta["pergunta"] = texto
    return pergunta


async def _preparar(key: str, gostos: list[str], contexto: str, expressao: str, contexto_preferido: str | None = None, refinamentos: list[str] | None = None) -> None:
    try:
        gostos_redacao = [contexto_preferido] if contexto_preferido in gostos else gostos
        bases = {lacuna: ia.explicar_fallback(lacuna, gostos_redacao) for lacuna in ia.LACUNAS}
        schema = {"type": "object", "additionalProperties": False, "required": ["enunciado", "explicacoes", "pergunta"], "properties": {
            "enunciado": ia.schema_textos("enunciado")["properties"]["enunciado"],
            "explicacoes": {"type": "object", "additionalProperties": False, "required": list(ia.LACUNAS), "properties": {lacuna: ia.schema_textos(*bases[lacuna]) for lacuna in ia.LACUNAS}},
            "pergunta": {"type": "string", "enum": _redacoes_pergunta(gostos)},
        }}
        dados = {"contexto_base": ia.notacao_exibicao(contexto), "expressao": ia.notacao_exibicao(expressao), "gostos": gostos_redacao, "refinamentos": refinamentos or [], "explicacoes_revisadas": bases, "perfil": _pergunta_fixa(gostos)}
        prompt = ia._INSTRUCAO + "Produza o pacote completo em uma resposta. " + ia.PEDIDO_CENARIO + "Preserve a expressão, a ordem de todos os números e a pergunta do enunciado. Use notação de exibição (², −, sem sintaxe Python), não inclua solução. Reformule cada explicação sem alterar sua fórmula nem seus números. A pergunta de perfil deve ser uma redação do catálogo do schema, sem mudar opções. " + json.dumps(dados, ensure_ascii=False)
        data = await gerar_estruturado(prompt, schema)
        data = data if isinstance(data, dict) else {}
        explicacoes = data.get("explicacoes")
        explicacoes = explicacoes if isinstance(explicacoes, dict) else {}
        conteudo = {"enunciado": ia.selecionar_enunciado({"enunciado": data.get("enunciado")}, contexto, expressao, gostos_redacao), "perfil": _selecionar_pergunta(data.get("pergunta"), gostos)}
        for lacuna in ia.LACUNAS:
            conteudo[lacuna] = ia.selecionar_explicacao(explicacoes.get(lacuna), lacuna, gostos_redacao)
        _cache[key] = (monotonic() + max(0, config.PREPARO_TTL), conteudo)
        _cache.move_to_end(key)
        _podar()
    except Exception:
        logger.warning("Preparo indisponível; rotas usam fallback local")


def agendar_preparo(aluno_id: str, gostos: list[str], habilidade_id: str, *, contexto_base: str | None = None, expressao: str | None = None, memoria: MemoriaAluno | None = None) -> None:
    global _limiter, _limiter_loop
    _podar()
    modelo = _MODELOS.get(habilidade_id)
    if contexto_base is None or expressao is None:
        if modelo is None or contexto_base is not None or expressao is not None:
            return
        contexto_base, expressao = modelo
    # Só o resumo mínimo alimenta a geração. Apelido, eventos e lacunas não
    # entram no cache/prompt: o contexto bem-sucedido vem primeiro nos gostos.
    resumo = recall(memoria) if memoria is not None else None
    gostos = ia.gostos_validos(resumo.gostos if resumo else gostos)
    refinamentos = resumo.refinamentos if resumo else []
    contexto_preferido = None
    if resumo and resumo.contexto_preferido in gostos:
        contexto_preferido = resumo.contexto_preferido
        gostos = [contexto_preferido] + [g for g in gostos if g != contexto_preferido]
    key = hashlib.sha256(json.dumps([gostos, refinamentos, habilidade_id, contexto_base, expressao], ensure_ascii=False).encode()).hexdigest()
    _perfis[(aluno_id, habilidade_id)] = (monotonic() + max(0, config.PREPARO_TTL), key, contexto_base, expressao)
    _perfis.move_to_end((aluno_id, habilidade_id))
    _podar()
    if key in _cache or key in _tasks:
        return
    # Fila limitada por configuração; aluno continua recebendo fallback local.
    if len(_tasks) >= _limite():
        return
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return
    if _limiter_loop is not loop:
        _limiter_loop = loop
        _limiter = asyncio.Semaphore(max(1, config.PREPARO_CONCORRENCIA))
    limiter = _limiter

    async def executar():
        try:
            async with limiter:
                await _preparar(key, gostos, contexto_base, expressao, contexto_preferido, refinamentos)
        finally:
            _tasks.pop(key, None)

    _tasks[key] = loop.create_task(executar())


async def aguardar_preparo(aluno_id: str, habilidade_id: str, timeout: float) -> None:
    """Espera (até `timeout` s) a geração já agendada para este aluno/habilidade.
    Não cancela a tarefa se o tempo acabar: ela segue e fica no cache para a próxima vez."""
    perfil = _perfis.get((aluno_id, habilidade_id))
    tarefa = _tasks.get(perfil[1]) if perfil else None
    if tarefa is None or timeout <= 0:
        return
    try:
        await asyncio.wait_for(asyncio.shield(tarefa), timeout)
    except (asyncio.TimeoutError, Exception):
        pass


def obter_preparado(
    aluno_id: str, habilidade_id: str, tipo: str, *,
    contexto_base: str | None = None, expressao: str | None = None,
) -> str | dict | None:
    """Opcionalmente exige o mesmo enunciado e expressão usados no preparo."""
    _podar()
    perfil = _perfis.get((aluno_id, habilidade_id))
    if perfil is None:
        return None
    if contexto_base is not None and perfil[2:] != (contexto_base, expressao):
        return None
    entry = _cache.get(perfil[1])
    if entry is None:
        return None
    return deepcopy(entry[1].get(tipo))


def talvez_pergunta_perfil(aluno_id: str, gostos: list[str], n_sessoes: int = 0, *, memoria: MemoriaAluno | None = None) -> dict | None:
    if memoria is not None:
        resumo = recall(memoria)
        gostos, n_sessoes = resumo.gostos, resumo.n_sessoes
    # Um deslocamento estável evita perguntar a todos no mesmo encontro.
    primeira = 3 + int(hashlib.sha256(aluno_id.encode()).hexdigest()[:8], 16) % 3
    ultima = _ultima_pergunta.get(aluno_id, 0)
    if n_sessoes < primeira or (n_sessoes - primeira) % 3 or n_sessoes - ultima < 3:
        return None
    _ultima_pergunta[aluno_id] = n_sessoes
    _ultima_pergunta.move_to_end(aluno_id)
    while len(_ultima_pergunta) > _limite():
        _ultima_pergunta.popitem(last=False)
    preparada = next((p for habilidade in _MODELOS if (p := obter_preparado(aluno_id, habilidade, "perfil")) is not None), None)
    fixa = _pergunta_fixa(gostos)
    return preparada if preparada and preparada.get("pergunta_id") == fixa["pergunta_id"] else fixa


def refinar_perfil(memoria: MemoriaAluno, pergunta_id: str, opcao_id: str) -> MemoriaAluno:
    """Resolve opção fechada por ID; preserva gostos e devolve nova memória.

    O backend deve verificar que a pergunta foi oferecida ao aluno.
    """
    pergunta = _pergunta_fixa(memoria.gostos)
    opcao = next((o for o in pergunta["opcoes"] if o["id"] == opcao_id), None)
    if pergunta["pergunta_id"] != pergunta_id or opcao is None:
        return memoria.model_copy(deep=True)
    prefixo = "futebol_" if pergunta_id == "futebol_preferencia" else "aprender_"
    refinamentos = [r for r in memoria.refinamentos if not r.startswith(prefixo)] + [opcao["refinamento"]]
    return atualizar_refinamentos(memoria, refinamentos)


async def encerrar_preparos() -> None:
    """Hook opcional de shutdown do servidor."""
    tarefas = list(_tasks.values())
    for task in tarefas:
        task.cancel()
    await asyncio.gather(*tarefas, return_exceptions=True)
    for key, task in list(_tasks.items()):
        if task.done():
            _tasks.pop(key, None)
