"""Base do tratamento de variáveis de uma tabela (recodificações)."""

from abc import ABC, abstractmethod

import pandas as pd

from src.pipeline.extracao.data_loader.filtros.exceptions import ColunaAusenteError
from src.pipeline.tratamento.variaveis.exceptions import TratamentoInvalidoError
from src.utils.nomes_colunas import padronizar_colunas


class BaseTratamento(ABC):
    """Tratamento das variáveis de uma tabela de uma fonte e ano.

    Roda depois dos filtros e antes do merge. Faz só recodificações que não
    dependem da amostra final (ex.: forma de acesso → eleito/concursado/
    indicado, raça, itens do INSE no padrão do INEP). O que depende da
    amostra final (θ do INSE, corte de pobreza, composição da escola) fica
    para depois do merge.

    A subclasse define `colunas` e implementa `tratar`, usando os nomes
    originais dos microdados (os do dicionário). O `__call__`:
        1. confere se `colunas` existem (`ColunaAusenteError`);
        2. chama `tratar` numa cópia da entrada;
        3. garante que as linhas são as mesmas, na mesma ordem
           (`TratamentoInvalidoError`): tratamento cria e altera colunas,
           não tira linha;
        4. padroniza os nomes de todas as colunas em snake_case minúsculo
           (`utils.nomes_colunas`). Da saída em diante, os nomes são
           minúsculos: `ID_ESCOLA` vira `id_escola`.

    Tratamentos devem ser sem estado. Se precisar de parâmetro, receba no
    `__init__`.

    Attributes:
        colunas: colunas que o tratamento lê (nomes originais).
        descricao: frase curta do que o tratamento faz.

    Exemplo:
        class TratamentoGestorCenso2019(BaseTratamento):
            colunas = ("TP_TIPO_ACESSO_CARGO",)
            descricao = "Recodifica a forma de acesso ao cargo"

            def tratar(self, df):
                df["FORMA_ACESSO"] = df["TP_TIPO_ACESSO_CARGO"].map({...})
                return df

        CensoTratamentoDispatch(2019).gestor()(df_gestor)
    """

    colunas: tuple[str, ...] = ()
    descricao: str = ""

    @abstractmethod
    def tratar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Recodifica as variáveis de `df` (já é uma cópia: pode alterar)."""

    def validar_colunas(self, df: pd.DataFrame) -> None:
        """Levanta `ColunaAusenteError` se faltar alguma coluna do tratamento."""
        faltando = [c for c in self.colunas if c not in df.columns]
        if faltando:
            raise ColunaAusenteError(faltando, df.columns)

    def validar_saida(self, entrada: pd.DataFrame, saida: object) -> None:
        """Levanta `TratamentoInvalidoError` se `saida` não tiver as mesmas linhas de `entrada`."""
        nome = type(self).__name__
        if not isinstance(saida, pd.DataFrame):
            raise TratamentoInvalidoError(f"{nome}.tratar deve devolver DataFrame, devolveu {type(saida)}")
        if not saida.index.equals(entrada.index):
            raise TratamentoInvalidoError(
                f"{nome} mexeu nas linhas; tratamento só cria e altera colunas (tirar linha é de filtro)"
            )

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validar_colunas(df)
        saida = self.tratar(df.copy())
        self.validar_saida(df, saida)
        return padronizar_colunas(saida)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(colunas={self.colunas})"
