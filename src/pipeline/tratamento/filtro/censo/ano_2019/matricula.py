"""Orquestrador dos filtros das matrículas do Censo Escolar 2019 (`MATRICULA_<REGIAO>`)."""

from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros import (
    FiltroMatriculaEscolarizacao,
    FiltroSpMunicipal,
)


class FiltrosMatriculaCenso2019(OrquestradorFiltros):
    """Filtros das matrículas do Censo Escolar 2019, na ordem de execução.

    Começa pelo recorte do estudo (SP, rede municipal), redundante de
    propósito: o arquivo é grande e deve ser lido já com o `FiltroValores`
    do recorte (caveat 1 de `matricula_sudeste.md`). Depois ficam só as
    matrículas de escolarização. A saída alimenta a agregação por escola
    (`CensoTratamentoDispatch(2019).matricula()`): total de alunos e média
    de alunos por turma de 5º ano.

    Exemplo:
        loader = CensoDispatch(2019).matricula(filtro=FiltroValores({"CO_UF": [35], "TP_DEPENDENCIA": [3]}))
        orq = CensoFiltrosDispatch(2019).matricula()
        df = orq(loader())
        orq.relatorio
    """

    UNIDADE = "matrículas"
    CHAVE_ESCOLA = "CO_ENTIDADE"
    FILTROS = (
        FiltroSpMunicipal(),
        FiltroMatriculaEscolarizacao(),
    )
