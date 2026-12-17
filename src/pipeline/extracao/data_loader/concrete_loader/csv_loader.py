"""Loader base para os microdados em CSV (SAEB, Censo)."""

from pathlib import Path
from typing import Any, ClassVar

from src.pipeline.extracao.data_loader.base import CHUNKSIZE_PADRAO, BaseLoader
from src.pipeline.extracao.data_loader.filtros import Filtro, FiltroColunas
from src.utils.data_read import iter_csv
from src.utils.data_write import escrever_parquet_em_blocos
from src.utils.paths import Fonte, cache_path, dados_path


class CsvLoader(BaseLoader):
    """Loader de um CSV da pasta `DADOS` de uma fonte/ano.

    A subclasse só declara os atributos de classe: `FONTE`, `ANO`, `ARQUIVO`,
    `SEP` e, se preciso, `NA_VALUES` e `COLUNAS`. Cache, leitura, blocos e
    filtros vêm prontos.

    `COLUNAS` são as colunas lidas por padrão (vira um `FiltroColunas`). Fica
    num `colunas.py` do ano, fora do arquivo do loader, para que mudar a lista
    não mude o hash do cache. `filtro_colunas=` troca a lista numa chamada, e
    `todas_colunas=True` lê todas (útil para explorar a tabela).

    As opções do CSV (`SEP`, `NA_VALUES`, encoding) só valem na criação do
    cache. Depois, a leitura é sempre do Parquet em `data/cache/<ano>/<fonte>/`.
    """

    FONTE: ClassVar[Fonte]
    ANO: ClassVar[int]
    ARQUIVO: ClassVar[str]
    SEP: ClassVar[str] = ";"
    NA_VALUES: ClassVar[tuple[str, ...] | None] = None
    COLUNAS: ClassVar[tuple[str, ...] | None] = None

    def __init__(
        self,
        filtro: Filtro | None = None,
        filtro_colunas: FiltroColunas | None = None,
        todas_colunas: bool = False,
        chunksize: int = CHUNKSIZE_PADRAO,
        **read_kwargs: Any,
    ):
        if todas_colunas and filtro_colunas is not None:
            raise ValueError("Use `filtro_colunas` ou `todas_colunas=True`, não os dois.")
        if filtro_colunas is None and not todas_colunas and self.COLUNAS is not None:
            filtro_colunas = FiltroColunas(self.COLUNAS)
        super().__init__(
            dados_path(self.FONTE, self.ANO, self.arquivo),
            filtro=filtro,
            filtro_colunas=filtro_colunas,
            chunksize=chunksize,
            **read_kwargs,
        )

    @property
    def arquivo(self) -> str:
        """Nome do CSV. Sobrescreva se depender de parâmetros (ex.: região)."""
        return self.ARQUIVO

    def _pasta_cache(self) -> Path:
        return cache_path(self.FONTE, self.ANO)

    def _criar_cache(self, destino: Path) -> None:
        blocos = iter_csv(
            self.path.parent,
            filename=self.path.name,
            chunksize=self.chunksize,
            sep=self.SEP,
            na_values=self.NA_VALUES,
        )
        escrever_parquet_em_blocos(blocos, destino)
