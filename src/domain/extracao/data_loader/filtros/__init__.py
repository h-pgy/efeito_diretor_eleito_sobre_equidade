"""Filtros de linhas aplicados pelos loaders durante a leitura, bloco a bloco.

Um arquivo por filtro. Filtro novo: herde de `BaseFiltro`, defina `colunas`
e implemente `mascara`; depois exporte-o aqui.
"""

from src.domain.extracao.data_loader.filtros.base_filtro import BaseFiltro
from src.domain.extracao.data_loader.filtros.exceptions import ColunaAusenteError
from src.domain.extracao.data_loader.filtros.filtro import Filtro
from src.domain.extracao.data_loader.filtros.filtro_valores import FiltroValores

__all__ = ["BaseFiltro", "ColunaAusenteError", "Filtro", "FiltroValores"]
