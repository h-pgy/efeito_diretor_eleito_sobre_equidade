"""Orquestrador dos filtros das escolas do Censo Escolar 2019 (`ESCOLAS`)."""

from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros import (
    FiltroEmFuncionamento,
    FiltroEscolaRegular,
    FiltroForaLocalizacaoDiferenciada,
    FiltroForaUnidadePrisional,
    FiltroNaoEducacaoIndigena,
    FiltroOfereceAnosIniciais,
    FiltroSpMunicipal,
    FiltroVinculoSecretariaEducacao,
)


class FiltrosEscolasCenso2019(OrquestradorFiltros):
    """Filtros das escolas do Censo Escolar 2019, na ordem de execução.

    Começa pelo recorte do estudo (SP, rede municipal), redundante de
    propósito. `FiltroEmFuncionamento` vem logo depois: nas escolas que não
    estão ativas os indicadores seguintes vêm nulos (caveat 1 de
    `escolas.md`). A saída é a lista de escolas elegíveis, uma linha por
    `CO_ENTIDADE`, que no merge funciona como filtro dos alunos do SAEB.

    Exemplo:
        orq = CensoFiltrosDispatch(2019).escolas()
        df = orq(df_escolas)
        orq.relatorio
    """

    UNIDADE = "escolas"
    # cada linha já é uma escola: sem CHAVE_ESCOLA
    FILTROS = (
        FiltroSpMunicipal(),
        FiltroEmFuncionamento(),
        FiltroEscolaRegular(),
        FiltroOfereceAnosIniciais(),
        FiltroVinculoSecretariaEducacao(),
        FiltroForaLocalizacaoDiferenciada(),
        FiltroNaoEducacaoIndigena(),
        FiltroForaUnidadePrisional(),
    )
