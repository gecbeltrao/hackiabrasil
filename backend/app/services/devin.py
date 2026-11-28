"""Cliente da API v3 do Devin (REST).

Docs: https://docs.devin.ai/api-reference/v3/overview
- Auth: `Authorization: Bearer cog_...` (service user com permissão UseDevinSessions).
- O Devin roda em SESSÕES assíncronas (uma VM por sessão): cria, consulta até
  terminar e lê `structured_output`. Não existe chamada síncrona; pode levar minutos.
- Imagens vão como anexo: POST /attachments devolve uma `url`, que entra em
  `attachment_urls` ao criar a sessão.
"""

import asyncio
import logging
import time
from typing import Any

import httpx

from app import config

log = logging.getLogger(__name__)

STATUS_FINAIS = {"exit", "error", "suspended"}


class DevinErro(RuntimeError):
    pass


class DevinClient:
    def __init__(self) -> None:
        if not config.USAR_DEVIN:
            raise DevinErro("Defina DEVIN_API_KEY e DEVIN_ORG_ID em backend/.env")
        self._http = httpx.AsyncClient(
            base_url=f"{config.DEVIN_API_BASE}/v3/organizations/{config.DEVIN_ORG_ID}",
            headers={"Authorization": f"Bearer {config.DEVIN_API_KEY}"},
            timeout=60,
        )

    async def __aenter__(self) -> "DevinClient":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self._http.aclose()

    async def _req(self, metodo: str, caminho: str, **kw: Any) -> dict[str, Any]:
        for tentativa in range(3):
            r = await self._http.request(metodo, caminho, **kw)
            if r.status_code == 429:  # rate limit: espera e tenta de novo
                await asyncio.sleep(2 * (tentativa + 1))
                continue
            if r.status_code >= 400:
                raise DevinErro(f"{metodo} {caminho} -> {r.status_code}: {r.text[:300]}")
            return r.json()
        raise DevinErro(f"{metodo} {caminho}: rate limit do Devin")

    async def anexar(self, conteudo: bytes, nome: str, tipo: str = "image/jpeg") -> str:
        """Sobe um arquivo e devolve a URL para usar em `attachment_urls`."""
        dados = await self._req("POST", "/attachments", files={"file": (nome, conteudo, tipo)})
        return dados["url"]

    async def criar_sessao(
        self,
        prompt: str,
        *,
        schema: dict[str, Any] | None = None,
        anexos: list[str] | None = None,
        titulo: str | None = None,
        tags: list[str] | None = None,
    ) -> dict[str, Any]:
        corpo: dict[str, Any] = {
            "prompt": prompt,
            "devin_mode": config.DEVIN_MODE,
            "max_acu_limit": config.DEVIN_MAX_ACU,
            "tags": tags or ["adaptia"],
        }
        if titulo:
            corpo["title"] = titulo
        if anexos:
            corpo["attachment_urls"] = anexos
        if schema:
            corpo["structured_output_schema"] = schema
            corpo["structured_output_required"] = True
        return await self._req("POST", "/sessions", json=corpo)

    async def obter_sessao(self, session_id: str) -> dict[str, Any]:
        return await self._req("GET", f"/sessions/{session_id}")

    async def encerrar(self, session_id: str) -> None:
        """Encerra a sessão para parar de gastar ACU (continua visível no app do Devin)."""
        try:
            await self._req("DELETE", f"/sessions/{session_id}", params={"archive": "true"})
        except DevinErro as e:  # não derruba o fluxo por causa disso
            log.warning("não consegui encerrar a sessão %s: %s", session_id, e)

    async def aguardar_saida(self, session_id: str) -> dict[str, Any]:
        """Consulta a sessão até aparecer `structured_output` (ou dar erro/tempo)."""
        limite = time.monotonic() + config.DEVIN_TIMEOUT
        while time.monotonic() < limite:
            s = await self.obter_sessao(session_id)
            if s.get("structured_output"):
                return s["structured_output"]
            if s.get("status") in STATUS_FINAIS:
                raise DevinErro(f"sessão {session_id} terminou sem resposta ({s.get('status')}/{s.get('status_detail')})")
            await asyncio.sleep(config.DEVIN_INTERVALO)
        raise DevinErro(f"sessão {session_id} passou de {config.DEVIN_TIMEOUT}s")

    async def executar(self, prompt: str, schema: dict[str, Any], **kw: Any) -> tuple[dict[str, Any], dict[str, Any]]:
        """Cria a sessão, espera a saída estruturada e encerra. Devolve (saida, sessao)."""
        sessao = await self.criar_sessao(prompt, schema=schema, **kw)
        sid = sessao["session_id"]
        log.info("sessão Devin %s: %s", sid, sessao.get("url"))
        try:
            return await self.aguardar_saida(sid), sessao
        finally:
            await self.encerrar(sid)
