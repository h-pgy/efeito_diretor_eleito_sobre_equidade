"""Protocolo comum a todos os loaders de dados brutos."""

import inspect
from abc import ABC, abstractmethod
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd

from src.pipeline.extracao.data_loader.filtros import Filtro, FiltroColunas
from src.pipeline.extracao.data_loader.filtros.exceptions import ColunaAusenteError
from src.utils.cache import com_cache, hash_arquivo
from src.utils.data_read import colunas_parquet, iter_parquet, read_parquet

CHUNKSIZE_PADRAO = 500_000
LEITURA_KWARGS = frozenset({"usecols", "nrows", "dtype"})


class BaseLoader(ABC):
    """Contrato de um loader: lê um arquivo bruto e devolve um DataFrame.

    Cache: na primeira chamada, a tabela inteira (sem filtro nem `usecols`) é
    convertida para Parquet em `data/cache/<ano>/<fonte>/`. Daí em diante,
    toda leitura sai do Parquet, inclusive a primeira, então o resultado é
    sempre o mesmo. O nome do cache leva um hash do arquivo `.py` da classe
    concreta (`<tabela>__<hash>.parquet`): mudou o código da classe, o cache
    antigo é apagado e refeito. Mudanças em classes base ou utilitários de
    leitura NÃO mudam o hash: nesse caso, rode `limpar_cache()`.

    A subclasse implementa `_pasta_cache` e `_criar_cache` (ou herda de
    `CsvLoader`, que já os implementa para CSV).

    Sem `filtro`, lê o cache de uma vez. Com `filtro`, lê em blocos de
    `chunksize` linhas e aplica o filtro em cada bloco, então só as linhas que
    passam ficam na memória. As colunas do filtro são lidas mesmo fora de
    `usecols` e descartadas no fim se não estavam lá.

    Com `filtro_colunas`, só as colunas listadas são lidas do cache (mais as
    do `filtro`, descartadas no fim). `usecols`, se vier junto, escolhe
    dentro delas (posições contam a partir das colunas do `filtro_colunas`).

    Args:
        path: arquivo de dados brutos.
        filtro: objeto que segue o protocolo `Filtro` (ex.: `FiltroValores`).
        filtro_colunas: `FiltroColunas` com as colunas a ler. None = todas.
        chunksize: linhas por bloco (na criação do cache e na leitura com filtro).
        **read_kwargs: `usecols` (nomes, posições ou callable), `nrows` e `dtype`.
            Com filtro, `nrows` limita as linhas lidas, antes do filtro.
    """

    def __init__(
        self,
        path: str | Path,
        filtro: Filtro | None = None,
        filtro_colunas: FiltroColunas | None = None,
        chunksize: int = CHUNKSIZE_PADRAO,
        **read_kwargs: Any,
    ):
        if filtro_colunas is not None and not isinstance(filtro_colunas, FiltroColunas):
            raise TypeError(
                f"filtro_colunas deve ser FiltroColunas, veio {type(filtro_colunas).__name__}"
            )
        if filtro is not None and not isinstance(filtro, Filtro):
            raise TypeError(
                f"filtro deve seguir o protocolo Filtro (atributo `colunas` e "
                f"`__call__(df) -> df`), veio {type(filtro).__name__}"
            )
        if not isinstance(chunksize, int) or chunksize <= 0:
            raise ValueError(f"chunksize deve ser inteiro positivo, veio {chunksize!r}")
        desconhecidos = set(read_kwargs) - LEITURA_KWARGS
        if desconhecidos:
            raise TypeError(
                f"Argumentos de leitura não suportados: {sorted(desconhecidos)}. "
                f"Válidos: {sorted(LEITURA_KWARGS)}"
            )
        self.path = Path(path)
        self.filtro = filtro
        self.filtro_colunas = filtro_colunas
        self.chunksize = chunksize
        self.read_kwargs = read_kwargs

    @abstractmethod
    def _pasta_cache(self) -> Path:
        """Pasta onde fica o cache desta tabela."""

    @abstractmethod
    def _criar_cache(self, destino: Path) -> None:
        """Converte o arquivo bruto inteiro em Parquet, gravado em `destino`."""

    @property
    def caminho_cache(self) -> Path:
        """Arquivo de cache: `<pasta>/<tabela>__<hash do .py da classe>.parquet`."""
        versao = hash_arquivo(inspect.getfile(type(self)))
        return self._pasta_cache() / f"{self.path.stem}__{versao}.parquet"

    def extract(self) -> pd.DataFrame:
        """Lê a tabela (do cache, criando-o se preciso), aplicando filtro e `usecols`."""
        caminho = self.caminho_cache
        self._apagar_caches_antigos(caminho)
        return com_cache(caminho, criar=self._criar, abrir=self._ler_cache)

    def _apagar_caches_antigos(self, atual: Path) -> None:
        """Apaga os caches desta tabela feitos com outra versão da classe."""
        for antigo in atual.parent.glob(f"{self.path.stem}__*"):
            if antigo != atual and antigo.is_file():
                antigo.unlink()
                print(f"[cache] apagado cache antigo {antigo.name} (classe do loader mudou)")

    def _criar(self, destino: Path) -> None:
        if not self.path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {self.path}")
        self._criar_cache(destino)

    def _ler_cache(self, caminho: Path) -> pd.DataFrame:
        disponiveis = colunas_parquet(caminho)
        colunas = self._colunas_a_ler(disponiveis)
        nrows = self.read_kwargs.get("nrows")

        if self.filtro is None:
            df = read_parquet(caminho, columns=colunas, nrows=nrows)
        else:
            df = self._ler_filtrado(caminho, self.filtro, disponiveis, colunas, nrows)

        dtype = self.read_kwargs.get("dtype")
        return df if dtype is None else df.astype(dtype)

    def _ler_filtrado(
        self,
        caminho: Path,
        filtro: Filtro,
        disponiveis: list[str],
        colunas: list[str] | None,
        nrows: int | None,
    ) -> pd.DataFrame:
        faltando = [c for c in filtro.colunas if c not in disponiveis]
        if faltando:
            raise ColunaAusenteError(faltando, disponiveis)

        leitura = None
        if colunas is not None:
            pedidas = set(colunas) | set(filtro.colunas)
            leitura = [c for c in disponiveis if c in pedidas]

        partes = [filtro(b) for b in iter_parquet(caminho, self.chunksize, leitura, nrows)]
        df = (
            pd.concat(partes, ignore_index=True)
            if partes
            else read_parquet(caminho, columns=leitura, nrows=0)
        )
        return df if colunas is None else df[colunas]

    def _colunas_a_ler(self, disponiveis: list[str]) -> list[str] | None:
        """Combina `filtro_colunas` e `usecols` nas colunas finais. None = todas."""
        usecols = self.read_kwargs.get("usecols")
        if self.filtro_colunas is None:
            return self._resolver_usecols(usecols, disponiveis)
        permitidas = self.filtro_colunas.selecionar(disponiveis)
        if usecols is None:
            return permitidas
        return self._resolver_usecols(usecols, permitidas)

    @staticmethod
    def _resolver_usecols(usecols: Any, disponiveis: list[str]) -> list[str] | None:
        """Traduz `usecols` (nomes, posições ou callable) em nomes, na ordem do arquivo.

        None = todas as colunas.
        """
        if usecols is None:
            return None
        if callable(usecols):
            teste: Callable[[str], bool] = usecols
            return [c for c in disponiveis if teste(c)]
        pedidas = list(usecols)
        if all(isinstance(c, int) for c in pedidas):
            pedidas = [disponiveis[i] for i in pedidas]
        faltando = [c for c in pedidas if c not in disponiveis]
        if faltando:
            raise ValueError(f"usecols tem colunas ausentes nos dados: {faltando}")
        conjunto = set(pedidas)
        return [c for c in disponiveis if c in conjunto]

    def __call__(self, df: pd.DataFrame | None = None) -> pd.DataFrame:
        # Primeira etapa do pipeline: ignora `df` e só extrai.
        return self.extract()
