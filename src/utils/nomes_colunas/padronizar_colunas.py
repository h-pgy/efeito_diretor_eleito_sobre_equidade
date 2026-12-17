"""Renomeia as colunas de um DataFrame para snake_case minúsculo."""

from collections import defaultdict
from collections.abc import Mapping

import pandas as pd

from src.utils.nomes_colunas.exceptions import ColunasDuplicadasError
from src.utils.nomes_colunas.snake_case import snake_case


def padronizar_colunas(df: pd.DataFrame, renomear: Mapping[str, str] | None = None) -> pd.DataFrame:
    """Devolve `df` com todas as colunas em snake_case minúsculo.

    `renomear` troca nomes antes do snake_case (ex.: `{"CO_ENTIDADE":
    "ID_ESCOLA"}`), para a mesma coisa ter o mesmo nome em todas as fontes.
    Nomes fora do mapa só passam pelo snake_case.

    Não altera `df`: devolve um novo DataFrame (os dados não são copiados).
    Se dois nomes virarem o mesmo (inclusive por causa de `renomear`),
    levanta `ColunasDuplicadasError` em vez de deixar colunas repetidas.

    Exemplo:
        padronizar_colunas(df).columns   # ID_ESCOLA -> id_escola, ...
        padronizar_colunas(df, {"CO_ENTIDADE": "ID_ESCOLA"})   # -> id_escola
    """
    renomear = renomear or {}
    novos = [snake_case(renomear.get(c, c)) for c in df.columns]
    originais: dict[str, list[str]] = defaultdict(list)
    for original, novo in zip(df.columns, novos):
        originais[novo].append(str(original))
    colisoes = {novo: lista for novo, lista in originais.items() if len(lista) > 1}
    if colisoes:
        raise ColunasDuplicadasError(colisoes)
    return df.set_axis(novos, axis="columns")
