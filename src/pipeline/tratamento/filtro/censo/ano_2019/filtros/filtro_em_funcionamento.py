"""Filtro: só escolas em funcionamento."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroEmFuncionamento(BaseFiltroTratamento):
    """Mantém `TP_SITUACAO_FUNCIONAMENTO == 1` (em atividade).

    Nas escolas paralisadas (2) e extintas (3), quase todas as variáveis da
    tabela vêm nulas (caveat 1 de `escolas.md`). Por isso este filtro vem
    antes dos que leem indicadores da escola.
    """

    colunas = ("TP_SITUACAO_FUNCIONAMENTO",)
    descricao = "Mantém só escolas em funcionamento"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["TP_SITUACAO_FUNCIONAMENTO"] == 1]
