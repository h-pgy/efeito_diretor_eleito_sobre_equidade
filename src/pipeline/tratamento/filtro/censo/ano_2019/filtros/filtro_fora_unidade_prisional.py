"""Filtro: tira escolas em unidade prisional ou socioeducativa."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento

_LOCAIS = (
    "IN_LOCAL_FUNC_UNID_PRISIONAL",
    "IN_LOCAL_FUNC_PRISIONAL_SOCIO",
    "IN_LOCAL_FUNC_SOCIOEDUCATIVO",
)


class FiltroForaUnidadePrisional(BaseFiltroTratamento):
    """Remove escolas que funcionam em unidade prisional ou socioeducativa
    (ex.: Fundação Casa): qualquer um dos `IN_LOCAL_FUNC_*` acima igual a 1.

    Não exige prédio escolar: anexos em salas de outra escola, galpão ou
    "outros" são escolas regulares e ficam. Em 2019 não tira nenhuma
    municipal de SP, mas deixa o critério explícito (e vale para 2023).
    """

    colunas = _LOCAIS
    descricao = "Remove escolas em unidade prisional ou socioeducativa"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[~(df[list(_LOCAIS)] == 1).any(axis=1)]
