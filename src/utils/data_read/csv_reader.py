"""Utilitário para ler arquivos CSV com o caminho resolvido por `resolve_path`."""

from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import pandas as pd

from src.utils.paths import resolve_path


def read_csv(
    base: str | Path,
    *subdirs: str,
    filename: str,
    sep: str = ";",
    encoding: str = "latin-1",
    na_values: str | Sequence[str] | dict[str, Sequence[str]] | None = None,
    keep_default_na: bool = True,
    fillna: Any = None,
    **kwargs: Any,
) -> pd.DataFrame:
    """Lê um CSV em `base/<subdirs...>/<filename>`.

    Os padrões (`sep=";"`, `encoding="latin-1"`) seguem os microdados do INEP.

    Args:
        base: diretório base (em geral `DATA_DIR`).
        *subdirs: N subdiretórios entre a base e o arquivo.
        filename: nome do arquivo .csv.
        sep: separador de colunas.
        encoding: encoding do arquivo (ex.: "latin-1", "utf-8").
        na_values: valores extras que devem virar NA (ex.: ["-", "*", "."]).
        keep_default_na: se False, só `na_values` vira NA (sem os padrões do pandas).
        fillna: se informado, preenche os NAs com esse valor depois da leitura.
        **kwargs: repassados para `pd.read_csv` (usecols, dtype, nrows, decimal...).

    Exemplo:
        read_csv(DATA_DIR, "saeb", "2019", filename="TS_ALUNO_5EF.csv",
                 usecols=["ID_ALUNO", "PROFICIENCIA_MT_SAEB"], na_values=["."])
    """
    caminho = resolve_path(base, *subdirs, filename=filename)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    df = pd.read_csv(
        caminho,
        sep=sep,
        encoding=encoding,
        na_values=na_values,
        keep_default_na=keep_default_na,
        low_memory=False,
        **kwargs,
    )
    return df if fillna is None else df.fillna(fillna)


def iter_csv(
    base: str | Path,
    *subdirs: str,
    filename: str,
    chunksize: int,
    sep: str = ";",
    encoding: str = "latin-1",
    na_values: str | Sequence[str] | dict[str, Sequence[str]] | None = None,
    keep_default_na: bool = True,
    fillna: Any = None,
    **kwargs: Any,
) -> Iterator[pd.DataFrame]:
    """Lê um CSV em blocos de `chunksize` linhas, com os mesmos padrões de `read_csv`.

    Útil para arquivos que não convém carregar inteiros: filtre cada bloco e
    concatene só o que interessa.
    """
    caminho = resolve_path(base, *subdirs, filename=filename)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    with pd.read_csv(
        caminho,
        sep=sep,
        encoding=encoding,
        na_values=na_values,
        keep_default_na=keep_default_na,
        low_memory=False,
        chunksize=chunksize,
        **kwargs,
    ) as leitor:
        for bloco in leitor:
            yield bloco if fillna is None else bloco.fillna(fillna)
