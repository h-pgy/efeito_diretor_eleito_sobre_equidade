"""Base da etapa de tratamento de variáveis."""

from src.pipeline.tratamento.variaveis.base.base_tratamento import BaseTratamento
from src.pipeline.tratamento.variaveis.base.chaves import CHAVES_PADRAO
from src.pipeline.tratamento.variaveis.base.papel import Papel
from src.pipeline.tratamento.variaveis.base.tipo_tratamento import TipoTratamento

__all__ = ["CHAVES_PADRAO", "BaseTratamento", "Papel", "TipoTratamento"]
