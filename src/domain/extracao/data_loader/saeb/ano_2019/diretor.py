"""Loader do questionário do diretor do SAEB 2019 (TS_DIRETOR.csv)."""

from typing import Any

import pandas as pd

from src.domain.extracao.data_loader.base import BaseLoader
from src.utils.data_read import read_csv
from src.utils.paths import Fonte, dados_path

ARQUIVO = "TS_DIRETOR.csv"


class DiretorSaeb2019(BaseLoader):
    """Lê os microdados do questionário do diretor do SAEB 2019, sem filtrar nada.

    Uma linha por escola (chave `ID_ESCOLA`). O arquivo é separado por
    vírgula e, diferente do de alunos, marca resposta ausente com campo
    vazio (não com "."), que o pandas já lê como NA.

    Args:
        **read_kwargs: repassados para `read_csv` (ex.: `usecols`, `nrows`,
            `dtype`).
    """

    def __init__(self, **read_kwargs: Any):
        super().__init__(dados_path(Fonte.SAEB, 2019, ARQUIVO))
        self.read_kwargs = read_kwargs

    def extract(self) -> pd.DataFrame:
        return read_csv(
            self.path.parent,
            filename=self.path.name,
            sep=",",
            **self.read_kwargs,
        )
