"""Orquestrador dos filtros dos gestores do Censo Escolar 2019 (`GESTOR`)."""

from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros import (
    FiltroAcessoClassificavel,
    FiltroAcessoInformado,
    FiltroCargoDiretor,
    FiltroEscolaUmDiretor,
    FiltroSpMunicipal,
)


class FiltrosGestorCenso2019(OrquestradorFiltros):
    """Filtros dos gestores do Censo Escolar 2019, na ordem de execução.

    Começa pelo recorte do estudo (SP, rede municipal). Ele costuma já vir
    da leitura (`FiltroValores` no loader); aqui é redundante de propósito,
    para a saída não depender de como a tabela foi lida. A saída tem uma linha por
    escola (`CO_ENTIDADE` único), pronta para o merge `m:1` com os alunos:
    escolas com mais de um diretor saem inteiras (caveat 2 de `gestor.md`).
    Por último saem os diretores com acesso "Outro", que não cabe em
    indicado, concursado ou eleito (caveat 4 de `gestor.md`).

    Exemplo:
        orq = CensoFiltrosDispatch(2019).gestor()
        df = orq(df_gestor)
        orq.relatorio
    """

    UNIDADE = "gestores"
    CHAVE_ESCOLA = "CO_ENTIDADE"
    FILTROS = (
        FiltroSpMunicipal(),
        FiltroCargoDiretor(),
        FiltroAcessoInformado(),
        FiltroEscolaUmDiretor(),
        FiltroAcessoClassificavel(),
    )
