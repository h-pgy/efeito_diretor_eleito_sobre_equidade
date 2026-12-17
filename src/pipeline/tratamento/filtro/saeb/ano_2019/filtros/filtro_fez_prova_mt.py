"""Filtro: alunos que fizeram a prova de Matemática e têm proficiência."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroFezProvaMT(BaseFiltroTratamento):
    """Mantém quem esteve presente, preencheu a prova de MT e tem proficiência.

    As três flags não coincidem: no recorte SP municipal há 265 alunos com
    `IN_PROFICIENCIA_MT == 1` e `IN_PREENCHIMENTO_MT == 0`. Exigir as três
    tira esses registros incoerentes (caveat 2 de `ts_aluno_5ef.md`).
    """

    colunas = ("IN_PRESENCA_MT", "IN_PREENCHIMENTO_MT", "IN_PROFICIENCIA_MT")
    descricao = "Mantém alunos presentes, com prova de MT preenchida e proficiência calculada"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[(df[list(self.colunas)] == 1).all(axis=1)]
