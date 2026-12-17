"""Protocolo que todo filtro de linhas dos loaders segue."""

from typing import Protocol, runtime_checkable

import pandas as pd


@runtime_checkable
class Filtro(Protocol):
    """Protocolo de um filtro de linhas.

    Qualquer objeto com `colunas` e `__call__(df) -> df` serve. Para criar um
    filtro novo, o caminho padrão é herdar de `BaseFiltro`.

    Attributes:
        colunas: colunas que o filtro lê. O loader as inclui na leitura mesmo
            que não estejam em `usecols` e confere se existem no arquivo.
    """

    colunas: tuple[str, ...]

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        """Devolve só as linhas de `df` que passam no filtro."""
        ...
