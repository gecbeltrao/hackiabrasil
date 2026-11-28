"""Motor matemático (SymPy). A IA nunca calcula: números e gabarito saem daqui."""

import sympy as sp

x = sp.Symbol("x")


def raizes(a: int, b: int, c: int) -> list[sp.Expr]:
    """Raízes de ax² + bx + c = 0, usadas para conferir o gabarito."""
    return sp.solve(sp.Eq(a * x**2 + b * x + c, 0), x)


def alternativas_bhaskara(a: int, b: int, c: int) -> dict[str, str | None]:
    """TODO: gabarito + uma alternativa errada por erro conhecido
    (ex.: −b com sinal trocado) -> {texto: erro_id ou None}."""
    raise NotImplementedError
