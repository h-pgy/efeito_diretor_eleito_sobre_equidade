"""Filtros aplicados pelos loaders durante a leitura.

Filtros de linhas (`Filtro`, `BaseFiltro`, `FiltroValores`) rodam bloco a
bloco; `FiltroColunas` só restringe as colunas lidas.

Um arquivo por filtro. Filtro novo: herde de `BaseFiltro`, defina `colunas`
e implemente `mascara`; depois exporte-o aqui.
"""

from src.pipeline.extracao.data_loader.filtros.base_filtro import BaseFiltro
from src.pipeline.extracao.data_loader.filtros.exceptions import ColunaAusenteError
from src.pipeline.extracao.data_loader.filtros.filtro import Filtro
from src.pipeline.extracao.data_loader.filtros.filtro_colunas import FiltroColunas
from src.pipeline.extracao.data_loader.filtros.filtro_valores import FiltroValores

__all__ = ["BaseFiltro", "ColunaAusenteError", "Filtro", "FiltroColunas", "FiltroValores"]
