"""Confere se um arquivo já existe."""

from pathlib import Path


def arquivo_existente(path: str | Path) -> Path | None:
    """Devolve o `Path` do arquivo se ele existir, senão `None`."""
    path = Path(path)
    return path if path.is_file() else None
