"""Utilitário para ler arquivos Parquet, inteiros ou em blocos.

As duas leituras convertem para pandas do mesmo jeito (`to_pandas` do
pyarrow), então devolvem os mesmos dtypes.
"""

from collections.abc import Iterator, Sequence
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


def colunas_parquet(path: str | Path) -> list[str]:
    """Nomes das colunas, lidos só do schema (sem ler os dados)."""
    return list(pq.read_schema(path).names)


def _iter_lotes(
    arquivo: pq.ParquetFile,
    chunksize: int,
    columns: Sequence[str] | None,
    nrows: int | None,
) -> Iterator[pa.RecordBatch]:
    restantes = nrows
    for lote in arquivo.iter_batches(batch_size=chunksize, columns=columns):
        if restantes is not None:
            if restantes <= 0:
                return
            lote = lote.slice(0, restantes)
            restantes -= lote.num_rows
        yield lote


def iter_parquet(
    path: str | Path,
    chunksize: int,
    columns: Sequence[str] | None = None,
    nrows: int | None = None,
) -> Iterator[pd.DataFrame]:
    """Lê o Parquet em blocos de até `chunksize` linhas, parando em `nrows`."""
    for lote in _iter_lotes(pq.ParquetFile(path), chunksize, columns, nrows):
        yield lote.to_pandas()


def read_parquet(
    path: str | Path,
    columns: Sequence[str] | None = None,
    nrows: int | None = None,
) -> pd.DataFrame:
    """Lê o Parquet inteiro (ou só as primeiras `nrows` linhas)."""
    if nrows is None:
        return pq.read_table(path, columns=columns).to_pandas()
    arquivo = pq.ParquetFile(path)
    schema = arquivo.schema_arrow
    if columns is not None:
        schema = pa.schema([schema.field(c) for c in columns])
    lotes = list(_iter_lotes(arquivo, max(nrows, 1), columns, nrows))
    return pa.Table.from_batches(lotes, schema=schema).to_pandas()
