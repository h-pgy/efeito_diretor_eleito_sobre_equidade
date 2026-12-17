"""Loader da tabela de alunos do 5º ano do SAEB 2019 (TS_ALUNO_5EF.csv)."""

from src.domain.extracao.data_loader.concrete_loader import CsvLoader
from src.utils.paths import Fonte


class AlunosSaeb2019(CsvLoader):
    """Lê os microdados de alunos do 5º ano do SAEB 2019.

    O arquivo de 2019 é separado por vírgula, e "." marca resposta ausente
    no questionário. Por isso "." vira NA na leitura. O arquivo inteiro tem
    ~870 MB; em geral vale passar `usecols` e/ou um `filtro`.

    Args: ver `CsvLoader`/`BaseLoader` (`filtro`, `chunksize`, `usecols`, `nrows`...).
    """

    FONTE = Fonte.SAEB
    ANO = 2019
    ARQUIVO = "TS_ALUNO_5EF.csv"
    SEP = ","
    NA_VALUES = (".",)
