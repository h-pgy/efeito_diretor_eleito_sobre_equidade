"""Filtros de linhas da etapa de tratamento, por fonte e ano.

Cada tabela de cada fonte e ano tem um orquestrador (subclasse de
`OrquestradorFiltros`) que aplica, em ordem, os filtros registrados nele.
O dispatch da fonte devolve o orquestrador do ano escolhido.
"""

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento, OrquestradorFiltros
from src.pipeline.tratamento.filtro.censo import CensoFiltrosDispatch
from src.pipeline.tratamento.filtro.exceptions import FiltroInvalidoError
from src.pipeline.tratamento.filtro.saeb import SaebFiltrosDispatch

__all__ = [
    "BaseFiltroTratamento",
    "CensoFiltrosDispatch",
    "FiltroInvalidoError",
    "OrquestradorFiltros",
    "SaebFiltrosDispatch",
]
