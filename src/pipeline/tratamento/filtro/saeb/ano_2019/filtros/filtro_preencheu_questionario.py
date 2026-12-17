"""Filtro: questionários preenchidos (alunos ou diretor)."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroPreencheuQuestionario(BaseFiltroTratamento):
    """Mantém linhas com `IN_PREENCHIMENTO_QUESTIONARIO == 1`.

    Serve a `TS_ALUNO_5EF` e a `TS_DIRETOR`, que têm a mesma flag.

    - Alunos: é redundante com `FiltroItensInse` (quem tem 8 itens válidos
      preencheu o questionário), mas fica antes dele para o relatório separar
      quem não respondeu nada de quem respondeu pouco (caveat 5 de
      `ts_aluno_5ef.md`).
    - Diretor: a flag bate com as respostas; com 0, todas as `TX_RESP_*`
      estão vazias (caveat 5 de `ts_diretor.md`).
    """

    colunas = ("IN_PREENCHIMENTO_QUESTIONARIO",)
    descricao = "Mantém questionários preenchidos (parcial ou totalmente)"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["IN_PREENCHIMENTO_QUESTIONARIO"] == 1]
