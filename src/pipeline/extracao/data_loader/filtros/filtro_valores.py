"""Filtro por lista de valores aceitos em cada coluna."""

from collections.abc import Iterable, Mapping
from typing import Any

import pandas as pd

from src.pipeline.extracao.data_loader.filtros.base_filtro import BaseFiltro


class FiltroValores(BaseFiltro):
    """Mantém as linhas em que cada coluna está entre os valores aceitos (E lógico).

    Args:
        valores: `{coluna: valores aceitos}`, ex.: `{"CO_UF": [35], "TP_DEPENDENCIA": [3]}`.

    Exemplo:
        CensoDispatch(2019).matricula(filtro=FiltroValores({"CO_UF": [35]}))()
    """

    def __init__(self, valores: Mapping[str, Iterable[Any]]):
        if not valores:
            raise ValueError("FiltroValores precisa de pelo menos uma coluna.")
        self.valores: dict[str, list[Any]] = {}
        for col, vals in valores.items():
            if not isinstance(col, str):
                raise TypeError(f"Nome de coluna deve ser str, veio {col!r}")
            if isinstance(vals, (str, bytes)) or not isinstance(vals, Iterable):
                raise TypeError(
                    f"Valores de '{col}' devem ser uma coleção (ex.: [35]), veio {vals!r}"
                )
            lista = list(vals)
            if not lista:
                raise ValueError(f"Lista de valores de '{col}' está vazia.")
            self.valores[col] = lista
        self.colunas = tuple(self.valores)

    def mascara(self, df: pd.DataFrame) -> pd.Series:
        mascara = pd.Series(True, index=df.index)
        for col, vals in self.valores.items():
            mascara &= df[col].isin(vals)
        return mascara

    def __repr__(self) -> str:
        return f"FiltroValores({self.valores})"
