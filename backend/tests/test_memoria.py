import asyncio
import json

import pytest
from pydantic import ValidationError

from app.services import preparo
from app.services.memoria import (
    MemoriaAluno, EstadoHabilidade, iniciar_sessao, new_memory, recall, remember,
)


def memoria_ana():
    memoria = iniciar_sessao(new_memory("Ana", ["futebol"]))
    return remember(memoria, "q1", "funcao_2grau", False, lacuna="sinal_menos_b")


def acertar_base(memoria):
    return remember(memoria, "qb1", "regra_sinais", True, lacuna_revisada="sinal_menos_b", contexto="futebol")


def test_ana_lacuna_base_dominio_e_reverificacao():
    memoria = memoria_ana()
    assert recall(memoria).proxima_habilidade == "regra_sinais"
    assert recall(memoria).lacunas_abertas == ["sinal_menos_b"]
    assert memoria.habilidades["regra_sinais"].tentativas == 0
    primeira = acertar_base(memoria)
    assert primeira.habilidades["regra_sinais"].dominio == 1
    assert primeira.habilidades["regra_sinais"].status == "aprendendo"
    assert primeira.lacunas["sinal_menos_b"].resolvida
    assert primeira.lacunas["sinal_menos_b"].revisar_depois == 3
    segunda = acertar_base(primeira)
    assert segunda.habilidades["regra_sinais"].status == "domina"
    assert segunda.lacunas["sinal_menos_b"].revisar_depois == 3
    assert recall(segunda).contexto_preferido == "futebol"
    sessao2 = iniciar_sessao(segunda)
    assert recall(sessao2).reverificar == []
    sessao3 = iniciar_sessao(sessao2)
    resumo = recall(sessao3)
    assert resumo.reverificar == ["sinal_menos_b"]
    assert resumo.proxima_habilidade == "regra_sinais"
    assert resumo.lacunas_abertas == []
    confirmada = acertar_base(sessao3)
    assert confirmada.lacunas["sinal_menos_b"].confirmada
    assert confirmada.lacunas["sinal_menos_b"].revisar_depois is None
    assert recall(confirmada).reverificar == []


def test_erro_na_reverificacao_reabre_e_reagenda():
    memoria = iniciar_sessao(iniciar_sessao(acertar_base(memoria_ana())))
    memoria = remember(memoria, "reteste", "regra_sinais", False, lacuna_revisada="sinal_menos_b")
    assert not memoria.lacunas["sinal_menos_b"].resolvida
    assert not memoria.lacunas["sinal_menos_b"].confirmada
    assert memoria.lacunas["sinal_menos_b"].revisar_depois is None
    assert memoria.lacunas["sinal_menos_b"].ocorrencias == 2
    assert memoria.habilidades["regra_sinais"].status == "travado"
    assert recall(memoria).lacunas_abertas == ["sinal_menos_b"]
    assert acertar_base(memoria).lacunas["sinal_menos_b"].revisar_depois == 5


def test_um_acerto_nao_basta_e_limiar_exato():
    memoria = new_memory("Ana", [])
    memoria = remember(memoria, "q", "fracoes", False)
    memoria = remember(memoria, "q", "fracoes", True)
    assert memoria.habilidades["fracoes"].status == "aprendendo"
    for _ in range(3):
        memoria = remember(memoria, "q", "fracoes", True)
    assert memoria.habilidades["fracoes"].dominio == 0.8
    assert memoria.habilidades["fracoes"].status == "domina"
    assert EstadoHabilidade(tentativas=1, acertos=1, status="domina").status == "aprendendo"
    assert EstadoHabilidade(tentativas=1001, acertos=800, status="domina").status != "domina"


def test_pureza_json_janela_e_sem_resolucao():
    original = new_memory(" Ana ", ["futebol", "futebol", "musica"])
    antes = original.model_dump_json()
    memoria = iniciar_sessao(original)
    for index in range(25):
        memoria = remember(memoria, f"q{index}", "fracoes", True, contexto="texto não selecionado")
    assert original.model_dump_json() == antes
    assert memoria.n_sessoes == 1 and memoria.n_eventos == 25
    assert len(memoria.eventos_recentes) == 20
    assert memoria.contextos_que_funcionaram == []
    assert MemoriaAluno.model_validate(json.loads(memoria.model_dump_json())) == memoria
    assert "resolucao" not in memoria.model_dump_json()
    assert "eventos_recentes" not in recall(memoria).model_dump_json()
    assert "Ana" not in recall(memoria).model_dump_json()
    with pytest.raises(ValidationError):
        MemoriaAluno.model_validate({**memoria.model_dump(), "resolucao": "texto privado"})


def test_mapeamentos_e_lacunas_independentes():
    memoria = remember(new_memory("Ana", []), "q1", "funcao_2grau", False, lacuna="sinal_menos_b")
    memoria = remember(memoria, "q2", "funcao_2grau", False, lacuna="delta_sinal", habilidade_base="potencias")
    memoria = remember(memoria, "q3", "funcao_2grau", False, lacuna="divide_so_raiz")
    assert memoria.lacunas["divide_so_raiz"].habilidade_base == "fracoes"
    memoria = remember(memoria, "base", "potencias", True, lacuna_revisada="delta_sinal")
    assert memoria.lacunas["delta_sinal"].resolvida
    assert not memoria.lacunas["sinal_menos_b"].resolvida
    assert not memoria.lacunas["divide_so_raiz"].resolvida
    with pytest.raises(ValueError):
        remember(memoria, "q", "potencias", True, lacuna_revisada="sinal_menos_b")
    with pytest.raises(ValueError):
        remember(memoria, "q", "funcao_2grau", False, lacuna="divide_so_raiz", habilidade_base="potencias")


def test_preparo_recebe_so_gostos_e_contexto_que_funcionou(monkeypatch):
    memoria = new_memory("APELIDO_PRIVADO", ["futebol", "musica"])
    memoria = remember(memoria, "questao_privada", "fracoes", True, contexto="musica")
    chamadas = []
    async def gerar(prompt, schema):
        chamadas.append(json.loads(prompt[prompt.index("{"):]))
        assert "APELIDO_PRIVADO" not in prompt and "questao_privada" not in prompt
        return None
    monkeypatch.setattr(preparo, "gerar_estruturado", gerar)
    async def run():
        preparo._cache.clear()
        preparo._perfis.clear()
        preparo.agendar_preparo("id_privado", [], "funcao_2grau", memoria=memoria)
        await asyncio.gather(*list(preparo._tasks.values()))
        assert "música" in preparo.obter_preparado("id_privado", "funcao_2grau", "enunciado")
    asyncio.run(run())
    assert len(chamadas) == 1 and chamadas[0]["gostos"] == ["musica"]


def test_perfil_usa_numero_de_sessoes_da_memoria():
    memoria = new_memory("Ana", ["futebol"])
    preparo._ultima_pergunta.clear()
    preparo._perfis.clear()
    assert preparo.talvez_pergunta_perfil("a_memoria", [], 99, memoria=memoria) is None
    sessoes_com_pergunta = []
    for _ in range(10):
        memoria = iniciar_sessao(memoria)
        pergunta = preparo.talvez_pergunta_perfil("a_memoria", [], memoria=memoria)
        if pergunta:
            sessoes_com_pergunta.append(memoria.n_sessoes)
            assert pergunta["pergunta_id"] == "futebol_preferencia"
    assert sessoes_com_pergunta[0] >= 3
    assert all(b - a >= 3 for a, b in zip(sessoes_com_pergunta, sessoes_com_pergunta[1:]))


def test_refinamentos_separados_sem_ocupar_gostos():
    from app.services.memoria import atualizar_refinamentos
    memoria = new_memory("Ana", ["futebol", "musica", "arte"])
    nova = preparo.refinar_perfil(memoria, "futebol_preferencia", "jogar")
    nova = preparo.refinar_perfil(nova, "futebol_preferencia", "assistir")
    assert nova.gostos == memoria.gostos and len(nova.gostos) == 3
    assert nova.refinamentos == ["futebol_assistir"]
    assert memoria.refinamentos == []
    assert recall(nova).refinamentos == ["futebol_assistir"]
    assert MemoriaAluno.model_validate_json(nova.model_dump_json()) == nova
    assert preparo.refinar_perfil(nova, "futebol_preferencia", "TEXTO LIVRE") == nova
    assert len(atualizar_refinamentos(nova, ["futebol_jogar", "aprender_visual", "aprender_passos", "aprender_exemplos"]).refinamentos) == 3


def test_new_memory_ignora_gosto_que_nao_e_texto():
    from app.services.memoria import new_memory
    assert new_memory("Ana", [None, 3, " Futebol "]).gostos == ["futebol"]
