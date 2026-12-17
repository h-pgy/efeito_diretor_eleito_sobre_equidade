"""Filtro: só escolas fora de área de localização diferenciada."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroForaLocalizacaoDiferenciada(BaseFiltroTratamento):
    """Mantém `TP_LOCALIZACAO_DIFERENCIADA == 0`.

    Tira escolas em assentamento (1), terra indígena (2) e comunidade
    remanescente de quilombo (3): contextos muito específicos, que não são
    comparáveis com o resto da rede. Em 2019 tira 12 escolas do SAEB (11 em
    assentamento, 1 em quilombo; 272 alunos). Ver caveat 4 de `escolas.md`.
    """

    colunas = ("TP_LOCALIZACAO_DIFERENCIADA",)
    descricao = "Mantém só escolas fora de assentamento, terra indígena e quilombo"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["TP_LOCALIZACAO_DIFERENCIADA"] == 0]
