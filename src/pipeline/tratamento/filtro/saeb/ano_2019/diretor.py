"""Orquestrador dos filtros do questionário do diretor do SAEB 2019 (`TS_DIRETOR`)."""

from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros import (
    FiltroEscolaDiretorUnico,
    FiltroEscolaIdentificada,
    FiltroPreencheuQuestionario,
    FiltroSpMunicipal,
)


class FiltrosDiretorSaeb2019(OrquestradorFiltros):
    """Filtros do questionário do diretor do SAEB 2019, na ordem de execução.

    Começa pelo recorte do estudo (SP, rede municipal). Ele costuma já vir
    da leitura (`FiltroValores` no loader); aqui é redundante de propósito,
    para a saída não depender de como a tabela foi lida. A saída tem uma linha por escola:
    escolas com mais de um questionário saem inteiras (caveat 1 de
    `ts_diretor.md`).

    Exemplo:
        orq = SaebFiltrosDispatch(2019).diretor()
        df = orq(df_diretor)
        orq.relatorio
    """

    UNIDADE = "questionários"
    CHAVE_ESCOLA = "ID_ESCOLA"
    FILTROS = (
        FiltroSpMunicipal(),
        FiltroEscolaIdentificada(),
        FiltroPreencheuQuestionario(),
        FiltroEscolaDiretorUnico(),
    )
