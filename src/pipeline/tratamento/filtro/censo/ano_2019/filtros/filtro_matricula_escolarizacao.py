"""Filtro: só matrículas de escolarização."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento

# TP_TIPO_ATENDIMENTO_TURMA no dicionário do Censo 2019: 1 exclusivo
# escolarização, 2 atividade complementar e escolarização, 3 atividade
# complementar, 4 AEE.
ATENDIMENTOS_ESCOLARIZACAO: frozenset[int] = frozenset({1, 2})


class FiltroMatriculaEscolarizacao(BaseFiltroTratamento):
    """Mantém `TP_TIPO_ATENDIMENTO_TURMA` 1 ou 2 (turmas de escolarização).

    Atividade complementar (3) e AEE (4) são matrículas a mais de um aluno
    que já tem a de escolarização (caveat 2 de `matricula_sudeste.md`).
    Contá-las inflaria o total de alunos da escola, e as turmas delas não
    são turmas de aula.
    """

    colunas = ("TP_TIPO_ATENDIMENTO_TURMA",)
    descricao = "Mantém só matrículas de escolarização (tira atividade complementar e AEE)"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["TP_TIPO_ATENDIMENTO_TURMA"].isin(ATENDIMENTOS_ESCOLARIZACAO)]
