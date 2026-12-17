"""Tratamento de variáveis por fonte e ano (recodificações e agregações antes do merge).

Cada tabela de cada fonte e ano tem uma subclasse de `BaseTratamento`.
O dispatch da fonte devolve a do ano escolhido. A saída sai com as
colunas em snake_case minúsculo.
"""

from src.pipeline.tratamento.variaveis.base import BaseTratamento, Papel, TipoTratamento
from src.pipeline.tratamento.variaveis.censo import CensoTratamentoDispatch
from src.pipeline.tratamento.variaveis.exceptions import (
    CodigoInesperadoError,
    PapeisInvalidosError,
    TratamentoInvalidoError,
)
from src.pipeline.tratamento.variaveis.saeb import SaebTratamentoDispatch

__all__ = [
    "BaseTratamento",
    "CensoTratamentoDispatch",
    "CodigoInesperadoError",
    "Papel",
    "PapeisInvalidosError",
    "SaebTratamentoDispatch",
    "TipoTratamento",
    "TratamentoInvalidoError",
]
