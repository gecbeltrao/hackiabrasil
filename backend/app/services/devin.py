"""Cliente da API v3 do Devin (o SDK oficial é TypeScript; aqui chamamos a REST).
Docs: https://docs.devin.ai/api-reference/v3/sessions/post-organizations-sessions"""

from typing import Any

import httpx

from app import config


class DevinClient:
    def __init__(self) -> None:
        self._http = httpx.AsyncClient(
            base_url=config.DEVIN_API_BASE,
            headers={"Authorization": f"Bearer {config.DEVIN_API_KEY}"},
            timeout=30,
        )
        self._org = config.DEVIN_ORG_ID

    async def criar_sessao(self, prompt: str, schema: dict[str, Any] | None = None) -> dict[str, Any]:
        corpo: dict[str, Any] = {"prompt": prompt}
        if schema:
            corpo["structured_output_schema"] = schema
        r = await self._http.post(f"/v3/organizations/{self._org}/sessions", json=corpo)
        r.raise_for_status()
        return r.json()

    async def obter_sessao(self, session_id: str) -> dict[str, Any]:
        r = await self._http.get(f"/v3/organizations/{self._org}/sessions/{session_id}")
        r.raise_for_status()
        return r.json()

    # TODO: polling até status "exit" / status_detail "finished" e ler structured_output.
