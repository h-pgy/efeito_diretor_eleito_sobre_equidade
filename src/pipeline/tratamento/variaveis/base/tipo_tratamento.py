"""Tipo de um tratamento de variáveis: recodificação ou agregação."""

from enum import StrEnum


class TipoTratamento(StrEnum):
    """O que o tratamento faz com as linhas, e portanto o que o `BaseTratamento` confere na saída.

    - RECODIFICACAO: cria e altera colunas. A saída tem as mesmas linhas da
      entrada, na mesma ordem (tirar linha é de filtro).
    - AGREGACAO: resume a tabela numa unidade maior (ex.: matrículas →
      escola). A saída pode ter outras linhas, mas cada uma é única nas
      colunas de papel `chave`.
    """

    RECODIFICACAO = "recodificação"
    AGREGACAO = "agregação"
