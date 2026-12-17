"""Loader da tabela de matrículas do Censo Escolar 2019 (MATRICULA_<REGIAO>.CSV)."""

from typing import Any

from src.pipeline.extracao.data_loader.base import CHUNKSIZE_PADRAO
from src.pipeline.extracao.data_loader.censo.ano_2019 import colunas
from src.pipeline.extracao.data_loader.concrete_loader import CsvLoader
from src.pipeline.extracao.data_loader.filtros import Filtro
from src.utils.paths import Fonte

REGIOES = ("NORTE", "NORDESTE", "SUDESTE", "SUL", "CO")


class MatriculaCenso2019(CsvLoader):
    """Lê os microdados de matrículas do Censo Escolar 2019 de uma região.

    O INEP divide as matrículas em um arquivo por região (Leia-me, p. 3).
    Uma linha por matrícula (`ID_MATRICULA`); um aluno (`ID_ALUNO`) pode ter
    mais de uma. O arquivo é delimitado por pipe (`|`).

    O arquivo do Sudeste tem ~4,9 GB: inteiro, vira ~17 GB em memória, com
    pico de ~44 GB na leitura. Com um `filtro` (ex.: SP municipal), lê em
    blocos e fica só com o recorte.

    Args:
        regiao: NORTE, NORDESTE, SUDESTE, SUL ou CO (padrão: SUDESTE).
        demais: ver `CsvLoader`/`BaseLoader` (`filtro`, `chunksize`, `usecols`...).
    """

    FONTE = Fonte.CENSO
    ANO = 2019
    SEP = "|"
    COLUNAS = colunas.MATRICULA

    def __init__(
        self,
        regiao: str = "SUDESTE",
        filtro: Filtro | None = None,
        chunksize: int = CHUNKSIZE_PADRAO,
        **read_kwargs: Any,
    ):
        regiao = regiao.upper()
        if regiao not in REGIOES:
            raise ValueError(f"Região inválida: {regiao}. Válidas: {REGIOES}")
        self.regiao = regiao
        super().__init__(filtro=filtro, chunksize=chunksize, **read_kwargs)

    @property
    def arquivo(self) -> str:
        return f"MATRICULA_{self.regiao}.CSV"
