"""Dispatch do Censo Escolar: devolve o loader de cada tabela para o ano escolhido."""

from src.domain.extracao.data_loader.dispatch import BaseDispatch


class CensoDispatch(BaseDispatch):
    """Factory dos loaders do Censo Escolar.

    Ainda sem tabelas. Cada tabela nova entra como um registro `_<TABELA>`
    ({ano: loader}) e um método que chama `self._resolve`, como em `SaebDispatch`.
    """

    FONTE = "Censo Escolar"
    ANOS = (2019, 2023)
