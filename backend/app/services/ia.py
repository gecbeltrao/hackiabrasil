"""Onde a IA entra (ver escopo). Cada função chama o Devin (services/devin.py).
TODO: implementar prompts e fallbacks."""

from app.schemas import Prerequisito


async def gerar_prerequisitos(tema: str) -> list[Prerequisito]:
    """1. Mapa de pré-requisitos de um assunto (modo livre)."""
    raise NotImplementedError


async def contextualizar(enunciado: str, gostos: list[str]) -> str:
    """2. Reescreve o contexto do enunciado com os gostos do aluno, sem mudar números."""
    raise NotImplementedError


async def diagnosticar(resolucao: str) -> str:
    """3. Lê a resolução e identifica a lacuna."""
    raise NotImplementedError


async def explicar(prerequisito_id: str, gostos: list[str]) -> str:
    """4. Teoria curta, fórmula, exemplo e nova questão do pré-requisito."""
    raise NotImplementedError


async def escrever_alerta(lacuna: str, afetados: int, total: int) -> str:
    """5. Alerta da turma com causa e ação."""
    raise NotImplementedError
