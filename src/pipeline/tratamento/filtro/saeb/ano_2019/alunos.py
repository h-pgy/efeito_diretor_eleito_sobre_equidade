"""Orquestrador dos filtros dos alunos do SAEB 2019 (`TS_ALUNO_5EF`)."""

from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros import (
    FiltroConsistenteCenso,
    FiltroEscolaIdentificada,
    FiltroFezProvaMT,
    FiltroItensInse,
    FiltroPreencheuQuestionario,
)


class FiltrosAlunosSaeb2019(OrquestradorFiltros):
    """Filtros dos alunos do 5º ano do SAEB 2019, na ordem de execução.

    Espera a tabela já no recorte do estudo (SP, rede municipal), que é
    aplicado na leitura pelo loader. A elegibilidade da escola (regular,
    ativa etc.) vem dos filtros do Censo, no merge.

    Exemplo:
        orq = SaebFiltrosDispatch(2019).alunos()
        df = orq(df_alunos)
        orq.relatorio
    """

    FILTROS = (
        FiltroFezProvaMT(),
        FiltroConsistenteCenso(),
        FiltroEscolaIdentificada(),
        FiltroPreencheuQuestionario(),
        FiltroItensInse(minimo=8),
    )
