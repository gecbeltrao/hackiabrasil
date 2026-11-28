"""Rotas que trocaram o mock por dados do banco: login, professora, painel, aluno,
pré-requisitos e modelos (banco falso de conftest.py com a memória do seed)."""

import pytest
from fastapi.testclient import TestClient

from main import app
from tests.conftest import PROFESSORA, TURMA_DEMO

client = TestClient(app)


# --- /login (sem senha) ---

def test_login_da_professora_sem_diferenciar_maiusculas():
    r = client.post("/login", json={"login": " Mariana@AdaptIA.demo "})
    assert r.status_code == 200
    assert r.json()["perfil"] == "professor"
    assert r.json()["id"] == PROFESSORA["id"]


def test_login_da_aluna_traz_turma_e_gostos(turma_mat10a):
    r = client.post("/login", json={"login": "ana@adaptia.demo"})
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["perfil"] == "aluno"
    assert corpo["nome"] == "Ana"
    assert corpo["turma_id"] == turma_mat10a
    assert corpo["assunto"] == "funcao_2grau"
    assert corpo["gostos"] == ["futebol", "musica"]


@pytest.mark.parametrize("login", ["ninguem@adaptia.demo", "ana"])
def test_login_inexistente_404(login):
    assert client.post("/login", json={"login": login}).status_code == 404


def test_login_vazio_422():
    assert client.post("/login", json={"login": "  "}).status_code == 422


# --- painel com os números combinados ---

def test_painel_da_mat10a_bate_com_o_combinado(turma_mat10a):
    corpo = client.get(f"/turma/{turma_mat10a}/painel").json()
    assert corpo["turma"]["total_alunos"] == 38
    assert corpo["turma"]["codigo"] == "MAT10A"
    sinais = next(h for h in corpo["habilidades"] if h["id"] == "regra_sinais")
    assert (sinais["dominam"], sinais["travados"]) == (16, 22)
    assert [h["id"] for h in corpo["habilidades"]] == ["potencias", "regra_sinais", "fracoes", "bhaskara"]
    [alerta] = corpo["alertas"]
    assert alerta["lacuna"] == "sinal_menos_b"
    assert alerta["afetados"] == 22
    assert alerta["ajudantes"] == ["Gabriel", "Beatriz", "Camila", "Heitor", "Valentina"]
    assert alerta["texto"].startswith("22 de 38")
    ana = corpo["alunos"][0]
    assert ana["apelido"] == "Ana"
    assert ana["status"] == "travado"
    assert ana["habilidades"]["regra_sinais"] == "travado"


def test_turma_sem_alunos_nao_tem_alerta():
    corpo = client.get(f"/turma/{TURMA_DEMO['id']}/painel").json()
    assert corpo["turma"]["total_alunos"] == 0
    assert corpo["alertas"] == []
    assert all(h["dominam"] + h["aprendendo"] + h["travados"] == 0 for h in corpo["habilidades"])


def test_painel_turma_inexistente_404():
    assert client.get("/turma/nao-existe/painel").status_code == 404


def test_resolver_a_lacuna_tira_a_aluna_do_alerta(turma_mat10a, db):
    """Ana erra o −b, revisa a regra de sinais e acerta: o painel passa a contar 21."""
    ana = db.alunos[0]["id"]
    q = client.post("/questao", json={"aluno_id": ana, "habilidade_id": "funcao_2grau"}).json()
    salva = db.questoes[q["questao_id"]]
    errada = next(k for k, v in salva["alternativas"].items() if v["lacuna"] == "sinal_menos_b")
    erro = client.post("/responder", json={"aluno_id": ana, "questao_id": q["questao_id"], "alternativa_id": errada}).json()
    base = client.post("/questao", json={"aluno_id": ana, "habilidade_id": erro["proximo"]["habilidade_id"]}).json()
    certa = db.questoes[base["questao_id"]]["gabarito"]
    client.post("/responder", json={"aluno_id": ana, "questao_id": base["questao_id"], "alternativa_id": certa})

    alerta = client.get(f"/turma/{turma_mat10a}/painel").json()["alertas"][0]
    assert alerta["afetados"] == 21
    assert client.get(f"/aluno/{ana}").json()["lacunas_abertas"] == []


# --- professora e turmas ---

def test_professora_ve_turmas_e_alertas(turma_mat10a):
    corpo = client.get(f"/professor/{PROFESSORA['id']}").json()
    assert corpo["nome"] == "Profa. Mariana"
    assert corpo["total_alunos"] == 38
    [turma] = corpo["turmas"]
    assert turma["codigo"] == "MAT10A"
    assert turma["assunto_titulo"] == "Função do 2º grau"
    assert turma["alertas"][0]["afetados"] == 22


def test_professora_inexistente_404():
    assert client.get("/professor/nao-existe").status_code == 404


def test_criar_turma_gera_codigo_que_o_aluno_usa(db):
    r = client.post("/turmas", json={"professor_id": PROFESSORA["id"], "nome": "1º Ano C · Manhã", "ano": 1})
    assert r.status_code == 200
    codigo = r.json()["codigo"]
    assert codigo.startswith("MAT1") and len(codigo) == 6
    entrou = client.post("/entrar", json={"codigo_turma": codigo, "apelido": "Bia", "gostos": []})
    assert entrou.json()["turma_id"] == r.json()["id"]


def test_criar_turma_assunto_inexistente_422():
    r = client.post("/turmas", json={"professor_id": PROFESSORA["id"], "nome": "X", "assunto": "nada"})
    assert r.status_code == 422


# --- detalhe do aluno ---

def test_detalhe_da_ana(turma_mat10a, db):
    corpo = client.get(f"/aluno/{db.alunos[0]['id']}").json()
    assert corpo["apelido"] == "Ana"
    assert corpo["turma"]["codigo"] == "MAT10A"
    assert corpo["turma"]["professor"] == "Profa. Mariana"
    assert corpo["questoes_feitas"] == 7
    assert 0 < corpo["taxa_acerto"] < 1
    assert corpo["lacunas_abertas"] == ["sinal_menos_b"]
    assert {h["id"]: h["status"] for h in corpo["habilidades"]}["regra_sinais"] == "travado"


def test_aluno_novo_sem_respostas_aparece_aprendendo(db):
    aluno = client.post("/entrar", json={"codigo_turma": "", "apelido": "Leo", "gostos": []}).json()["aluno_id"]
    corpo = client.get(f"/aluno/{aluno}").json()
    assert corpo["turma"] is None
    assert corpo["questoes_feitas"] == 0
    assert {h["status"] for h in corpo["habilidades"]} == {"aprendendo"}


def test_aluno_inexistente_404():
    assert client.get("/aluno/nao-existe").status_code == 404


# --- pré-requisitos e assuntos ---

def test_prerequisitos_de_funcao_2grau():
    r = client.get("/prerequisitos?assunto=funcao_2grau")
    assert r.status_code == 200
    assert [h["id"] for h in r.json()] == ["potencias", "regra_sinais", "fracoes", "bhaskara"]
    assert r.json()[1]["titulo"] == "Regra de sinais"


def test_prerequisitos_de_assunto_do_catalogo():
    r = client.get("/prerequisitos?assunto=porcentagem")
    assert r.status_code == 200
    assert r.json()


def test_prerequisitos_assunto_fora_do_mapa_sem_ia_503(monkeypatch):
    # Fora do mapa revisado, a IA gera o mapa (#15); sem IA no ar, 503.
    from app.services import ia

    async def vazia(tema):
        return []

    monkeypatch.setattr(ia, "gerar_prerequisitos", vazia)
    assert client.get("/prerequisitos?assunto=astrologia").status_code == 503


def test_assuntos_do_estudo_livre_tem_questao():
    ids = [a["id"] for a in client.get("/assuntos").json()]
    assert ids[0] == "funcao_2grau"
    aluno = client.post("/entrar", json={"codigo_turma": "", "apelido": "Leo", "gostos": []}).json()["aluno_id"]
    for assunto in ids:
        assert client.post("/questao", json={"aluno_id": aluno, "habilidade_id": assunto}).status_code == 200


# --- modelos da professora ---

MODELO = {"habilidade_id": "funcao_2grau", "a": 1, "b": -5, "c": 6, "contexto_base": "Altura da bola num chute"}


def test_previa_pelo_sympy_bate_com_o_contrato():
    corpo = client.post("/modelos/previa", json=MODELO).json()
    textos = {a["lacuna"]: a["texto"] for a in corpo["alternativas"]}
    assert textos[None] == "x = 2 e x = 3"
    assert textos["sinal_menos_b"] == "x = −2 e x = −3"
    assert textos["delta_sinal"] == "x = −1 e x = 6"
    assert textos["divide_so_raiz"] == "x = 4,5 e x = 5,5"


@pytest.mark.parametrize("coef", [{"a": 0, "b": -5, "c": 6}, {"a": 1, "b": 1, "c": 6}])
def test_previa_recusa_modelo_invalido(coef):
    assert client.post("/modelos/previa", json={**MODELO, **coef}).status_code == 422


def test_modelo_publicado_vale_para_a_turma(turma_mat10a, db):
    r = client.post("/modelos", json={**MODELO, "a": 1, "b": -7, "c": 12, "turma_id": turma_mat10a})
    assert r.status_code == 200
    ana = db.alunos[0]["id"]
    q = client.post("/questao", json={"aluno_id": ana, "habilidade_id": "funcao_2grau"}).json()
    assert q["expressao"] == "x**2 - 7*x + 12"
    [atividade] = client.get(f"/aluno/{ana}").json()["atividades"]
    assert atividade["titulo"] == "Altura da bola num chute"


def test_modelo_invalido_nao_e_gravado(db):
    assert client.post("/modelos", json={**MODELO, "b": 1}).status_code == 422
    assert db.criados == []
