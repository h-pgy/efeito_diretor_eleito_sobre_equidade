"""Filtro: escolas com um único questionário de diretor."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroEscolaDiretorUnico(BaseFiltroTratamento):
    """Remove todas as linhas das escolas com mais de um questionário de diretor.

    No `TS_DIRETOR` o `ID_ESCOLA` não é único: duas pessoas podem ter
    respondido pela mesma escola, com respostas diferentes (caveat 1 de
    `ts_diretor.md`). Sem critério para escolher uma das linhas, a escola
    sai inteira. A contagem é feita sobre o DataFrame que chega, então a
    posição no orquestrador importa: depois de `FiltroPreencheuQuestionario`,
    um questionário vazio não conta como segundo diretor.
    """

    colunas = ("ID_ESCOLA",)
    descricao = "Remove escolas com mais de um questionário de diretor"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[~df["ID_ESCOLA"].duplicated(keep=False)]
