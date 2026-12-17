"""Dispatch do tratamento de variáveis do Censo Escolar: devolve o tratamento de cada tabela para o ano escolhido."""

from typing import Any

from src.pipeline.base import BaseDispatch
from src.pipeline.tratamento.variaveis.base import BaseTratamento
from src.pipeline.tratamento.variaveis.censo.ano_2019 import TratamentoGestorCenso2019


class CensoTratamentoDispatch(BaseDispatch[BaseTratamento]):
    """Factory dos tratamentos de variáveis do Censo Escolar.

    Para registrar um ano: criar a classe em `ano_XXXX/<tabela>.py`
    (ex.: `TratamentoGestorCenso2019(BaseTratamento)`) e acrescentar uma
    linha no registro da tabela:

        _GESTOR: dict[int, type[BaseTratamento]] = {
            2019: TratamentoGestorCenso2019,
        }
    """

    FONTE = "Censo Escolar"
    ETAPA = "tratamento"
    ANOS = (2019, 2023)

    _ESCOLAS: dict[int, type[BaseTratamento]] = {}
    _GESTOR: dict[int, type[BaseTratamento]] = {
        2019: TratamentoGestorCenso2019,
    }

    def escolas(self, **kwargs: Any) -> BaseTratamento:
        """Tratamento das variáveis das escolas (`ESCOLAS`)."""
        return self._resolve(self._ESCOLAS, "escolas", **kwargs)

    def gestor(self, **kwargs: Any) -> BaseTratamento:
        """Tratamento das variáveis do diretor (`GESTOR`)."""
        return self._resolve(self._GESTOR, "gestor", **kwargs)
