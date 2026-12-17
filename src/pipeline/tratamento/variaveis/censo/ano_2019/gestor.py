"""Tratamento das variáveis dos diretores do Censo Escolar 2019 (`GESTOR`)."""

import pandas as pd

from src.pipeline.tratamento.variaveis.base import BaseTratamento, TipoTratamento
from src.pipeline.tratamento.variaveis.censo.ano_2019.mapeamento_colunas import GESTOR
from src.pipeline.tratamento.variaveis.exceptions import CodigoInesperadoError

# TP_TIPO_ACESSO_CARGO no dicionário do Censo 2019. A etapa de seleção não
# muda o grupo: quem decide no fim é a gestão (indicado) ou a comunidade
# (eleito). Concurso é concurso. "Outro" (7) já saiu no filtro
# (`FiltroAcessoClassificavel`); aqui ele é código inesperado.
_INDICADO: frozenset[int] = frozenset({2, 3})  # só indicação; seleção + indicação
_CONCURSADO: frozenset[int] = frozenset({4})  # concurso específico para gestor
_ELEITO: frozenset[int] = frozenset({5, 6})  # só eleição; seleção + eleição

# TP_ESCOLARIDADE: 1 fundamental incompleto, 2 fundamental, 3 médio,
# 4 superior completo.
_ESCOLARIDADE: frozenset[int] = frozenset({1, 2, 3, 4})
_SUPERIOR = 4

# Colunas que já cumpriram seu papel e saem para não confundir depois.
_DESCARTADAS: tuple[str, ...] = (
    "ID_GESTOR",  # a saída tem uma linha por escola (FiltroEscolaUmDiretor)
    "CO_MUNICIPIO",  # o município vem do SAEB (id_municipio)
    "CO_UF",  # FiltroSpMunicipal
    "TP_DEPENDENCIA",  # FiltroSpMunicipal
    "TP_CARGO_GESTOR",  # FiltroCargoDiretor
    "TP_TIPO_CONTRATACAO",  # vínculo depende da forma de acesso: controle ruim
    "IN_ESPECIALIZACAO",  # resumidas em is_pos_graduacao
    "IN_MESTRADO",
    "IN_DOUTORADO",
)


class TratamentoGestorCenso2019(BaseTratamento):
    """Recodificações dos diretores do Censo Escolar 2019.

    Espera a saída de `FiltrosGestorCenso2019`: só diretores, um por
    escola, com acesso indicado, concursado ou eleito.

    - `TP_TIPO_ACESSO_CARGO` → duas bool, com base no diretor indicado
      (2 só indicação, 3 seleção + indicação):
        - `is_eleito` (tratamento): 5 só eleição, 6 seleção + eleição;
        - `is_concursado` (controle de forma de acesso): 4 concurso.
      Decidido em 2026-12-17 (questão 3 de `questoes_metodologicas.md`).
      A coluna original sai.
    - `TP_ESCOLARIDADE` e `IN_POS_NENHUM` → duas bool, com base no diretor
      sem superior completo (códigos 1 a 3):
        - `is_graduacao`: superior completo, sem pós concluída;
        - `is_pos_graduacao`: superior com alguma pós concluída
          (especialização, mestrado ou doutorado).
      Sem superior, a pós é "não aplicável" (NA). As colunas originais saem.
    - Saem as colunas que só serviram aos filtros ou que não entram no
      modelo (`_DESCARTADAS`). O papel de cada coluna que fica está em
      `mapeamento_colunas.py` (`GESTOR`).

    Exemplo:
        CensoTratamentoDispatch(2019).gestor()(df_gestor)
    """

    TIPO = TipoTratamento.RECODIFICACAO
    colunas = ("CO_ENTIDADE", "TP_TIPO_ACESSO_CARGO", "TP_ESCOLARIDADE", "IN_POS_NENHUM", *_DESCARTADAS)
    papeis = GESTOR
    UNIDADE = "gestores"
    descricao = (
        "Recodifica as variáveis do diretor (acesso → is_eleito, is_concursado, base indicado; "
        "escolaridade → is_graduacao, is_pos_graduacao, base sem superior; descarta as colunas dos filtros)"
    )

    def tratar(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._acesso(df)
        df = self._escolaridade(df)
        return df.drop(columns=list(_DESCARTADAS))

    @staticmethod
    def _acesso(df: pd.DataFrame) -> pd.DataFrame:
        """`TP_TIPO_ACESSO_CARGO` → `is_eleito` e `is_concursado` (bool); base: indicado."""
        acesso = df["TP_TIPO_ACESSO_CARGO"]
        previstos = _INDICADO | _CONCURSADO | _ELEITO
        inesperados = acesso[~acesso.isin(previstos)].unique().tolist()
        if inesperados:
            raise CodigoInesperadoError("TP_TIPO_ACESSO_CARGO", inesperados, sorted(previstos))
        df["is_eleito"] = acesso.isin(_ELEITO)
        df["is_concursado"] = acesso.isin(_CONCURSADO)
        return df.drop(columns="TP_TIPO_ACESSO_CARGO")

    @staticmethod
    def _escolaridade(df: pd.DataFrame) -> pd.DataFrame:
        """`TP_ESCOLARIDADE` e `IN_POS_NENHUM` → `is_graduacao` e `is_pos_graduacao` (bool); base: sem superior."""
        escolaridade = df["TP_ESCOLARIDADE"]
        inesperados = escolaridade[~escolaridade.isin(_ESCOLARIDADE)].unique().tolist()
        if inesperados:
            raise CodigoInesperadoError("TP_ESCOLARIDADE", inesperados, sorted(_ESCOLARIDADE))
        superior = escolaridade == _SUPERIOR

        # Com superior, a pós tem que estar informada (0 ou 1); sem superior,
        # o dicionário diz "não aplicável" (vazio).
        pos_nenhum = df["IN_POS_NENHUM"]
        inesperados = pos_nenhum[superior & ~pos_nenhum.isin({0, 1})].unique().tolist()
        inesperados += pos_nenhum[~superior & pos_nenhum.notna()].unique().tolist()
        if inesperados:
            raise CodigoInesperadoError("IN_POS_NENHUM", inesperados, [0, 1, "NA (sem superior)"])

        df["is_graduacao"] = superior & (pos_nenhum == 1)
        df["is_pos_graduacao"] = superior & (pos_nenhum == 0)
        return df.drop(columns=["TP_ESCOLARIDADE", "IN_POS_NENHUM"])
