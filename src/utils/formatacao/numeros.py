"""Números no padrão brasileiro: ponto no milhar, vírgula no decimal."""


def fmt_int(n: int) -> str:
    """Inteiro com ponto no milhar: `369166` -> `"369.166"`."""
    return f"{n:,}".replace(",", ".")


def fmt_pct(parte: float, todo: float, casas: int = 2) -> str:
    """Percentual de `parte` em `todo`, com vírgula: `(1, 3)` -> `"33,33%"`.

    Com `todo == 0` devolve `"0,00%"` (nada a perder de uma tabela vazia).
    """
    valor = 100 * parte / todo if todo else 0.0
    return f"{valor:.{casas}f}%".replace(".", ",")
