"""Filtro: só gestores no cargo de diretor."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroCargoDiretor(BaseFiltroTratamento):
    """Mantém `TP_CARGO_GESTOR == 1` (diretor).

    A forma de acesso ao cargo, de onde sai o tratamento, só existe para
    diretores; nos outros cargos de gestão (`== 2`) ela é "não aplicável"
    (caveat 1 de `gestor.md`).
    """

    colunas = ("TP_CARGO_GESTOR",)
    descricao = "Mantém só gestores no cargo de diretor"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["TP_CARGO_GESTOR"] == 1]
