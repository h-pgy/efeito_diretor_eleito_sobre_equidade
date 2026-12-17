"""Cache em arquivo: cria uma vez, depois só abre."""

import time
from collections.abc import Callable
from pathlib import Path

from src.utils.cache.arquivo_existente import arquivo_existente


def com_cache[T](
    path: str | Path,
    criar: Callable[[Path], None],
    abrir: Callable[[Path], T],
) -> T:
    """Abre o arquivo de cache em `path`, criando-o antes se ainda não existir.

    O resultado sempre vem de `abrir`, inclusive na primeira vez: assim a
    primeira leitura e as seguintes passam pelo mesmo caminho e devolvem o
    mesmo resultado.

    A criação é atômica: `criar` grava num `.tmp` que só é renomeado para
    `path` no fim. Se `criar` falhar no meio, não fica cache corrompido.

    Args:
        path: arquivo de cache.
        criar: grava o arquivo no caminho que recebe.
        abrir: lê o arquivo no caminho que recebe e devolve o resultado.
    """
    path = Path(path)
    if arquivo_existente(path) is None:
        print(f"[cache] criando {path.name} ...")
        inicio = time.perf_counter()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        try:
            criar(tmp)
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
        print(f"[cache] criado {path} ({time.perf_counter() - inicio:.1f}s)")
    else:
        print(f"[cache] lendo do cache {path.name}")
    return abrir(path)
