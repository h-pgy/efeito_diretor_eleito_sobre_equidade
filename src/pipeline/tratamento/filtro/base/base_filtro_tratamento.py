"""Base dos filtros de linhas da etapa de tratamento."""

from abc import ABC, abstractmethod

import pandas as pd

from src.pipeline.extracao.data_loader.filtros.exceptions import ColunaAusenteError
from src.pipeline.tratamento.filtro.base.passo_filtro import PassoFiltro
from src.pipeline.tratamento.filtro.exceptions import FiltroInvalidoError


class BaseFiltroTratamento(ABC):
    """Um filtro: recebe um DataFrame e devolve só as linhas que ficam.

    É o "comando" do `OrquestradorFiltros`. A subclasse define `colunas` e
    `descricao` e implementa `aplicar`. O `__call__` confere se as colunas
    existem, chama `aplicar` e garante que o resultado é um recorte de
    linhas da entrada: mesmas colunas, nenhuma linha nova. Filtro não cria
    nem altera variável; isso é do tratamento de variáveis, depois.

    Ao rodar, imprime o que fez: nome, descrição e linhas antes → depois,
    com as removidas em número e em percentual (`verbose=False` cala).
    Dentro do orquestrador quem imprime é ele, num bloco único.

    Filtros devem ser sem estado (o mesmo objeto pode ser reusado). Se
    precisar de parâmetro, receba no `__init__`.

    Attributes:
        colunas: colunas que o filtro lê; faltando alguma, `ColunaAusenteError`.
        descricao: frase curta do que o filtro faz, para o relatório do
            orquestrador (ex.: "Remove alunos sem proficiência em MT").

    Exemplo:
        class FiltroPresentes(BaseFiltroTratamento):
            colunas = ("IN_PRESENCA_MT",)
            descricao = "Mantém alunos presentes na prova de MT"

            def aplicar(self, df):
                return df[df["IN_PRESENCA_MT"] == 1]
    """

    colunas: tuple[str, ...] = ()
    descricao: str = ""

    @abstractmethod
    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Devolve as linhas de `df` que passam no filtro."""

    def validar_colunas(self, df: pd.DataFrame) -> None:
        """Levanta `ColunaAusenteError` se faltar alguma coluna do filtro."""
        faltando = [c for c in self.colunas if c not in df.columns]
        if faltando:
            raise ColunaAusenteError(faltando, df.columns)

    def validar_saida(self, entrada: pd.DataFrame, saida: object) -> None:
        """Levanta `FiltroInvalidoError` se `saida` não for um recorte de linhas de `entrada`."""
        nome = type(self).__name__
        if not isinstance(saida, pd.DataFrame):
            raise FiltroInvalidoError(f"{nome}.aplicar deve devolver DataFrame, devolveu {type(saida)}")
        if not saida.columns.equals(entrada.columns):
            raise FiltroInvalidoError(f"{nome} alterou as colunas; filtro só remove linhas")
        if not saida.index.isin(entrada.index).all():
            raise FiltroInvalidoError(f"{nome} devolveu linhas que não estavam na entrada")

    def executar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Valida, aplica e confere a saída, sem imprimir nada."""
        self.validar_colunas(df)
        saida = self.aplicar(df)
        self.validar_saida(df, saida)
        return saida

    def __call__(self, df: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
        saida = self.executar(df)
        if verbose:
            passo = PassoFiltro(type(self).__name__, self.descricao, len(df), len(saida))
            print(passo.formatar())
        return saida

    def __repr__(self) -> str:
        return f"{type(self).__name__}(colunas={self.colunas})"
