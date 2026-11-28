"""Foto da resolução: envio, consulta e prompt do Devin (sem chave = modo mock, sem banco = memória)."""

import time

import pytest
from fastapi.testclient import TestClient

from app import config
from app.services import ocr
from main import app

client = TestClient(app)

# JPEG mínimo válido o bastante para o upload (o mock não lê a imagem)
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 64 + b"\xff\xd9"


@pytest.fixture(autouse=True)
def _sem_devin_e_sem_banco(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "USAR_DEVIN", False)
    monkeypatch.setattr(config, "DATABASE_URL", "")
    monkeypatch.setattr(config, "FOTOS_DIR", tmp_path)
    monkeypatch.setattr(ocr.asyncio, "sleep", _sem_espera)


async def _sem_espera(_s):
    return None


def _enviar(**extra):
    dados = {"aluno_id": "a1", "questao_id": "q1", **extra}
    return client.post("/resolucao/foto", data=dados, files={"foto": ("caderno.jpg", JPEG, "image/jpeg")})


def test_rotas_existem():
    paths = app.openapi()["paths"]
    assert "post" in paths["/resolucao/foto"]
    assert "get" in paths["/resolucao/{analise_id}"]


def test_envio_devolve_processando_na_hora():
    r = _enviar()
    assert r.status_code == 200
    assert r.json()["status"] == "processando"
    assert r.json()["analise_id"]


def test_consulta_traz_passos_e_erro():
    analise_id = _enviar().json()["analise_id"]
    corpo = {}
    for _ in range(20):  # a tarefa de fundo roda depois da resposta
        corpo = client.get(f"/resolucao/{analise_id}").json()
        if corpo["status"] != "processando":
            break
        time.sleep(0.05)
    assert corpo["status"] == "pronta"
    assert corpo["fonte"] == "mock"
    assert any(not p["correto"] for p in corpo["passos"])
    assert corpo["erro"]["lacuna"] == "sinal_menos_b"


def test_foto_salva_no_disco(tmp_path):
    _enviar()
    assert list(tmp_path.glob("*.jpg"))


def test_rejeita_arquivo_que_nao_e_imagem():
    r = client.post("/resolucao/foto", data={"aluno_id": "a1", "questao_id": "q1"},
                    files={"foto": ("x.pdf", b"%PDF", "application/pdf")})
    assert r.status_code == 415


def test_rejeita_foto_vazia():
    r = client.post("/resolucao/foto", data={"aluno_id": "a1", "questao_id": "q1"},
                    files={"foto": ("x.jpg", b"", "image/jpeg")})
    assert r.status_code == 422


def test_analise_inexistente_404():
    assert client.get("/resolucao/nao-existe").status_code == 404


def test_prompt_tem_gabarito_do_sympy_e_as_lacunas():
    p = ocr.montar_prompt(ocr.QUESTAO_DEMO)
    assert "2" in p and "3" in p
    for lacuna in ocr.LACUNAS:
        assert lacuna in p


def test_schema_exige_campos_da_tela():
    assert set(ocr.SCHEMA["required"]) == {"legivel", "passos", "erro"}


def test_responder_aceita_analise_id():
    r = client.post("/responder", json={"aluno_id": "a1", "questao_id": "q1", "alternativa_id": "B", "analise_id": "x"})
    assert r.status_code == 200


def test_rejeita_texto_disfarcado_de_jpeg():
    r = client.post("/resolucao/foto", data={"aluno_id": "a1", "questao_id": "q1"},
                    files={"foto": ("x.jpg", b"nao sou imagem", "image/jpeg")})
    assert r.status_code == 415


def test_png_salvo_com_extensao_png(tmp_path):
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    r = client.post("/resolucao/foto", data={"aluno_id": "a1", "questao_id": "q1"},
                    files={"foto": ("x.png", png, "image/png")})
    assert r.status_code == 200
    assert list(tmp_path.glob("*.png"))


def test_foto_acima_do_limite_413(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "FOTO_MAX_BYTES", 10)
    assert _enviar().status_code == 413
    assert list(tmp_path.iterdir()) == []


def test_falha_ao_gravar_no_banco_nao_deixa_foto_orfa(monkeypatch, tmp_path):
    from app.routers import resolucao

    class RepoQuebrado:
        def criar(self, *a):
            raise RuntimeError("banco caiu")

    monkeypatch.setattr(resolucao, "repo", lambda: RepoQuebrado())
    with pytest.raises(RuntimeError):
        _enviar()
    assert list(tmp_path.iterdir()) == []
