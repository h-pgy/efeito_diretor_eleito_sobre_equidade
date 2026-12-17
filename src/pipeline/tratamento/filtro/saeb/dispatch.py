"""Dispatch dos filtros do SAEB: devolve o orquestrador de cada tabela para o ano escolhido."""

from typing import Any

from src.pipeline.base import BaseDispatch
from src.pipeline.tratamento.filtro.base import OrquestradorFiltros
from src.pipeline.tratamento.filtro.saeb.ano_2019 import (
    FiltrosAlunosSaeb2019,
    FiltrosDiretorSaeb2019,
)


class SaebFiltrosDispatch(BaseDispatch[OrquestradorFiltros]):
    """Factory dos orquestradores de filtros do SAEB.

    Para registrar uma tabela: criar o orquestrador em `ano_XXXX/<tabela>.py`
    (ex.: `Filtros<Tabela>Saeb2019(OrquestradorFiltros)`), um registro
    `{ano: classe}` aqui e um método com o nome da tabela:

        _ALUNOS: dict[int, type[OrquestradorFiltros]] = {
            2019: FiltrosAlunosSaeb2019,
        }

        def alunos(self, **kwargs) -> OrquestradorFiltros:
            return self._resolve(self._ALUNOS, "alunos", **kwargs)
    """

    FONTE = "SAEB"
    ETAPA = "filtros"
    ANOS = (2019, 2023)

    _ALUNOS: dict[int, type[OrquestradorFiltros]] = {
        2019: FiltrosAlunosSaeb2019,
    }
    _DIRETOR: dict[int, type[OrquestradorFiltros]] = {
        2019: FiltrosDiretorSaeb2019,
    }

    def alunos(self, **kwargs: Any) -> OrquestradorFiltros:
        """Orquestrador dos filtros dos alunos (`TS_ALUNO_5EF`)."""
        return self._resolve(self._ALUNOS, "alunos", **kwargs)

    def diretor(self, **kwargs: Any) -> OrquestradorFiltros:
        """Orquestrador dos filtros do questionário do diretor (`TS_DIRETOR`)."""
        return self._resolve(self._DIRETOR, "diretor", **kwargs)
