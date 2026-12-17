"""Protocolo comum a todos os loaders de dados brutos."""

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pandas as pd

from src.domain.extracao.data_loader.filtros import Filtro
from src.domain.extracao.data_loader.filtros.exceptions import ColunaAusenteError

CHUNKSIZE_PADRAO = 500_000


class BaseLoader(ABC):
    """Contrato de um loader: recebe um path, extrai os dados e devolve um DataFrame.

    Cada fonte/ano/tabela (ex.: SAEB 2019 alunos, Censo 2019 escolas) é uma
    subclasse que implementa `_colunas`, `_ler` e `_iter_blocos` (ou herda de
    `CsvLoader`, que já os implementa para CSV).

    Sem `filtro`, lê o arquivo de uma vez. Com `filtro`, lê em blocos de
    `chunksize` linhas e aplica o filtro em cada bloco, então só as linhas que
    passam ficam na memória. As colunas do filtro são lidas mesmo fora de
    `usecols` e descartadas no fim se não estavam lá.

    Args:
        path: arquivo de dados.
        filtro: objeto que segue o protocolo `Filtro` (ex.: `FiltroValores`).
        chunksize: linhas por bloco quando há filtro.
        **read_kwargs: repassados para a leitura (ex.: `usecols`, `nrows`, `dtype`).
            Com filtro, `nrows` limita as linhas lidas, antes do filtro.
    """

    def __init__(
        self,
        path: str | Path,
        filtro: Filtro | None = None,
        chunksize: int = CHUNKSIZE_PADRAO,
        **read_kwargs: Any,
    ):
        if filtro is not None and not isinstance(filtro, Filtro):
            raise TypeError(
                f"filtro deve seguir o protocolo Filtro (atributo `colunas` e "
                f"`__call__(df) -> df`), veio {type(filtro).__name__}"
            )
        if not isinstance(chunksize, int) or chunksize <= 0:
            raise ValueError(f"chunksize deve ser inteiro positivo, veio {chunksize!r}")
        self.path = Path(path)
        self.filtro = filtro
        self.chunksize = chunksize
        self.read_kwargs = read_kwargs

    @abstractmethod
    def _colunas(self) -> list[str]:
        """Nomes das colunas do arquivo, sem ler os dados."""

    @abstractmethod
    def _ler(self, **kwargs: Any) -> pd.DataFrame:
        """Lê o arquivo inteiro de uma vez."""

    @abstractmethod
    def _iter_blocos(self, chunksize: int, **kwargs: Any) -> Iterator[pd.DataFrame]:
        """Lê o arquivo em blocos de `chunksize` linhas."""

    def extract(self) -> pd.DataFrame:
        """Lê o arquivo em `self.path`, aplicando o filtro se houver."""
        if self.filtro is None:
            return self._ler(**self.read_kwargs)
        return self._extract_filtrado(self.filtro)

    def _extract_filtrado(self, filtro: Filtro) -> pd.DataFrame:
        # Confere as colunas no cabeçalho antes de varrer o arquivo inteiro.
        disponiveis = self._colunas()
        faltando = [c for c in filtro.colunas if c not in disponiveis]
        if faltando:
            raise ColunaAusenteError(faltando, disponiveis)

        kwargs = dict(self.read_kwargs)
        usecols, finais = self._usecols_com_filtro(kwargs.pop("usecols", None), filtro)

        partes = [
            filtro(bloco) for bloco in self._iter_blocos(self.chunksize, usecols=usecols, **kwargs)
        ]
        df = pd.concat(partes, ignore_index=True)
        return df if finais is None else df[[c for c in df.columns if finais(c)]]

    @staticmethod
    def _usecols_com_filtro(
        usecols: Any, filtro: Filtro
    ) -> tuple[Any, Callable[[str], bool] | None]:
        """Acrescenta as colunas do filtro a `usecols`.

        Devolve o `usecols` da leitura e um teste das colunas que ficam no
        resultado (None = todas).
        """
        if usecols is None:
            return None, None
        if callable(usecols):
            pedido = usecols
            return (lambda c: pedido(c) or c in filtro.colunas), pedido
        pedidas = list(usecols)
        if not all(isinstance(c, str) for c in pedidas):
            raise TypeError("Com filtro, usecols deve ter nomes de colunas, não posições.")
        leitura = list(dict.fromkeys([*pedidas, *filtro.colunas]))
        conjunto = set(pedidas)
        return leitura, conjunto.__contains__

    def __call__(self, df: pd.DataFrame | None = None) -> pd.DataFrame:
        # Primeira etapa do pipeline: ignora `df` e só extrai.
        if not self.path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {self.path}")
        return self.extract()
