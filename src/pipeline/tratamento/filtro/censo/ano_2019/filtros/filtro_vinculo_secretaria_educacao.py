"""Filtro: só escolas vinculadas apenas à Secretaria de Educação."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento

_OUTROS_VINCULOS = (
    "IN_VINCULO_SEGURANCA_PUBLICA",
    "IN_VINCULO_SECRETARIA_SAUDE",
    "IN_VINCULO_OUTRO_ORGAO",
)


class FiltroVinculoSecretariaEducacao(BaseFiltroTratamento):
    """Mantém `IN_VINCULO_SECRETARIA_EDUCACAO == 1` sem vínculo com outro órgão.

    Tira escolas ligadas à segurança pública (militares), à saúde ou a outro
    órgão, que têm gestão própria. Em 2019 tira 2 municipais de SP ativas,
    nenhuma no SAEB.
    """

    colunas = ("IN_VINCULO_SECRETARIA_EDUCACAO", *_OUTROS_VINCULOS)
    descricao = "Mantém só escolas vinculadas apenas à Secretaria de Educação"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        outro_vinculo = (df[list(_OUTROS_VINCULOS)] == 1).any(axis=1)
        return df[(df["IN_VINCULO_SECRETARIA_EDUCACAO"] == 1) & ~outro_vinculo]
