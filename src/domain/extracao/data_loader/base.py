"""Protocolo comum a todos os loaders de dados brutos."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class BaseLoader(ABC):
    """Contrato de um loader: recebe um path, extrai os dados e devolve um DataFrame.

    Cada fonte/ano/tabela (ex.: SAEB 2019 alunos, Censo 2023 escolas) é uma
    subclasse em `loaders/` que implementa `extract`.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)

    @abstractmethod
    def extract(self) -> pd.DataFrame:
        """Lê o arquivo em `self.path` e devolve os dados brutos."""

    def __call__(self, df: pd.DataFrame | None = None) -> pd.DataFrame:
        # Primeira etapa do pipeline: ignora `df` e só extrai.
        if not self.path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {self.path}")
        return self.extract()
