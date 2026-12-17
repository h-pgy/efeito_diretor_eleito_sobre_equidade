"""Loader base para os microdados em CSV (SAEB, Censo)."""

from collections.abc import Iterator
from typing import Any, ClassVar

import pandas as pd

from src.domain.extracao.data_loader.base import CHUNKSIZE_PADRAO, BaseLoader
from src.domain.extracao.data_loader.filtros import Filtro
from src.utils.data_read import iter_csv, read_csv
from src.utils.paths import Fonte, dados_path


class CsvLoader(BaseLoader):
    """Loader de um CSV da pasta `DADOS` de uma fonte/ano.

    A subclasse só declara os atributos de classe: `FONTE`, `ANO`, `ARQUIVO`,
    `SEP` e, se preciso, `NA_VALUES`. Leitura, blocos e filtro vêm prontos.
    """

    FONTE: ClassVar[Fonte]
    ANO: ClassVar[int]
    ARQUIVO: ClassVar[str]
    SEP: ClassVar[str] = ";"
    NA_VALUES: ClassVar[tuple[str, ...] | None] = None

    def __init__(
        self,
        filtro: Filtro | None = None,
        chunksize: int = CHUNKSIZE_PADRAO,
        **read_kwargs: Any,
    ):
        super().__init__(
            dados_path(self.FONTE, self.ANO, self.arquivo),
            filtro=filtro,
            chunksize=chunksize,
            **read_kwargs,
        )

    @property
    def arquivo(self) -> str:
        """Nome do CSV. Sobrescreva se depender de parâmetros (ex.: região)."""
        return self.ARQUIVO

    def _opcoes(self) -> dict[str, Any]:
        return {
            "filename": self.path.name,
            "sep": self.SEP,
            "na_values": self.NA_VALUES,
        }

    def _colunas(self) -> list[str]:
        return list(read_csv(self.path.parent, nrows=0, **self._opcoes()).columns)

    def _ler(self, **kwargs: Any) -> pd.DataFrame:
        return read_csv(self.path.parent, **self._opcoes(), **kwargs)

    def _iter_blocos(self, chunksize: int, **kwargs: Any) -> Iterator[pd.DataFrame]:
        return iter_csv(self.path.parent, chunksize=chunksize, **self._opcoes(), **kwargs)
