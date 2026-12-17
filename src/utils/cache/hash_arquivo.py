"""Hash estável do conteúdo de um arquivo."""

import hashlib
from pathlib import Path

TAMANHO_HASH = 12


def hash_arquivo(path: str | Path, tamanho: int = TAMANHO_HASH) -> str:
    """Primeiros `tamanho` caracteres do SHA-256 do conteúdo de `path`.

    Depende só dos bytes do arquivo: é o mesmo entre sessões e máquinas
    (ao contrário de `hash()` do Python).
    """
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:tamanho]
