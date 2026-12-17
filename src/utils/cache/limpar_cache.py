"""Apaga arquivos de cache em `data/cache`."""

from pathlib import Path

from src.config import CACHE_DIR
from src.utils.paths import Fonte


def limpar_cache(fonte: Fonte | str | None = None, ano: int | None = None) -> list[Path]:
    """Apaga o cache, todo ou só de uma fonte e/ou ano. Devolve os arquivos apagados.

    Exemplos:
        limpar_cache()                   # tudo
        limpar_cache(Fonte.SAEB, 2019)   # só SAEB 2019
        limpar_cache(ano=2019)           # todas as fontes de 2019
    """
    padrao_ano = str(ano) if ano is not None else "*"
    padrao_fonte = Fonte(fonte).value if fonte is not None else "*"
    apagados = [p for p in CACHE_DIR.glob(f"{padrao_ano}/{padrao_fonte}/*") if p.is_file()]
    for p in apagados:
        p.unlink()
        print(f"[cache] apagado {p.relative_to(CACHE_DIR)}")
    print(f"[cache] {len(apagados)} arquivo(s) apagado(s)")
    return apagados
