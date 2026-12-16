"""Utilitário para ler planilhas Excel com o caminho resolvido por `resolve_path`."""

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pandas as pd

from src.utils.paths import resolve_path


def read_excel(
    base: str | Path,
    *subdirs: str,
    filename: str,
    sheet_name: str | int = 0,
    na_values: str | Sequence[str] | dict[str, Sequence[str]] | None = None,
    keep_default_na: bool = True,
    fillna: Any = None,
    **kwargs: Any,
) -> pd.DataFrame:
    """Lê uma aba de um arquivo Excel em `base/<subdirs...>/<filename>`.

    Args:
        base: diretório base (em geral `DATA_DIR`).
        *subdirs: N subdiretórios entre a base e o arquivo.
        filename: nome do arquivo .xlsx.
        sheet_name: nome ou índice da aba (padrão: a primeira).
        na_values: valores extras que devem virar NA (ex.: ["-", "*", "."]).
        keep_default_na: se False, só `na_values` vira NA (sem os padrões do pandas).
        fillna: se informado, preenche os NAs com esse valor depois da leitura.
        **kwargs: repassados para `pd.read_excel` (usecols, dtype, skiprows, header...).

    Exemplo:
        read_excel(DATA_DIR, "censo", filename="dicionario.xlsx",
                   sheet_name="ESCOLA", na_values=["-"], skiprows=2)
    """
    caminho = resolve_path(base, *subdirs, filename=filename)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    df = pd.read_excel(
        caminho,
        sheet_name=sheet_name,
        na_values=na_values,
        keep_default_na=keep_default_na,
        engine="openpyxl",
        **kwargs,
    )
    return df if fillna is None else df.fillna(fillna)
