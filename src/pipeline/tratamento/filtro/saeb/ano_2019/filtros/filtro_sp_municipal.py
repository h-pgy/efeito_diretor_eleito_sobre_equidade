"""Filtro: recorte do estudo no SAEB (SP, rede municipal)."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroSpMunicipal(BaseFiltroTratamento):
    """Mantém `ID_UF == 35` (SP) e `ID_DEPENDENCIA_ADM == 3` (municipal).

    Costuma ser redundante com o `FiltroValores` da leitura, mas fica no
    orquestrador para que a saída esteja no recorte do estudo mesmo se a
    tabela for lida inteira. Nas escolas mascaradas, UF e dependência
    continuam válidas (caveat 3 de `ts_diretor.md`), então o filtro pode
    rodar antes de `FiltroEscolaIdentificada`.
    """

    colunas = ("ID_UF", "ID_DEPENDENCIA_ADM")
    descricao = "Mantém o recorte do estudo: SP, rede municipal"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[(df["ID_UF"] == 35) & (df["ID_DEPENDENCIA_ADM"] == 3)]
