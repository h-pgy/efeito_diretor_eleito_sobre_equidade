"""Filtro: só escolas que oferecem anos iniciais do fundamental em classe comum."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroOfereceAnosIniciais(BaseFiltroTratamento):
    """Mantém `IN_COMUM_FUND_AI == 1`.

    O estudo é do 5º ano, então a escola precisa oferecer os anos iniciais
    do fundamental em classes comuns do ensino regular. Entre as municipais
    de SP ativas em 2019, só 5.457 de 12.939 oferecem.
    """

    colunas = ("IN_COMUM_FUND_AI",)
    descricao = "Mantém só escolas com anos iniciais do fundamental em classe comum"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["IN_COMUM_FUND_AI"] == 1]
