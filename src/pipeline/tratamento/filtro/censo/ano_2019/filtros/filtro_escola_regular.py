"""Filtro: só escolas que oferecem ensino regular."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroEscolaRegular(BaseFiltroTratamento):
    """Mantém `IN_REGULAR == 1`.

    Redundante com `FiltroOfereceAnosIniciais` (anos iniciais em classe comum
    já é ensino regular), mas fica para que o critério "escola regular" do
    desenho do estudo esteja explícito no código.
    """

    colunas = ("IN_REGULAR",)
    descricao = "Mantém só escolas de ensino regular"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["IN_REGULAR"] == 1]
