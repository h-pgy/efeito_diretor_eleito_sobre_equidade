"""Loader do questionário do diretor do SAEB 2019 (TS_DIRETOR.csv)."""

from src.pipeline.extracao.data_loader.concrete_loader import CsvLoader
from src.utils.paths import Fonte


class DiretorSaeb2019(CsvLoader):
    """Lê os microdados do questionário do diretor do SAEB 2019.

    Uma linha por questionário (`ID_ESCOLA` não é único). O arquivo é separado
    por vírgula e, diferente do de alunos, marca resposta ausente com campo
    vazio (não com "."), que o pandas já lê como NA.

    Args: ver `CsvLoader`/`BaseLoader` (`filtro`, `chunksize`, `usecols`, `nrows`...).
    """

    FONTE = Fonte.SAEB
    ANO = 2019
    ARQUIVO = "TS_DIRETOR.csv"
    SEP = ","
