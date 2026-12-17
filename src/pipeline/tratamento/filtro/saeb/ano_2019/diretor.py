"""Orquestrador dos filtros do questionário do diretor do SAEB 2019 (`TS_DIRETOR`)."""

from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros import (
    FiltroEscolaDiretorUnico,
    FiltroEscolaIdentificada,
    FiltroPreencheuQuestionario,
)


class FiltrosDiretorSaeb2019(OrquestradorFiltros):
    """Filtros do questionário do diretor do SAEB 2019, na ordem de execução.

    Espera a tabela já no recorte do estudo (SP, rede municipal), que é
    aplicado na leitura pelo loader. A saída tem uma linha por escola:
    escolas com mais de um questionário saem inteiras (caveat 1 de
    `ts_diretor.md`).

    Exemplo:
        orq = SaebFiltrosDispatch(2019).diretor()
        df = orq(df_diretor)
        orq.relatorio
    """

    FILTROS = (
        FiltroEscolaIdentificada(),
        FiltroPreencheuQuestionario(),
        FiltroEscolaDiretorUnico(),
    )
