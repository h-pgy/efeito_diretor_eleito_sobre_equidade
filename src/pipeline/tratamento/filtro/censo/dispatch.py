"""Dispatch dos filtros do Censo Escolar: devolve o orquestrador de cada tabela para o ano escolhido."""

from typing import Any

from src.pipeline.base import BaseDispatch
from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.censo.ano_2019 import (
    FiltrosEscolasCenso2019,
    FiltrosGestorCenso2019,
    FiltrosMatriculaCenso2019,
)


class CensoFiltrosDispatch(BaseDispatch[OrquestradorFiltros]):
    """Factory dos orquestradores de filtros do Censo Escolar.

    Para registrar uma tabela: criar o orquestrador em `ano_XXXX/<tabela>.py`
    (ex.: `Filtros<Tabela>Censo2019(OrquestradorFiltros)`), um registro
    `{ano: classe}` aqui e um método com o nome da tabela:

        _ESCOLAS: dict[int, type[OrquestradorFiltros]] = {
            2019: FiltrosEscolasCenso2019,
        }

        def escolas(self, **kwargs) -> OrquestradorFiltros:
            return self._resolve(self._ESCOLAS, "escolas", **kwargs)
    """

    FONTE = "Censo Escolar"
    ETAPA = "filtros"
    ANOS = (2019, 2023)

    _ESCOLAS: dict[int, type[OrquestradorFiltros]] = {
        2019: FiltrosEscolasCenso2019,
    }
    _GESTOR: dict[int, type[OrquestradorFiltros]] = {
        2019: FiltrosGestorCenso2019,
    }
    _MATRICULA: dict[int, type[OrquestradorFiltros]] = {
        2019: FiltrosMatriculaCenso2019,
    }

    def escolas(self, **kwargs: Any) -> OrquestradorFiltros:
        """Orquestrador dos filtros das escolas (`ESCOLAS`)."""
        return self._resolve(self._ESCOLAS, "escolas", **kwargs)

    def gestor(self, **kwargs: Any) -> OrquestradorFiltros:
        """Orquestrador dos filtros dos gestores (`GESTOR`)."""
        return self._resolve(self._GESTOR, "gestor", **kwargs)

    def matricula(self, **kwargs: Any) -> OrquestradorFiltros:
        """Orquestrador dos filtros das matrículas (`MATRICULA_<REGIAO>`)."""
        return self._resolve(self._MATRICULA, "matricula", **kwargs)
