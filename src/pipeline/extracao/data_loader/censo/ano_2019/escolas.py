"""Loader da tabela de escolas do Censo Escolar 2019 (ESCOLAS.CSV)."""

from src.pipeline.extracao.data_loader.censo.ano_2019 import colunas
from src.pipeline.extracao.data_loader.concrete_loader import CsvLoader
from src.utils.paths import Fonte


class EscolasCenso2019(CsvLoader):
    """Lê os microdados de escolas do Censo Escolar 2019.

    Uma linha por escola (chave `CO_ENTIDADE`, o mesmo código de escola do
    INEP usado no SAEB). O arquivo é delimitado por pipe (`|`), conforme o
    Leia-me do Censo 2019 (p. 3 e 5).

    Args: ver `CsvLoader`/`BaseLoader` (`filtro`, `chunksize`, `usecols`, `nrows`...).
    """

    FONTE = Fonte.CENSO
    ANO = 2019
    ARQUIVO = "ESCOLAS.CSV"
    SEP = "|"
    COLUNAS = colunas.ESCOLAS
