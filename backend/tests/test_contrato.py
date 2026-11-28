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
    r = client.post("/entrar", json={"codigo_turma": "MAT10A", "apelido": "Ana", "gostos": ["futebol"]})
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

@pytest.fixture
def aluno_id():
    r = client.post("/entrar", json={"codigo_turma": "MAT10A", "apelido": "Ana", "gostos": ["futebol"]})
    assert r.status_code == 200
    return r.json()["aluno_id"]


def _questao(aluno_id, habilidade="funcao_2grau"):
    r = client.post("/questao", json={"aluno_id": aluno_id, "habilidade_id": habilidade})
    assert r.status_code == 200
    return r.json()


def _responder(aluno_id, questao_id, alternativa_id, **extras):
    r = client.post("/responder", json={
        "aluno_id": aluno_id, "questao_id": questao_id, "alternativa_id": alternativa_id, **extras,
    })
    assert r.status_code == 200
    return r.json()


def _distrator(questao, lacuna):
    return next(a for a, dados in questao["alternativas"].items() if dados["lacuna"] == lacuna)


def test_questao_formato_sem_gabarito(aluno_id, db):
    corpo = _questao(aluno_id)
    assert set(corpo) - {"titulo"} == {"questao_id", "habilidade_id", "enunciado", "expressao", "alternativas"}
    assert corpo["expressao"] == "x**2 - 5*x + 6"
    assert "futebol" in corpo["enunciado"].lower()
    assert [a["id"] for a in corpo["alternativas"]] == ["A", "B", "C", "D"]
    assert all(set(a) == {"id", "texto"} for a in corpo["alternativas"])
    salva = db.questoes[corpo["questao_id"]]
    assert salva["alternativas"][salva["gabarito"]]["lacuna"] is None


@pytest.mark.parametrize("habilidade", ["regra_sinais", "potencias", "fracoes"])
def test_toda_habilidade_base_do_contrato_tem_questao(aluno_id, db, habilidade):
    q = _questao(aluno_id, habilidade)
    assert q["habilidade_id"] == habilidade
    salva = db.questoes[q["questao_id"]]
    assert salva["origem_id"] is None
    assert _responder(aluno_id, q["questao_id"], salva["gabarito"])["proximo"] == {"tipo": "avancar"}


def test_questao_habilidade_desconhecida_404(aluno_id):
    r = client.post("/questao", json={"aluno_id": aluno_id, "habilidade_id": "nao_existe"})
    assert r.status_code == 404


# --- 3. /responder: roteiro da Ana ---

def test_roteiro_da_ana(aluno_id, db):
    original = _questao(aluno_id)["questao_id"]
    q = db.questoes[original]
    erro = _responder(aluno_id, original, _distrator(q, "sinal_menos_b"), resolucao="texto privado")
    assert erro["correta"] is False
    assert erro["lacuna"] == erro["desenho"] == "sinal_menos_b"
    assert erro["habilidade_base"] == "regra_sinais"
    assert set(erro["explicacao"]) == {"diagnostico", "teoria", "formula", "exemplo", "calculo"}
    assert erro["explicacao"]["calculo"] == "−b = b"
    assert "gols" in erro["explicacao"]["exemplo"]
    assert erro["proximo"] == {"tipo": "questao_base", "habilidade_id": "regra_sinais", "voltar_para": original}

    base = _questao(aluno_id, erro["proximo"]["habilidade_id"])["questao_id"]
    assert db.questoes[base]["origem_id"] == original
    assert _responder(aluno_id, base, db.questoes[base]["gabarito"]) == {
        "correta": True, "proximo": {"tipo": "voltar", "questao_id": original},
    }
    avancou = _responder(aluno_id, original, q["gabarito"])
    assert avancou["correta"] is True
    assert avancou["proximo"] == {"tipo": "avancar"}
    assert avancou["resolucao"] == q["resolucao"]
    assert "gabarito" not in avancou
    assert [(r["questao_id"], r["correta"], r["lacuna"]) for r in db.respostas] == [
        (original, False, "sinal_menos_b"), (base, True, None), (original, True, None),
    ]
    memoria = db.memorias[aluno_id]
    assert memoria["n_sessoes"] == 1 and memoria["n_eventos"] == 3
    assert memoria["lacunas"]["sinal_menos_b"]["resolvida"] is True
    assert db.respostas[0]["resolucao"] == "texto privado"
    assert "texto privado" not in repr(memoria)


@pytest.mark.parametrize(
    ("lacuna", "habilidade"),
    [("sinal_menos_b", "regra_sinais"), ("delta_sinal", "regra_sinais"), ("divide_so_raiz", "fracoes")],
)
def test_cada_alternativa_errada_diagnostica_e_sugere_uma_base(aluno_id, db, lacuna, habilidade):
    original = _questao(aluno_id)["questao_id"]
    erro = _responder(aluno_id, original, _distrator(db.questoes[original], lacuna))
    assert erro["lacuna"] == lacuna
    assert erro["habilidade_base"] == habilidade
    base = _questao(aluno_id, habilidade)["questao_id"]
    assert _responder(aluno_id, base, db.questoes[base]["gabarito"])["proximo"] == {
        "tipo": "voltar", "questao_id": original,
    }


def test_errar_questao_base_repete_a_base_sem_lacuna_de_bhaskara(aluno_id, db):
    original = _questao(aluno_id)["questao_id"]
    _responder(aluno_id, original, _distrator(db.questoes[original], "sinal_menos_b"))
    base = _questao(aluno_id, "regra_sinais")["questao_id"]
    errada = next(a for a in db.questoes[base]["alternativas"] if a != db.questoes[base]["gabarito"])
    corpo = _responder(aluno_id, base, errada)
    assert corpo["correta"] is False
    assert "lacuna" not in corpo
    assert corpo["proximo"] == {"tipo": "questao_base", "habilidade_id": "regra_sinais", "voltar_para": original}
    assert db.respostas[-1]["lacuna"] == db.questoes[base]["alternativas"][errada]["lacuna"]
    outra = _questao(aluno_id, "regra_sinais")["questao_id"]
    assert db.questoes[outra]["origem_id"] == original


def test_responder_alternativa_inexistente_422(aluno_id, db):
    q = _questao(aluno_id)["questao_id"]
    r = client.post("/responder", json={"aluno_id": aluno_id, "questao_id": q, "alternativa_id": "Z"})
    assert r.status_code == 422
    assert not db.respostas


def test_responder_questao_inexistente_404(aluno_id):
    r = client.post("/responder", json={"aluno_id": aluno_id, "questao_id": "zzz", "alternativa_id": "A"})
    assert r.status_code == 404


def test_responder_questao_de_outro_aluno_404(aluno_id, db):
    q = _questao(aluno_id)["questao_id"]
    outro = client.post("/entrar", json={"apelido": "Bia"}).json()["aluno_id"]
    r = client.post("/responder", json={"aluno_id": outro, "questao_id": q, "alternativa_id": "A"})
    assert r.status_code == 404
    assert not db.respostas


def test_questao_usa_preparo_do_mesmo_modelo_ou_agenda_fallback(aluno_id, monkeypatch):
    from app.services import preparo

    chamadas = []
    monkeypatch.setattr(preparo, "agendar_preparo", lambda *args, **kwargs: chamadas.append(kwargs))
    assert "futebol" in _questao(aluno_id)["enunciado"].lower()
    assert chamadas[0]["expressao"] == "x**2 - 5*x + 6"

    def obter(aluno, habilidade, tipo, *, contexto_base, expressao):
        assert (aluno, habilidade, tipo) == (aluno_id, "funcao_2grau", "enunciado")
        assert contexto_base == chamadas[0]["contexto_base"]
        assert expressao == chamadas[0]["expressao"]
        return "Enunciado preparado."

    monkeypatch.setattr(preparo, "obter_preparado", obter)
    assert _questao(aluno_id)["enunciado"] == "Enunciado preparado."
    assert len(chamadas) == 1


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
