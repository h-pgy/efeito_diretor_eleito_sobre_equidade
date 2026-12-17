"""Filtro: diretores com forma de acesso ao cargo informada."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento


class FiltroAcessoInformado(BaseFiltroTratamento):
    """Mantém linhas com `TP_TIPO_ACESSO_CARGO` preenchido.

    Sem forma de acesso não há tratamento. Em 2019, no recorte SP
    municipal, todos os diretores têm a variável preenchida e o filtro não
    tira nada; ele fica para deixar a regra explícita e para os outros anos.
    Deve rodar depois de `FiltroCargoDiretor` (nos outros cargos a
    variável é sempre vazia) e antes de `FiltroEscolaUmDiretor` (um diretor
    sem acesso informado ainda conta como segundo diretor da escola).
    """

    colunas = ("TP_TIPO_ACESSO_CARGO",)
    descricao = "Mantém diretores com forma de acesso ao cargo informada"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["TP_TIPO_ACESSO_CARGO"].notna()]
