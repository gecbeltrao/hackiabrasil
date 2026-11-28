"""Devin REST v3, somente async/httpx; falhas de integração retornam None.

https://docs.devin.ai/api-reference/v3/sessions/post-organizations-sessions
https://docs.devin.ai/api-reference/v3/sessions/get-organizations-session
"""
import asyncio
import logging
from typing import Any
from urllib.parse import quote

import httpx

from app import config

logger = logging.getLogger(__name__)


class DevinClient:
    def __init__(self, *, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._transport = transport

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any] | None:
        if not config.DEVIN_API_KEY or not config.DEVIN_ORG_ID:
            return None
        try:
            async with httpx.AsyncClient(
                base_url=config.DEVIN_API_BASE,
                headers={"Authorization": f"Bearer {config.DEVIN_API_KEY}"},
                timeout=config.DEVIN_HTTP_TIMEOUT, transport=self._transport,
            ) as http:
                response = await http.request(method, path, **kwargs)
                response.raise_for_status()
                if response.status_code == 204:
                    return {}
                data = response.json()
                return data if isinstance(data, dict) else None
        except Exception:
            # Não registrar prompt, credenciais, resposta nem perfil do aluno.
            logger.warning("Falha na comunicação com Devin; usando fallback")
            return None

    def _path(self) -> str:
        return f"/v3/organizations/{quote(config.DEVIN_ORG_ID, safe='')}/sessions"

    async def criar_sessao(self, prompt: str, schema: dict[str, Any] | None = None) -> dict[str, Any] | None:
        return await self._request("POST", self._path(), json={
            "prompt": prompt, "structured_output_schema": schema or {},
            "structured_output_required": True, "max_acu_limit": config.DEVIN_MAX_ACU,
            "memory_enabled": False, "repos": [],
        })

    def _session_path(self, session_id: str) -> str:
        devin_id = session_id if session_id.startswith("devin-") else "devin-" + session_id
        return self._path() + "/" + quote(devin_id, safe="")

    async def obter_sessao(self, session_id: str) -> dict[str, Any] | None:
        return await self._request("GET", self._session_path(session_id))

    async def terminar_sessao(self, session_id: str) -> None:
        try:
            await asyncio.wait_for(self._request("DELETE", self._session_path(session_id)), timeout=3)
        except Exception:
            pass

    @staticmethod
    def _abandonar(session: dict[str, Any]) -> bool:
        detalhe = session.get("status_detail") or ""
        return session.get("status") in ("error", "suspended") or detalhe in ("waiting_for_user", "waiting_for_approval") or isinstance(detalhe, str) and (detalhe.endswith("_limit_exceeded") or detalhe.startswith("out_of_"))

    async def gerar(self, prompt: str, schema: dict[str, Any], *, timeout: float | None = None) -> dict[str, Any] | None:
        """Timeout total inclui POST, GETs e pausas. Cancelamento externo propaga.

        Nenhuma exceção comum de rede/payload/configuração alcança o chamador.
        Abandono tenta DELETE remoto por até 3s além do timeout de geração.
        """
        started = asyncio.get_running_loop().time()
        try:
            return await asyncio.wait_for(self._poll(prompt, schema), timeout=config.DEVIN_TIMEOUT if timeout is None else timeout)
        except Exception:
            return None
        finally:
            logger.info("Devin duração=%.3fs", asyncio.get_running_loop().time() - started)

    async def _poll(self, prompt: str, schema: dict[str, Any]) -> dict[str, Any] | None:
        session_id = None
        sucesso = False
        try:
            session = await self.criar_sessao(prompt, schema)
            if not session or not isinstance(session.get("session_id"), str) or not session["session_id"]:
                return None
            session_id = session["session_id"]
            primeira_consulta = True
            while True:
                # Turno encerrado com saída: o Devin entregou a resposta final e ficou esperando
                # o usuário. Precisa vir antes de _abandonar, que trata waiting_for_user como abandono.
                output = session.get("structured_output")
                if session.get("status_detail") == "waiting_for_user" and isinstance(output, dict) and output:
                    sucesso = True
                    return output
                if self._abandonar(session):
                    return None
                if session.get("status") == "exit" or session.get("status_detail") == "finished":
                    output = session.get("structured_output")
                    sucesso = isinstance(output, dict) and bool(output)
                    return output if sucesso else None
                if not primeira_consulta:
                    await asyncio.sleep(max(0.01, config.DEVIN_POLL_INTERVAL))
                primeira_consulta = False
                session = await self.obter_sessao(session_id)
                if session is None:
                    return None
        finally:
            if session_id and not sucesso:
                await self.terminar_sessao(session_id)


async def gerar_estruturado(prompt: str, schema: dict[str, Any]) -> dict[str, Any] | None:
    return await DevinClient().gerar(prompt, schema)
