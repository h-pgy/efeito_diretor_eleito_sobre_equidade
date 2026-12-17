"""Tratamento das variáveis das escolas do Censo Escolar 2019 (`ESCOLAS`)."""

import pandas as pd

from src.pipeline.tratamento.variaveis.base import BaseTratamento, TipoTratamento
from src.pipeline.tratamento.variaveis.censo.ano_2019.mapeamento_colunas import ESCOLAS
from src.pipeline.tratamento.variaveis.exceptions import CodigoInesperadoError

# TP_LOCALIZACAO no dicionário do Censo 2019: 1 = Urbana, 2 = Rural.
_LOCALIZACAO_RURAL: dict[int, bool] = {1: False, 2: True}

# IN_INTERNET: 0 = Não possui, 1 = Sim.
_INTERNET: dict[int, bool] = {0: False, 1: True}

# Quantitativos que ficam em número absoluto. Têm o código 88888 para valor
# extremo (caveat 2 de `escolas.md`), que vira NA. As razões por aluno são feitas depois do merge,
# com o `n_alunos` da `MATRICULA`.
_QUANTITATIVOS: tuple[str, ...] = ("QT_DESKTOP_ALUNO", "QT_PROF_PEDAGOGIA")
_VALOR_EXTREMO = 88888

# Colunas que já cumpriram seu papel e saem para não confundir depois.
_DESCARTADAS: tuple[str, ...] = (
    "CO_MUNICIPIO",  # o município vem do SAEB (id_municipio)
    "CO_UF",  # FiltroSpMunicipal
    "TP_DEPENDENCIA",  # FiltroSpMunicipal
    "TP_SITUACAO_FUNCIONAMENTO",  # FiltroEmFuncionamento
    "IN_REGULAR",  # FiltroEscolaRegular
    "IN_COMUM_FUND_AI",  # FiltroOfereceAnosIniciais
    "IN_VINCULO_SECRETARIA_EDUCACAO",  # FiltroVinculoSecretariaEducacao
    "IN_VINCULO_SEGURANCA_PUBLICA",
    "IN_VINCULO_SECRETARIA_SAUDE",
    "IN_VINCULO_OUTRO_ORGAO",
    "TP_LOCALIZACAO_DIFERENCIADA",  # FiltroForaLocalizacaoDiferenciada
    "IN_EDUCACAO_INDIGENA",  # FiltroNaoEducacaoIndigena
    "IN_LOCAL_FUNC_PRISIONAL_SOCIO",  # FiltroForaUnidadePrisional
    "IN_LOCAL_FUNC_SOCIOEDUCATIVO",
    "IN_LOCAL_FUNC_UNID_PRISIONAL",
)


class TratamentoEscolasCenso2019(BaseTratamento):
    """Recodificações das escolas do Censo Escolar 2019.

    Espera a saída de `FiltrosEscolasCenso2019`: escolas municipais de SP
    ativas e elegíveis, uma linha por `CO_ENTIDADE`.

    - `TP_LOCALIZACAO` → `is_rural` (bool): 2 = Rural vira True, 1 = Urbana
      vira False. A coluna original sai.
    - `IN_INTERNET` → `is_internet` (bool). A coluna original sai.
    - `QT_DESKTOP_ALUNO` e `QT_PROF_PEDAGOGIA` ficam em número absoluto
      (Int32 nullable), com 88888 (valor extremo) → NA. Viram razões por
      aluno depois do merge, divididos pelo `n_alunos` da `MATRICULA`
      (`QT_PROF_PEDAGOGIA` é onde está o coordenador pedagógico).
      `QT_SALAS_UTILIZADAS` não entra: tem valores impossíveis (caveat 9 de
      `escolas.md`), e o porte vem do `n_alunos`.
      `QT_PROF_COORDENADOR` não entra: é de turno/disciplinar, não
      pedagógico (caveat 8 de `escolas.md`).
    - Saem as colunas que só serviram aos filtros (`_DESCARTADAS`). O papel
      de cada coluna que fica está em `mapeamento_colunas.py` (`ESCOLAS`).

    Exemplo:
        CensoTratamentoDispatch(2019).escolas()(df_escolas)
    """

    TIPO = TipoTratamento.RECODIFICACAO
    colunas = ("CO_ENTIDADE", "TP_LOCALIZACAO", "IN_INTERNET", *_QUANTITATIVOS, *_DESCARTADAS)
    papeis = ESCOLAS
    UNIDADE = "escolas"
    descricao = (
        "Recodifica as variáveis da escola (localização → is_rural; internet → is_internet; "
        "88888 → NA nos quantitativos; descarta as colunas dos filtros)"
    )

    def tratar(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._binaria(df, "TP_LOCALIZACAO", _LOCALIZACAO_RURAL, "is_rural")
        df = self._binaria(df, "IN_INTERNET", _INTERNET, "is_internet")
        df = self._quantitativos(df)
        return df.drop(columns=list(_DESCARTADAS))

    @staticmethod
    def _binaria(df: pd.DataFrame, coluna: str, mapa: dict[int, bool], nova: str) -> pd.DataFrame:
        """`coluna` → `nova` (bool) pelo `mapa`; código fora do mapa (ou NA) é inesperado."""
        valores = df[coluna]
        inesperados = valores[~valores.isin(mapa)].unique().tolist()
        if inesperados:
            raise CodigoInesperadoError(coluna, inesperados, list(mapa))
        df[nova] = valores.map(mapa).astype(bool)
        return df.drop(columns=coluna)

    @staticmethod
    def _quantitativos(df: pd.DataFrame) -> pd.DataFrame:
        """88888 → NA; fora isso, só contagens (inteiros ≥ 0, sem NA)."""
        for coluna in _QUANTITATIVOS:
            valores = df[coluna].mask(df[coluna] == _VALOR_EXTREMO)
            invalidos = df.loc[valores.notna() & ((valores < 0) | (valores % 1 != 0)), coluna]
            invalidos = pd.concat([invalidos, df.loc[df[coluna].isna(), coluna]])
            if not invalidos.empty:
                raise CodigoInesperadoError(
                    coluna, invalidos.unique().tolist(), ["inteiro ≥ 0", _VALOR_EXTREMO]
                )
            df[coluna] = valores.astype("Int32")
        return df
