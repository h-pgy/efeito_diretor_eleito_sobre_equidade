"""Filtro: linhas de escolas com código real (não mascarado)."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroEscolaIdentificada(BaseFiltroTratamento):
    """Remove linhas de escolas com código mascarado (começa com "6").

    Esses códigos são fictícios e não existem no Censo, de onde vem o
    tratamento. Serve a `TS_ALUNO_5EF` e a `TS_DIRETOR` (caveat 3 de
    `ts_aluno_5ef.md` e de `ts_diretor.md`).
    """

    colunas = ("ID_ESCOLA",)
    descricao = "Remove escolas com código mascarado (começa com 6)"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        mascarada = df["ID_ESCOLA"].astype("string").str.startswith("6")
        return df[~mascarada.fillna(True)]
