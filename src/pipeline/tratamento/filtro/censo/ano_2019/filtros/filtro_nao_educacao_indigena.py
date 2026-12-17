"""Filtro: tira escolas de educação escolar indígena."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroNaoEducacaoIndigena(BaseFiltroTratamento):
    """Mantém `IN_EDUCACAO_INDIGENA == 0`.

    Escola indígena tem currículo e gestão próprios. Em 2019 tira 4
    municipais de SP ativas, nenhuma no SAEB. Supõe escolas ativas (nas
    outras, o indicador vem nulo e a escola sairia).
    """

    colunas = ("IN_EDUCACAO_INDIGENA",)
    descricao = "Remove escolas de educação escolar indígena"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["IN_EDUCACAO_INDIGENA"] == 0]
