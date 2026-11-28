"""Rotas menores do CONTRATO.md (#15): /prerequisitos, /modelos, /aluno/{id}."""

import pytest
from fastapi.testclient import TestClient

from app.services import ia
from main import app

client = TestClient(app)


# --- GET /prerequisitos ---

def test_prerequisitos_funcao_2grau_usa_mapa_revisado_sem_ia(monkeypatch):
    async def nao_chamar(_):
        raise AssertionError("não deveria chamar a IA")
    monkeypatch.setattr(ia, "gerar_prerequisitos", nao_chamar)
    r = client.get("/prerequisitos", params={"assunto": "funcao_2grau"})
    assert r.status_code == 200
    # pré-requisitos DIRETOS do mapa revisado (o mesmo do painel e da tela de assunto)
    assert [h["id"] for h in r.json()] == ["potencias", "regra_sinais", "fracoes", "bhaskara"]


def test_prerequisitos_de_conteudo_do_catalogo_sem_ia(monkeypatch):
    async def nao_chamar(_):
        raise AssertionError("não deveria chamar a IA")
    monkeypatch.setattr(ia, "gerar_prerequisitos", nao_chamar)
    r = client.get("/prerequisitos", params={"assunto": "fracoes"})
    assert r.status_code == 200
    assert all({"id", "titulo", "prerequisitos"} <= set(h) for h in r.json())


def test_prerequisitos_outro_assunto_vem_da_ia(monkeypatch):
    async def falsa(tema):
        return ia.selecionar_prerequisitos({"habilidades": [
            {"id": "angulos", "titulo": "Ângulos", "prerequisitos": []},
            {"id": "trigonometria", "titulo": "Trigonometria", "prerequisitos": ["angulos"]},
        ]})
    monkeypatch.setattr(ia, "gerar_prerequisitos", falsa)
    r = client.get("/prerequisitos", params={"assunto": "trigonometria"})
    assert r.status_code == 200
    assert [h["id"] for h in r.json()] == ["angulos", "trigonometria"]


def test_prerequisitos_ia_fora_do_ar_503(monkeypatch):
    async def vazia(tema):
        return []
    monkeypatch.setattr(ia, "gerar_prerequisitos", vazia)
    assert client.get("/prerequisitos", params={"assunto": "trigonometria"}).status_code == 503


def test_prerequisitos_sem_assunto_422():
    assert client.get("/prerequisitos").status_code == 422


def test_prerequisitos_assunto_so_com_espacos_422(monkeypatch):
    async def nao_chamar(assunto):
        raise AssertionError("assunto vazio não vai para a IA")
    monkeypatch.setattr(ia, "gerar_prerequisitos", nao_chamar)
    assert client.get("/prerequisitos", params={"assunto": "   "}).status_code == 422


@pytest.mark.parametrize("data", [
    None,
    {"habilidades": []},
    {"habilidades": [{"id": "a", "titulo": "A", "prerequisitos": ["fantasma"]}]},
    {"habilidades": [{"id": "a", "titulo": "A", "prerequisitos": []}, {"id": "a", "titulo": "B", "prerequisitos": []}]},
    {"habilidades": [{"id": "Com Espaço", "titulo": "A", "prerequisitos": []}]},
    {"habilidades": [{"id": "a", "titulo": "A", "prerequisitos": ["a"]}]},
])
def test_selecionar_prerequisitos_recusa_mapa_invalido(data):
    assert ia.selecionar_prerequisitos(data) == []


# --- POST /modelos ---

def _modelo(**extra):
    return {"habilidade_id": "funcao_2grau", "a": 1, "b": -5, "c": 6, "contexto_base": "Uma bola é chutada...", **extra}


def test_modelo_valido_e_salvo(db):
    r = client.post("/modelos", json=_modelo())
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["id"] and corpo["a"] == 1 and corpo["b"] == -5 and corpo["c"] == 6
    assert [{k: m[k] for k in _modelo()} for m in db.criados] == [_modelo()]


@pytest.mark.parametrize("coef", [{"a": 1, "b": 2, "c": 1}, {"a": 1, "b": 0, "c": 1}, {"a": 0, "b": 2, "c": 1}])
def test_modelo_que_nao_gera_4_alternativas_e_recusado(coef, db):
    r = client.post("/modelos", json=_modelo(**coef))
    assert r.status_code == 422
    assert db.criados == []


def test_modelo_de_habilidade_sem_abc_e_recusado():
    assert client.post("/modelos", json=_modelo(habilidade_id="fracoes")).status_code == 422


def test_modelo_sem_contexto_e_aceito():
    # contexto é opcional: sem ele, a questão usa o contexto revisado da demo
    assert client.post("/modelos", json=_modelo(contexto_base="")).status_code == 200


def test_modelo_com_contexto_grande_demais_422():
    assert client.post("/modelos", json=_modelo(contexto_base="x" * 501)).status_code == 422


def test_modelo_com_coeficiente_fora_da_faixa_422():
    assert client.post("/modelos", json=_modelo(a=101)).status_code == 422


# --- GET /aluno/{id} ---

def _entrar():
    return client.post("/entrar", json={"codigo_turma": "MAT10A", "apelido": "Ana", "gostos": ["futebol"]}).json()["aluno_id"]


def test_aluno_sem_respostas():
    aluno_id = _entrar()
    r = client.get(f"/aluno/{aluno_id}")
    assert r.status_code == 200
    corpo = r.json()
    assert (corpo["id"], corpo["apelido"], corpo["turma"]["id"]) == (aluno_id, "Ana", "t-mat10a")
    assert (corpo["questoes_feitas"], corpo["taxa_acerto"], corpo["lacunas_abertas"]) == (0, 0.0, [])
    assert {h["status"] for h in corpo["habilidades"]} == {"aprendendo"}


def test_aluno_depois_de_responder(db):
    aluno_id = _entrar()
    q = client.post("/questao", json={"aluno_id": aluno_id, "habilidade_id": "funcao_2grau"}).json()
    salva = db.questoes[q["questao_id"]]
    errada = next(i for i, alt in salva["alternativas"].items() if alt["lacuna"] == "sinal_menos_b")
    client.post("/responder", json={"aluno_id": aluno_id, "questao_id": q["questao_id"], "alternativa_id": errada})
    client.post("/responder", json={"aluno_id": aluno_id, "questao_id": q["questao_id"], "alternativa_id": salva["gabarito"]})

    corpo = client.get(f"/aluno/{aluno_id}").json()
    assert corpo["questoes_feitas"] == 2
    assert corpo["taxa_acerto"] == 0.5
    assert corpo["habilidades"] and all(h["status"] in {"domina", "aprendendo", "travado"} for h in corpo["habilidades"])


def test_aluno_inexistente_404():
    assert client.get("/aluno/nao-existe").status_code == 404
