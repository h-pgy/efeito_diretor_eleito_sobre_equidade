"""Orquestrador que aplica uma sequência ordenada de filtros (padrão command)."""

from collections.abc import Sequence

import pandas as pd

from src.pipeline.tratamento.filtro.base.base_filtro_tratamento import BaseFiltroTratamento
from src.pipeline.tratamento.filtro.exceptions import FiltroInvalidoError

COLUNAS_RELATORIO = ("ordem", "filtro", "descricao", "linhas_antes", "linhas_depois", "removidas")


class OrquestradorFiltros:
    """Aplica os filtros registrados, na ordem em que foram registrados.

    Cada tabela de cada fonte e ano tem uma subclasse que registra os seus
    filtros em `FILTROS`. A ordem da tupla é a ordem de execução: cada
    filtro recebe a saída do anterior. Também dá para passar a lista no
    construtor, para testar uma sequência sem criar subclasse.

    Depois de chamado, `relatorio` traz um DataFrame com as linhas antes e
    depois de cada filtro (o fluxo da amostra).

    Exemplo:
        class FiltrosAlunosSaeb2019(OrquestradorFiltros):
            FILTROS = (
                FiltroPresentes(),
                FiltroComProficiencia(),
            )

        df_filtrado = FiltrosAlunosSaeb2019()(df_alunos)
        FiltrosAlunosSaeb2019().relatorio
    """

    FILTROS: tuple[BaseFiltroTratamento, ...] = ()

    def __init__(self, filtros: Sequence[BaseFiltroTratamento] | None = None):
        self.filtros = tuple(self.FILTROS if filtros is None else filtros)
        for f in self.filtros:
            if not isinstance(f, BaseFiltroTratamento):
                raise FiltroInvalidoError(
                    f"{type(self).__name__}: {f!r} não é BaseFiltroTratamento"
                )
        self._relatorio = pd.DataFrame(columns=list(COLUNAS_RELATORIO))

    @property
    def relatorio(self) -> pd.DataFrame:
        """Linhas antes e depois de cada filtro na última chamada."""
        return self._relatorio.copy()

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        registros = []
        for ordem, filtro in enumerate(self.filtros, start=1):
            antes = len(df)
            df = filtro(df)
            registros.append(
                (ordem, type(filtro).__name__, filtro.descricao, antes, len(df), antes - len(df))
            )
        self._relatorio = pd.DataFrame(registros, columns=list(COLUNAS_RELATORIO))
        return df

    def __repr__(self) -> str:
        nomes = ", ".join(type(f).__name__ for f in self.filtros)
        return f"{type(self).__name__}([{nomes}])"
