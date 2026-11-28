"""As rotas respondem no formato do CONTRATO.md (hoje com mocks do caso da Ana)."""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_rotas_do_contrato_existem():
    paths = app.openapi()["paths"]
    assert "post" in paths["/entrar"]
    assert "post" in paths["/questao"]
    assert "post" in paths["/responder"]
    assert "get" in paths["/turma/{turma_id}/painel"]


# --- 1. /entrar ---

def test_entrar_na_turma():
    r = client.post("/entrar", json={"codigo_turma": "1A-2026", "apelido": "Ana", "gostos": ["futebol"]})
    assert r.status_code == 200
    corpo = r.json()
    assert set(corpo) == {"aluno_id", "turma_id", "assunto"}
    assert corpo["assunto"] == "funcao_2grau"
    assert corpo["turma_id"]


def test_entrar_modo_livre():
    r = client.post("/entrar", json={"codigo_turma": "", "apelido": "Ana", "gostos": []})
    assert r.status_code == 200
    assert r.json()["turma_id"] is None
    assert r.json()["assunto"] is None


def test_entrar_sem_apelido_falha():
    assert client.post("/entrar", json={"codigo_turma": "", "apelido": ""}).status_code == 422


def test_entrar_codigo_so_com_espacos_e_modo_livre():
    r = client.post("/entrar", json={"codigo_turma": "   ", "apelido": " Ana ", "gostos": []})
    assert r.status_code == 200
    assert r.json()["turma_id"] is None


def test_entrar_apelido_so_com_espacos_falha():
    assert client.post("/entrar", json={"codigo_turma": "", "apelido": "   "}).status_code == 422


# --- 2. /questao ---

def test_questao_formato_sem_gabarito():
    r = client.post("/questao", json={"aluno_id": "a1", "habilidade_id": "funcao_2grau"})
    assert r.status_code == 200
    corpo = r.json()
    assert set(corpo) == {"questao_id", "habilidade_id", "enunciado", "expressao", "alternativas"}
    assert corpo["expressao"] == "x**2 - 5*x + 6"
    assert [a["id"] for a in corpo["alternativas"]] == ["A", "B", "C", "D"]
    assert all(set(a) == {"id", "texto"} for a in corpo["alternativas"])


@pytest.mark.parametrize("habilidade", ["regra_sinais", "potencias", "fracoes"])
def test_toda_habilidade_base_do_contrato_tem_questao(habilidade):
    r = client.post("/questao", json={"aluno_id": "a1", "habilidade_id": habilidade})
    assert r.status_code == 200
    q = r.json()
    assert q["habilidade_id"] == habilidade
    assert _responder(q["questao_id"], "A")["proximo"] == {"tipo": "voltar", "questao_id": "q1"}
    errou = _responder(q["questao_id"], "B")
    assert errou["habilidade_base"] == habilidade
    assert errou["proximo"] == {"tipo": "questao_base", "habilidade_id": habilidade, "voltar_para": "q1"}


def test_questao_habilidade_desconhecida_404():
    r = client.post("/questao", json={"aluno_id": "a1", "habilidade_id": "nao_existe"})
    assert r.status_code == 404


# --- 3. /responder: roteiro da Ana ---

def _responder(questao_id: str, alternativa_id: str):
    r = client.post(
        "/responder",
        json={"aluno_id": "a1", "questao_id": questao_id, "alternativa_id": alternativa_id},
    )
    assert r.status_code == 200
    return r.json()


def test_roteiro_da_ana():
    # Erra com −b trocado -> vai para a base regra_sinais, guardando a volta.
    erro = _responder("q1", "B")
    assert erro["correta"] is False
    assert erro["lacuna"] == "sinal_menos_b"
    assert erro["habilidade_base"] == "regra_sinais"
    assert erro["desenho"] == "sinal_menos_b"
    assert set(erro["explicacao"]) == {"diagnostico", "teoria", "formula", "exemplo"}
    assert erro["proximo"] == {"tipo": "questao_base", "habilidade_id": "regra_sinais", "voltar_para": "q1"}

    # App pede a questão da base.
    base = client.post("/questao", json={"aluno_id": "a1", "habilidade_id": "regra_sinais"}).json()

    # Acerta a base -> volta para a original (formato exato do contrato).
    assert _responder(base["questao_id"], "A") == {"correta": True, "proximo": {"tipo": "voltar", "questao_id": "q1"}}

    # Acerta a original -> avança.
    assert _responder("q1", "A") == {"correta": True, "proximo": {"tipo": "avancar"}}


@pytest.mark.parametrize(
    ("alternativa", "lacuna", "base"),
    [("B", "sinal_menos_b", "regra_sinais"), ("C", "delta_sinal", "regra_sinais"), ("D", "divide_so_raiz", "fracoes")],
)
def test_cada_alternativa_errada_e_um_erro_conhecido(alternativa, lacuna, base):
    corpo = _responder("q1", alternativa)
    assert corpo["lacuna"] == lacuna
    assert corpo["habilidade_base"] == base


@pytest.mark.parametrize("alternativa", ["B", "C", "D"])
def test_toda_base_sugerida_tem_questao_e_volta(alternativa):
    erro = _responder("q1", alternativa)
    base = client.post("/questao", json={"aluno_id": "a1", "habilidade_id": erro["proximo"]["habilidade_id"]})
    assert base.status_code == 200
    assert _responder(base.json()["questao_id"], "A")["proximo"] == {"tipo": "voltar", "questao_id": "q1"}


def test_errar_questao_base_repete_a_base_sem_lacuna_de_bhaskara():
    corpo = _responder("qb1", "B")
    assert corpo["correta"] is False
    assert "lacuna" not in corpo
    assert corpo["proximo"] == {"tipo": "questao_base", "habilidade_id": "regra_sinais", "voltar_para": "q1"}


def test_responder_alternativa_inexistente_422():
    r = client.post("/responder", json={"aluno_id": "a1", "questao_id": "q1", "alternativa_id": "Z"})
    assert r.status_code == 422


def test_responder_questao_inexistente_404():
    r = client.post("/responder", json={"aluno_id": "a1", "questao_id": "zzz", "alternativa_id": "A"})
    assert r.status_code == 404


@pytest.mark.parametrize(
    "campos",
    [
        {"tipo": "questao_base", "habilidade_id": "regra_sinais"},  # falta voltar_para
        {"tipo": "voltar"},  # falta questao_id
        {"tipo": "avancar", "questao_id": "q1"},  # campo a mais
    ],
)
def test_proximo_rejeita_combinacao_fora_do_contrato(campos):
    from pydantic import ValidationError

    from app.schemas import Proximo

    with pytest.raises(ValidationError):
        Proximo(**campos)


# --- 4. /painel ---

def test_painel_formato():
    r = client.get("/turma/t1/painel")
    assert r.status_code == 200
    corpo = r.json()
    assert set(corpo) == {"turma", "habilidades", "alertas", "alunos"}
    assert set(corpo["turma"]) == {"id", "nome", "total_alunos"}
    assert corpo["turma"]["id"] == "t1"
    for h in corpo["habilidades"]:
        assert set(h) == {"id", "titulo", "dominam", "aprendendo", "travados"}
        assert h["dominam"] + h["aprendendo"] + h["travados"] == corpo["turma"]["total_alunos"]
    assert corpo["alertas"], "mock deve ter o alerta da turma"
    alerta = corpo["alertas"][0]
    assert set(alerta) == {"lacuna", "afetados", "texto", "ajudantes"}
    assert alerta["afetados"] / corpo["turma"]["total_alunos"] >= 0.3
    for a in corpo["alunos"]:
        assert set(a) == {"id", "apelido", "taxa_acerto", "status"}


# --- Rotas menores ainda não implementadas ---

@pytest.mark.parametrize(
    ("metodo", "caminho", "corpo"),
    [
        ("get", "/prerequisitos?assunto=funcao_2grau", None),
        ("post", "/modelos", {"habilidade_id": "funcao_2grau", "a": 1, "b": -5, "c": 6, "contexto_base": "x"}),
        ("get", "/aluno/a1", None),
    ],
)
def test_rotas_menores_501(metodo, caminho, corpo):
    r = getattr(client, metodo)(caminho, json=corpo) if corpo else getattr(client, metodo)(caminho)
    assert r.status_code == 501
