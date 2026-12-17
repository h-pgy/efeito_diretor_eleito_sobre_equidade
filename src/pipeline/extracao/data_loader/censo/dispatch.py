"""Dispatch do Censo Escolar: devolve o loader de cada tabela para o ano escolhido."""

from typing import Any

from src.pipeline.base import BaseDispatch
from src.pipeline.extracao.data_loader.base import BaseLoader
from src.pipeline.extracao.data_loader.censo.ano_2019 import (
    EscolasCenso2019,
    GestorCenso2019,
    MatriculaCenso2019,
)


class CensoDispatch(BaseDispatch[BaseLoader]):
    """Factory dos loaders do Censo Escolar.

    Exemplo:
        loader = CensoDispatch(2019).gestor(usecols=["CO_ENTIDADE", "TP_TIPO_ACESSO_CARGO"])
        df = loader()
    """

    FONTE = "Censo Escolar"
    ETAPA = "loader"
    ANOS = (2019, 2023)

    _ESCOLAS: dict[int, type[BaseLoader]] = {
        2019: EscolasCenso2019,
    }

    _GESTOR: dict[int, type[BaseLoader]] = {
        2019: GestorCenso2019,
    }

    _MATRICULA: dict[int, type[BaseLoader]] = {
        2019: MatriculaCenso2019,
    }

    def escolas(self, **kwargs: Any) -> BaseLoader:
        """Loader da tabela de escolas do ano escolhido."""
        return self._resolve(self._ESCOLAS, "escolas", **kwargs)

    def gestor(self, **kwargs: Any) -> BaseLoader:
        """Loader da tabela de gestores escolares do ano escolhido."""
        return self._resolve(self._GESTOR, "gestor", **kwargs)

    def matricula(self, **kwargs: Any) -> BaseLoader:
        """Loader da tabela de matrículas do ano escolhido.

        Aceita `regiao` (padrão: SUDESTE); ver `MatriculaCenso2019`.
        """
        return self._resolve(self._MATRICULA, "matricula", **kwargs)
