"""Cadastro com e-mail: o aluno (opcional) e a professora (obrigatório) entram de novo pelo /login."""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _entrar(**extra):
    return client.post("/entrar", json={"codigo_turma": "MAT10A", "apelido": "Leo", "gostos": ["skate"], **extra})


def test_aluno_com_email_entra_de_novo_pelo_login():
    aluno = _entrar(login="Leo@Escola.com").json()["aluno_id"]
    conta = client.post("/login", json={"login": "leo@escola.com"}).json()
    assert (conta["perfil"], conta["id"], conta["nome"]) == ("aluno", aluno, "Leo")


def test_aluno_sem_email_continua_funcionando():
    assert _entrar().status_code == 200


def test_email_invalido_422():
    assert _entrar(login="nao-e-email").status_code == 422


def test_email_repetido_409():
    assert _entrar(login="leo@escola.com").status_code == 200
    r = _entrar(login="LEO@escola.com")
    assert r.status_code == 409
    assert "Entrar" in r.json()["detail"]


def test_email_da_professora_nao_serve_para_aluno():
    assert _entrar(login="mariana@adaptia.demo").status_code == 409


def test_professora_cria_conta_e_entra():
    r = client.post("/professores", json={"nome": "Profa. Júlia", "login": "julia@escola.com", "escola": "E.E. Centro"})
    assert r.status_code == 201
    assert r.json()["perfil"] == "professor"
    conta = client.post("/login", json={"login": "julia@escola.com"}).json()
    assert (conta["perfil"], conta["id"]) == ("professor", r.json()["id"])
    painel = client.get(f"/professor/{conta['id']}")
    assert painel.status_code == 200


def test_professora_email_repetido_409():
    assert client.post("/professores", json={"nome": "X", "login": "mariana@adaptia.demo"}).status_code == 409


def test_professora_sem_nome_422():
    assert client.post("/professores", json={"nome": "", "login": "x@y.com"}).status_code == 422
