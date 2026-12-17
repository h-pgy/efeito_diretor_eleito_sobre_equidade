"""Filtro: recorte do estudo no Censo Escolar (SP, rede municipal)."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroSpMunicipal(BaseFiltroTratamento):
    """Mantém `CO_UF == 35` (SP) e `TP_DEPENDENCIA == 3` (municipal).

    Costuma ser redundante com o `FiltroValores` da leitura, mas fica no
    orquestrador para que a saída esteja no recorte do estudo mesmo se a
    tabela for lida inteira. Vale para toda tabela do Censo que traga as
    duas colunas.
    """

    colunas = ("CO_UF", "TP_DEPENDENCIA")
    descricao = "Mantém o recorte do estudo: SP, rede municipal"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[(df["CO_UF"] == 35) & (df["TP_DEPENDENCIA"] == 3)]
