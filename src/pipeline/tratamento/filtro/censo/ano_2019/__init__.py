"""Orquestradores de filtros do Censo Escolar 2019."""

from src.pipeline.tratamento.filtro.censo.ano_2019.escolas import FiltrosEscolasCenso2019
from src.pipeline.tratamento.filtro.censo.ano_2019.gestor import FiltrosGestorCenso2019
from src.pipeline.tratamento.filtro.censo.ano_2019.matricula import FiltrosMatriculaCenso2019

__all__ = ["FiltrosEscolasCenso2019", "FiltrosGestorCenso2019", "FiltrosMatriculaCenso2019"]
