"""Filtro: alunos que preencheram o questionário."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroPreencheuQuestionario(BaseFiltroTratamento):
    """Mantém alunos com `IN_PREENCHIMENTO_QUESTIONARIO == 1`.

    É redundante com `FiltroItensInse` (quem tem 8 itens válidos preencheu
    o questionário), mas fica antes dele para o relatório separar quem não
    respondeu nada de quem respondeu pouco (caveat 5 de `ts_aluno_5ef.md`).
    """

    colunas = ("IN_PREENCHIMENTO_QUESTIONARIO",)
    descricao = "Mantém alunos que preencheram o questionário (parcial ou totalmente)"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["IN_PREENCHIMENTO_QUESTIONARIO"] == 1]
