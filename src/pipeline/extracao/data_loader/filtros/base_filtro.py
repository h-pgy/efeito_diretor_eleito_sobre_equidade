"""Implementação padrão do protocolo `Filtro`."""

from abc import ABC, abstractmethod
from collections.abc import Iterable

import pandas as pd

from src.pipeline.extracao.data_loader.filtros.exceptions import ColunaAusenteError


class BaseFiltro(ABC):
    """Base dos filtros: a subclasse define `colunas` e implementa `mascara`.

    O `__call__` confere se as colunas existem, valida a máscara (Series
    booleana com o mesmo índice do DataFrame; NA conta como False) e devolve
    as linhas selecionadas.

    Exemplo:
        class FiltroDiretor(BaseFiltro):
            colunas = ("TP_CARGO_GESTOR",)

            def mascara(self, df):
                return df["TP_CARGO_GESTOR"] == 1
    """

    colunas: tuple[str, ...]

    @abstractmethod
    def mascara(self, df: pd.DataFrame) -> pd.Series:
        """Series booleana: True nas linhas que ficam."""

    def validar_colunas(self, disponiveis: Iterable[str]) -> None:
        """Levanta `ColunaAusenteError` se faltar alguma coluna do filtro."""
        disponiveis = list(disponiveis)
        faltando = [c for c in self.colunas if c not in disponiveis]
        if faltando:
            raise ColunaAusenteError(faltando, disponiveis)

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validar_colunas(df.columns)
        mascara = self.mascara(df)
        nome = type(self).__name__
        if not isinstance(mascara, pd.Series):
            raise TypeError(f"{nome}.mascara deve devolver pd.Series, devolveu {type(mascara)}")
        if not pd.api.types.is_bool_dtype(mascara):
            raise TypeError(f"{nome}.mascara deve ser booleana, veio dtype {mascara.dtype}")
        if not mascara.index.equals(df.index):
            raise ValueError(f"{nome}.mascara tem índice diferente do DataFrame")
        return df.loc[mascara.fillna(False).astype(bool)]

    def __repr__(self) -> str:
        return f"{type(self).__name__}(colunas={self.colunas})"
