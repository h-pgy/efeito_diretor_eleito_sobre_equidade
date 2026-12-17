"""Filtro: escolas com um único diretor no Censo."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroEscolaUmDiretor(BaseFiltroTratamento):
    """Remove todas as linhas das escolas com mais de um diretor.

    Algumas escolas declaram dois diretores, muitas vezes com formas de
    acesso diferentes, o que deixa o tratamento ambíguo (caveat 2 de
    `gestor.md`). A escola sai inteira, como no `TS_DIRETOR` do SAEB
    (`FiltroEscolaDiretorUnico`). A contagem é feita sobre o DataFrame que
    chega: tem que rodar depois de `FiltroCargoDiretor`, senão um gestor de
    outro cargo conta como segundo diretor.
    """

    colunas = ("CO_ENTIDADE",)
    descricao = "Remove escolas com mais de um diretor"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[~df["CO_ENTIDADE"].duplicated(keep=False)]
