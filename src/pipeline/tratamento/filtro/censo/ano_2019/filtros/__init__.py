"""Filtros de linhas das tabelas do Censo Escolar 2019, um por arquivo."""

from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_acesso_informado import (
    FiltroAcessoInformado,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_cargo_diretor import (
    FiltroCargoDiretor,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_escola_um_diretor import (
    FiltroEscolaUmDiretor,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_sp_municipal import (
    FiltroSpMunicipal,
)

__all__ = [
    "FiltroAcessoInformado",
    "FiltroCargoDiretor",
    "FiltroEscolaUmDiretor",
    "FiltroSpMunicipal",
]
