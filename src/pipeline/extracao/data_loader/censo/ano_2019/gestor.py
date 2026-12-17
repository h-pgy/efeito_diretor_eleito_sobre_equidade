"""Loader da tabela de gestores do Censo Escolar 2019 (GESTOR.CSV)."""

from src.pipeline.extracao.data_loader.censo.ano_2019 import colunas
from src.pipeline.extracao.data_loader.concrete_loader import CsvLoader
from src.utils.paths import Fonte


class GestorCenso2019(CsvLoader):
    """Lê os microdados de gestores escolares do Censo Escolar 2019.

    Uma linha por vínculo gestor x escola (`ID_GESTOR`, `CO_ENTIDADE`). Traz a
    forma de acesso ao cargo (`TP_TIPO_ACESSO_CARGO`), de onde sai o
    tratamento. O arquivo é delimitado por pipe (`|`).

    Args: ver `CsvLoader`/`BaseLoader` (`filtro`, `chunksize`, `usecols`, `nrows`...).
    """

    FONTE = Fonte.CENSO
    ANO = 2019
    ARQUIVO = "GESTOR.CSV"
    SEP = "|"
    COLUNAS = colunas.GESTOR
