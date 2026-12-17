"""Tratamento das variáveis dos alunos do SAEB 2019 (`TS_ALUNO_5EF`)."""

import pandas as pd

from src.pipeline.extracao.data_loader.saeb.ano_2019.colunas import ITENS_INSE
from src.pipeline.tratamento.variaveis.base import BaseTratamento, TipoTratamento
from src.pipeline.tratamento.variaveis.exceptions import CodigoInesperadoError
from src.pipeline.tratamento.variaveis.saeb.ano_2019.mapeamento_colunas import ALUNOS
from src.pipeline.tratamento.variaveis.saeb.ano_2019.recodificacao_inse import (
    CODIGOS_INSE,
    FALTANTES_INSE,
    NOMES_INSE,
)

# ID_AREA no dicionário do SAEB 2019: 1 = Capital, 2 = Interior.
_AREA_CAPITAL: dict[int, bool] = {1: True, 2: False}

# TX_RESP_Q002 (cor ou raça) no dicionário do SAEB 2019: A = Branca,
# B = Preta, C = Parda, D = Amarela, E = Indígena, F = Não quero declarar.
# "*" (resposta inválida, caveat 7) e NA contam como não declarada.
_RACA_PRETO_PARDO_INDIGENA: frozenset[str] = frozenset({"B", "C", "E"})
_RACA_BASE: frozenset[str] = frozenset({"A", "D"})  # branca, amarela
_RACA_NAO_DECLARADA: frozenset[str] = frozenset({"F", "*"})

# Colunas que já cumpriram seu papel e saem para não confundir depois. Todas
# serviram aos filtros (recorte, prova de MT, questionário, consistência com o
# Censo) ou são redundantes com outra fonte.
_DESCARTADAS: tuple[str, ...] = (
    "ID_UF",  # FiltroSpMunicipal
    "ID_DEPENDENCIA_ADM",  # FiltroSpMunicipal
    "ID_LOCALIZACAO",  # urbana/rural vem do Censo (ESCOLAS, TP_LOCALIZACAO)
    "IN_PRESENCA_MT",  # FiltroFezProvaMT
    "IN_PREENCHIMENTO_MT",  # FiltroFezProvaMT
    "IN_PROFICIENCIA_MT",  # FiltroFezProvaMT
    "ERRO_PADRAO_MT_SAEB",  # não entra no modelo
    "IN_SITUACAO_CENSO",  # FiltroConsistenteCenso
    "IN_AMOSTRA",  # só documentava (0 em todo o recorte; caveat 4)
    "IN_PREENCHIMENTO_QUESTIONARIO",  # FiltroPreencheuQuestionario
)


class TratamentoAlunosSaeb2019(BaseTratamento):
    """Recodificações dos alunos do 5º ano do SAEB 2019.

    - `ID_AREA` → `is_capital` (bool): 1 = Capital vira True, 2 = Interior
      vira False. A coluna original sai.
    - `TX_RESP_Q002` (raça) → duas bool, com base branca ou amarela:
        - `is_preto_pardo_indigena`: preta, parda ou indígena;
        - `is_raca_nao_declarada`: "Não quero declarar", "*" (resposta
          inválida) ou NA. Fica como categoria própria para não sair da
          amostra nem se misturar à base.
      A coluna original sai.
    - Os 15 itens do INSE → `inse_<item>` (Int8 nullable), com os códigos do
      INEP (nota técnica do INSE 2019, Anexo; mapa em `recodificacao_inse`).
      "*", NA e, na escolaridade dos pais, "Não sei" viram NA. As colunas
      originais saem.
    - Saem as colunas que só serviram aos filtros ou que vêm de outra fonte
      (`_DESCARTADAS`). O papel de cada coluna que fica (chave, Y, controle,
      item do INSE) está em `mapeamento_colunas.py` (`ALUNOS`).

    Exemplo:
        SaebTratamentoDispatch(2019).alunos()(df_alunos)
    """

    TIPO = TipoTratamento.RECODIFICACAO
    colunas = ("ID_AREA", "TX_RESP_Q002", *ITENS_INSE, *_DESCARTADAS)
    papeis = ALUNOS
    UNIDADE = "alunos"
    descricao = (
        "Recodifica as variáveis dos alunos (área → is_capital; raça → is_preto_pardo_indigena, "
        "is_raca_nao_declarada; itens do INSE no padrão do INEP; descarta as colunas dos filtros)"
    )

    def tratar(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._capital(df)
        df = self._raca(df)
        df = self._inse(df)
        return df.drop(columns=list(_DESCARTADAS))

    @staticmethod
    def _capital(df: pd.DataFrame) -> pd.DataFrame:
        """`ID_AREA` (1 = Capital, 2 = Interior) → `is_capital` (bool)."""
        area = df["ID_AREA"]
        inesperados = area[~area.isin(_AREA_CAPITAL)].unique().tolist()
        if inesperados:
            raise CodigoInesperadoError("ID_AREA", inesperados, list(_AREA_CAPITAL))
        df["is_capital"] = area.map(_AREA_CAPITAL).astype(bool)
        return df.drop(columns="ID_AREA")

    @staticmethod
    def _raca(df: pd.DataFrame) -> pd.DataFrame:
        """`TX_RESP_Q002` → `is_preto_pardo_indigena` e `is_raca_nao_declarada` (bool)."""
        raca = df["TX_RESP_Q002"]
        previstos = _RACA_PRETO_PARDO_INDIGENA | _RACA_BASE | _RACA_NAO_DECLARADA
        inesperados = raca[raca.notna() & ~raca.isin(previstos)].unique().tolist()
        if inesperados:
            raise CodigoInesperadoError("TX_RESP_Q002", inesperados, sorted(previstos))
        df["is_preto_pardo_indigena"] = raca.isin(_RACA_PRETO_PARDO_INDIGENA)
        df["is_raca_nao_declarada"] = raca.isna() | raca.isin(_RACA_NAO_DECLARADA)
        return df.drop(columns="TX_RESP_Q002")

    @staticmethod
    def _inse(df: pd.DataFrame) -> pd.DataFrame:
        """Itens do INSE (letras do CSV) → `inse_<item>` com os códigos do INEP."""
        for item in ITENS_INSE:
            resposta = df[item]
            codigos = CODIGOS_INSE[item]
            previstos = set(codigos) | FALTANTES_INSE[item]
            inesperados = resposta[resposta.notna() & ~resposta.isin(previstos)].unique().tolist()
            if inesperados:
                raise CodigoInesperadoError(item, inesperados, sorted(previstos))
            df[NOMES_INSE[item]] = resposta.map(codigos).astype("Int8")
        return df.drop(columns=list(ITENS_INSE))
