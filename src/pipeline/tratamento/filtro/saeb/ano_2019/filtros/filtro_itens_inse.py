"""Filtro: alunos com respostas válidas suficientes nos itens do INSE."""

import pandas as pd

from src.pipeline.extracao.data_loader.saeb.ano_2019.colunas import (
    ITENS_INSE,
    ITENS_INSE_NAO_SEI,
)
from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento

# "*" marca resposta inválida no questionário (não é categoria de resposta).
INVALIDO = "*"
NAO_SEI = "F"


class FiltroItensInse(BaseFiltroTratamento):
    """Mantém alunos com pelo menos `minimo` respostas válidas nos 15 itens do INSE.

    Critério do INEP para o aluno entrar no INSE 2019 (nota técnica): no
    mínimo 8 respostas válidas entre os 15 itens. Não é válida a resposta
    ausente (NA), a inválida ("*") e, na escolaridade da mãe e do pai, o
    "Não sei" ("F"). Só os itens do INSE contam; o resto do questionário não.

    Args:
        minimo: número mínimo de itens válidos (padrão 8, o do INEP).
    """

    colunas = ITENS_INSE
    descricao = "Mantém alunos com ao menos 8 respostas válidas nos 15 itens do INSE"

    def __init__(self, minimo: int = 8):
        if not 1 <= minimo <= len(ITENS_INSE):
            raise ValueError(f"minimo deve estar entre 1 e {len(ITENS_INSE)}, veio {minimo}")
        self.minimo = minimo
        if minimo != 8:
            self.descricao = f"Mantém alunos com ao menos {minimo} respostas válidas nos 15 itens do INSE"

    def validos_por_aluno(self, df: pd.DataFrame) -> pd.Series:
        """Número de respostas válidas nos itens do INSE, por aluno."""
        itens = df[list(ITENS_INSE)]
        validos = itens.notna() & (itens != INVALIDO)
        nao_sei = list(ITENS_INSE_NAO_SEI)
        validos[nao_sei] &= itens[nao_sei] != NAO_SEI
        return validos.sum(axis=1)

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[self.validos_por_aluno(df) >= self.minimo]
