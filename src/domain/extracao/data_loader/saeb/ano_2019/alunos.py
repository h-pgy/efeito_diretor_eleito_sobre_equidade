"""Loader da tabela de alunos do 5º ano do SAEB 2019 (TS_ALUNO_5EF.csv)."""

from typing import Any

import pandas as pd

from src.domain.extracao.data_loader.base import BaseLoader
from src.utils.data_read import read_csv
from src.utils.paths import Fonte, dados_path

ARQUIVO = "TS_ALUNO_5EF.csv"


class AlunosSaeb2019(BaseLoader):
    """Lê os microdados de alunos do 5º ano do SAEB 2019, sem filtrar nada.

    O arquivo de 2019 é separado por vírgula, e "." marca resposta ausente
    no questionário. Por isso "." vira NA na leitura.

    Args:
        **read_kwargs: repassados para `read_csv` (ex.: `usecols`, `nrows`,
            `dtype`). O arquivo inteiro tem ~870 MB, então em geral vale
            passar `usecols`.
    """

    def __init__(self, **read_kwargs: Any):
        super().__init__(dados_path(Fonte.SAEB, 2019, ARQUIVO))
        self.read_kwargs = read_kwargs

    def extract(self) -> pd.DataFrame:
        return read_csv(
            self.path.parent,
            filename=self.path.name,
            sep=",",
            na_values=["."],
            **self.read_kwargs,
        )
