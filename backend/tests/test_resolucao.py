"""Foto da resolução: envio, consulta e prompt do Devin.
Sem chave do Devin = modo mock; banco trocado por um repositório em memória.
O SQL de verdade fica em test_resolucao_postgres.py (só com TEST_DATABASE_URL)."""

import time
import uuid

import pytest
from fastapi.testclient import TestClient

from app.routers import resolucao
from app.services import ocr
from main import app

client = TestClient(app)

# Começo de JPEG válido (assinatura FF D8 FF); o mock não lê a imagem.
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 64 + b"\xff\xd9"


class RepoMemoria:
    def __init__(self):
        self.d: dict[str, dict] = {}

    def criar(self, aluno_id, questao_id, foto_path):
        i = str(uuid.uuid4())
        self.d[i] = {"id": i, "status": "processando", "resultado": None, "mensagem": None, "devin_url": None}
        return i

    def concluir(self, analise_id, resultado, devin_url):
        self.d[analise_id].update(status="pronta", resultado=resultado, devin_url=devin_url)

    def falhar(self, analise_id, mensagem):
        self.d[analise_id].update(status="erro", mensagem=mensagem)

    def obter(self, analise_id):
        return self.d.get(analise_id)


async def _sem_espera(_s):
    return None


@pytest.fixture(autouse=True)
def ambiente(monkeypatch, tmp_path):
    mem = RepoMemoria()
    monkeypatch.setattr(resolucao, "repo", lambda: mem)
    monkeypatch.setattr(resolucao, "FOTOS_DIR", tmp_path)
    monkeypatch.setattr(ocr, "devin_configurado", lambda: False)
    monkeypatch.setattr(ocr.asyncio, "sleep", _sem_espera)
    return mem


def _enviar(conteudo=JPEG, tipo="image/jpeg", nome="caderno.jpg"):
    return client.post("/resolucao/foto", data={"aluno_id": "a1", "questao_id": "q1"}, files={"foto": (nome, conteudo, tipo)})


def test_rotas_existem():
    paths = app.openapi()["paths"]
    assert "post" in paths["/resolucao/foto"]
    assert "get" in paths["/resolucao/{analise_id}"]


def test_envio_devolve_processando_na_hora():
    r = _enviar()
    assert r.status_code == 200
    assert r.json()["status"] == "processando"
    assert r.json()["fonte"] == "mock"


def test_consulta_traz_passos_e_erro():
    analise_id = _enviar().json()["analise_id"]
    corpo = {}
    for _ in range(20):  # a tarefa de fundo roda depois da resposta
        corpo = client.get(f"/resolucao/{analise_id}").json()
        if corpo["status"] != "processando":
            break
        time.sleep(0.05)
    assert corpo["status"] == "pronta"
    assert any(not p["correto"] for p in corpo["passos"])
    assert corpo["erro"] == {"passo": 4, "descricao": corpo["erro"]["descricao"], "lacuna": "sinal_menos_b"}


def test_foto_salva_com_extensao_certa(tmp_path):
    _enviar()
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    assert _enviar(png, "image/png", "x.png").status_code == 200
    assert len(list(tmp_path.glob("*.jpg"))) == 1
    assert len(list(tmp_path.glob("*.png"))) == 1


def test_rejeita_tipo_que_nao_e_imagem():
    assert _enviar(b"%PDF", "application/pdf", "x.pdf").status_code == 415


def test_rejeita_texto_disfarcado_de_jpeg():
    assert _enviar(b"nao sou imagem").status_code == 415


def test_rejeita_foto_vazia():
    assert _enviar(b"").status_code == 422


def test_foto_acima_do_limite_413(monkeypatch, tmp_path):
    monkeypatch.setattr(resolucao, "FOTO_MAX_BYTES", 10)
    assert _enviar().status_code == 413
    assert list(tmp_path.iterdir()) == []


def test_falha_no_banco_nao_deixa_foto_orfa(monkeypatch, tmp_path):
    class Quebrado:
        def criar(self, *a):
            raise RuntimeError("banco caiu")

    monkeypatch.setattr(resolucao, "repo", lambda: Quebrado())
    with pytest.raises(RuntimeError):
        _enviar()
    assert list(tmp_path.iterdir()) == []


def test_erro_do_devin_vira_status_erro(monkeypatch):
    async def quebra(*a, **k):
        raise ocr.DevinErro("HTTP 403")

    monkeypatch.setattr(ocr, "analisar_foto", quebra)
    analise_id = _enviar().json()["analise_id"]
    corpo = client.get(f"/resolucao/{analise_id}").json()
    assert corpo["status"] == "erro"
    assert "DevinErro" in corpo["mensagem"]


def test_analise_inexistente_404():
    assert client.get("/resolucao/nao-existe").status_code == 404


def test_prompt_tem_gabarito_do_sympy_e_as_lacunas():
    p = ocr.montar_prompt(ocr.QUESTAO_DEMO)
    assert "raízes = 2, 3" in p
    for lacuna in ocr.LACUNAS:
        assert lacuna in p


def test_schema_exige_campos_da_tela():
    assert set(ocr.SCHEMA["required"]) == {"legivel", "passos", "erro"}


def test_responder_aceita_analise_id_da_foto(db):
    """O app manda analise_id no /responder quando o aluno enviou foto: não pode virar 422."""
    aluno = client.post("/entrar", json={"codigo_turma": "MAT10A", "apelido": "Ana", "gostos": ["futebol"]}).json()["aluno_id"]
    q = client.post("/questao", json={"aluno_id": aluno, "habilidade_id": "funcao_2grau"}).json()
    r = client.post("/responder", json={"aluno_id": aluno, "questao_id": q["questao_id"], "alternativa_id": "A",
                                        "analise_id": str(uuid.uuid4())})
    assert r.status_code == 200
