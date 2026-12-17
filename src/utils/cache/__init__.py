"""Cache em arquivo: `com_cache` cria uma vez e depois só abre.

`limpar_cache` apaga o cache de `data/cache` (todo, por fonte ou por ano).
"""

from src.utils.cache.arquivo_existente import arquivo_existente
from src.utils.cache.com_cache import com_cache
from src.utils.cache.hash_arquivo import hash_arquivo
from src.utils.cache.limpar_cache import limpar_cache

__all__ = ["arquivo_existente", "com_cache", "hash_arquivo", "limpar_cache"]
