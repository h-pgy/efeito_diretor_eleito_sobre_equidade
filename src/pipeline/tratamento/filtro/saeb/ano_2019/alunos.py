"""Orquestrador dos filtros dos alunos do SAEB 2019 (`TS_ALUNO_5EF`)."""

from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros import (
    FiltroConsistenteCenso,
    FiltroEscolaIdentificada,
    FiltroFezProvaMT,
    FiltroItensInse,
    FiltroPreencheuQuestionario,
    FiltroSpMunicipal,
)


class FiltrosAlunosSaeb2019(OrquestradorFiltros):
    """Filtros dos alunos do 5º ano do SAEB 2019, na ordem de execução.

    Começa pelo recorte do estudo (SP, rede municipal). Ele costuma já vir
    da leitura (`FiltroValores` no loader); aqui é redundante de propósito,
    para a saída não depender de como a tabela foi lida. A elegibilidade da escola (regular,
    ativa etc.) vem dos filtros do Censo, no merge.

    Exemplo:
        orq = SaebFiltrosDispatch(2019).alunos()
        df = orq(df_alunos)
        orq.relatorio
    """

    UNIDADE = "alunos"
    CHAVE_ESCOLA = "ID_ESCOLA"
    FILTROS = (
        FiltroSpMunicipal(),
        FiltroFezProvaMT(),
        FiltroConsistenteCenso(),
        FiltroEscolaIdentificada(),
        FiltroPreencheuQuestionario(),
        FiltroItensInse(minimo=8),
    )
