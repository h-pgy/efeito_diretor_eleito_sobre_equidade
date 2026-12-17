"""Filtro: registros consistentes com o Censo Escolar 2019."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroConsistenteCenso(BaseFiltroTratamento):
    """Mantém alunos com `IN_SITUACAO_CENSO == 1` (caveat 4 de `ts_aluno_5ef.md`)."""

    colunas = ("IN_SITUACAO_CENSO",)
    descricao = "Mantém alunos consistentes com o Censo Escolar"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["IN_SITUACAO_CENSO"] == 1]
