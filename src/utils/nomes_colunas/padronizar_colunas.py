"""Renomeia as colunas de um DataFrame para snake_case minúsculo."""

from collections import defaultdict

import pandas as pd

from src.utils.nomes_colunas.exceptions import ColunasDuplicadasError
from src.utils.nomes_colunas.snake_case import snake_case


def padronizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    """Devolve `df` com todas as colunas em snake_case minúsculo.

    Não altera `df`: devolve um novo DataFrame (os dados não são copiados).
    Se dois nomes virarem o mesmo, levanta `ColunasDuplicadasError` em vez
    de deixar colunas repetidas.

    Exemplo:
        padronizar_colunas(df).columns   # ID_ESCOLA -> id_escola, ...
    """
    novos = [snake_case(c) for c in df.columns]
    originais: dict[str, list[str]] = defaultdict(list)
    for original, novo in zip(df.columns, novos):
        originais[novo].append(str(original))
    colisoes = {novo: lista for novo, lista in originais.items() if len(lista) > 1}
    if colisoes:
        raise ColunasDuplicadasError(colisoes)
    return df.set_axis(novos, axis="columns")
