import asyncio
import json

import httpx
import pytest

from app import config
from app.services.devin import DevinClient


@pytest.fixture(autouse=True)
def credenciais(monkeypatch):
    monkeypatch.setattr(config, "DEVIN_API_KEY", "fake-test-key")
    monkeypatch.setattr(config, "DEVIN_ORG_ID", "org-test")
    monkeypatch.setattr(config, "DEVIN_API_BASE", "https://devin.invalid")
    monkeypatch.setattr(config, "DEVIN_POLL_INTERVAL", 0.01)


def test_polling_schema_e_saida():
    requests = []
    responses = [
        {"session_id": "s1", "status": "new"},
        {"status": "running", "structured_output": {"texto": "ainda parcial"}},
        {"status": "exit", "status_detail": "finished", "structured_output": {"texto": "pronto"}},
    ]
    async def handler(request):
        requests.append(request)
        return httpx.Response(200, json=responses.pop(0))
    client = DevinClient(transport=httpx.MockTransport(handler))
    schema = {"type": "object"}
    assert asyncio.run(client.gerar("prompt", schema)) == {"texto": "pronto"}
    assert [r.method for r in requests] == ["POST", "GET", "GET"]
    assert requests[0].url.path == "/v3/organizations/org-test/sessions"
    assert requests[-1].url.path.endswith("/sessions/devin-s1")
    body = json.loads(requests[0].content)
    assert body["structured_output_schema"] == schema
    assert body["structured_output_required"] is True
    assert requests[0].headers["Authorization"] == "Bearer fake-test-key"


@pytest.mark.parametrize("code", [400, 401, 429, 500, 503])
def test_http_error_none(code):
    async def handler(request):
        return httpx.Response(code, json={"detail": "erro"})
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) is None


def test_timeout_total():
    async def handler(request):
        if request.method == "POST":
            return httpx.Response(200, json={"session_id": "s1"})
        await asyncio.sleep(1)
        return httpx.Response(200, json={"status": "running"})
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {}, timeout=0.02)) is None


@pytest.mark.parametrize("session", [
    {"status": "exit"}, {"status_detail": "finished", "structured_output": {}},
    {"status": "error"}, {"status": "exit", "structured_output": "invalido"},
    {"status": "exit", "structured_output": []},
])
def test_sem_output_ou_erro(session):
    async def handler(request):
        return httpx.Response(200, json={"session_id": "s1", **session})
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) is None


def test_falha_rede():
    async def handler(request):
        raise httpx.ConnectError("sem rede", request=request)
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) is None


def test_finished_sem_exit():
    async def handler(request):
        return httpx.Response(200, json={"session_id": "s1", "status": "running", "status_detail": "finished", "structured_output": {"ok": True}})
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) == {"ok": True}


def test_sem_chave_nao_chama_rede(monkeypatch):
    monkeypatch.setattr(config, "DEVIN_API_KEY", "")
    async def handler(request):
        pytest.fail("não deve chamar rede")
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) is None


def test_get_500_e_json_invalido():
    async def handler(request):
        if request.method == "POST":
            return httpx.Response(200, json={"session_id": "s1"})
        return httpx.Response(500, json={"detail": "erro"})
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) is None
    async def invalido(request):
        return httpx.Response(200, text="não é JSON")
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(invalido)).gerar("p", {})) is None


@pytest.mark.parametrize("session", [{"status": "suspended"}, {"status": "error"}] + [{"status": "running", "status_detail": d} for d in ("waiting_for_user", "waiting_for_approval", "usage_limit_exceeded", "rate_limit_exceeded", "out_of_credits", "out_of_quota")])
def test_abandono_imediato_e_delete(session):
    calls = []
    async def handler(request):
        calls.append((request.method, request.url.path))
        if request.method == "DELETE":
            return httpx.Response(204)
        return httpx.Response(200, json={"session_id": "s1", **session})
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) is None
    assert calls == [("POST", "/v3/organizations/org-test/sessions"), ("DELETE", "/v3/organizations/org-test/sessions/devin-s1")]


@pytest.mark.parametrize("session_id", ["s1", "devin-s1"])
def test_timeout_delete_id_normalizado(session_id):
    calls = []
    async def handler(request):
        calls.append((request.method, request.url.path))
        if request.method == "POST":
            return httpx.Response(200, json={"session_id": session_id, "status": "new"})
        if request.method == "DELETE":
            return httpx.Response(204)
        await asyncio.sleep(1)
        return httpx.Response(200, json={"status": "running"})
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {}, timeout=.02)) is None
    assert calls[-1] == ("DELETE", "/v3/organizations/org-test/sessions/devin-s1")
    assert calls[1] == ("GET", "/v3/organizations/org-test/sessions/devin-s1")


def test_delete_best_effort_sem_excecao():
    async def handler(request):
        if request.method == "POST":
            return httpx.Response(200, json={"session_id": "s1", "status": "suspended"})
        raise httpx.ConnectError("sem rede", request=request)
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) is None


def test_saida_final_com_waiting_for_user_e_aceita():
    """Caso real (28/11): o Devin entrega a saída e fica em running/waiting_for_user.
    Antes a saída era descartada como abandono e tudo caía no texto pronto."""
    requests = []
    responses = [
        {"session_id": "s1", "status": "new"},
        {"status": "running", "status_detail": "working", "structured_output": {"texto": "rascunho"}},
        {"status": "running", "status_detail": "waiting_for_user", "structured_output": {"texto": "final"}},
    ]
    async def handler(request):
        requests.append(request)
        return httpx.Response(200, json=responses.pop(0))
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {"type": "object"})) == {"texto": "final"}
    assert "DELETE" not in [r.method for r in requests]


def test_waiting_for_user_sem_saida_continua_abandono():
    responses = [
        {"session_id": "s1", "status": "new"},
        {"status": "running", "status_detail": "waiting_for_user", "structured_output": None},
        {},
    ]
    async def handler(request):
        return httpx.Response(200, json=responses.pop(0))
    assert asyncio.run(DevinClient(transport=httpx.MockTransport(handler)).gerar("p", {})) is None
