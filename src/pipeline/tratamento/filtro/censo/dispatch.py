"""Dispatch dos filtros do Censo Escolar: devolve o orquestrador de cada tabela para o ano escolhido."""

from src.pipeline.base import BaseDispatch
from src.pipeline.tratamento.filtro.base import OrquestradorFiltros


class CensoFiltrosDispatch(BaseDispatch[OrquestradorFiltros]):
    """Factory dos orquestradores de filtros do Censo Escolar.

    Para registrar uma tabela: criar o orquestrador em `ano_XXXX/<tabela>.py`
    (ex.: `Filtros<Tabela>Censo2019(OrquestradorFiltros)`), um registro
    `{ano: classe}` aqui e um método com o nome da tabela:

        _ALUNOS: dict[int, type[OrquestradorFiltros]] = {
            2019: FiltrosAlunosCenso2019,
        }

        def alunos(self, **kwargs) -> OrquestradorFiltros:
            return self._resolve(self._ALUNOS, "alunos", **kwargs)
    """

    FONTE = "Censo Escolar"
    ETAPA = "filtros"
    ANOS = (2019, 2023)
