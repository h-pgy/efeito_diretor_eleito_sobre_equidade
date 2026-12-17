"""Níveis do INSE (I a VIII, faixas do INEP) e corte de pobreza, em 2019."""

import textwrap

import numpy as np
import pandas as pd

from src.pipeline.features.ano_2019.mapeamento_colunas import POBREZA_INSE, THETA_INSE
from src.pipeline.features.base import BaseFeature
from src.pipeline.features.base.base_feature import LARGURA
from src.pipeline.features.exceptions import ValorInvalidoError
from src.pipeline.tratamento.variaveis.base import Papel
from src.utils.formatacao import fmt_int, fmt_pct

_INSE = THETA_INSE[Papel.INSE][-1]
(_NIVEL,) = POBREZA_INSE[Papel.INSE]
(_POBRE,) = POBREZA_INSE[Papel.TRATAMENTO]

# Faixas da escala do INEP (nota técnica do INSE 2019, Tabela 2), na escala
# de média 5 e DP 1: fechadas embaixo, abertas em cima.
LIMITES_NIVEIS = (-np.inf, 3.0, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0, np.inf)
NIVEIS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII")

# Corte padrão: níveis I e II, ou seja, 1 DP abaixo da média
# (`questoes_metodologicas.md`, §5).
CORTE_PADRAO = 4.0


class PobrezaInse2019(BaseFeature):
    """Nível do INSE (I a VIII) e a dummy `is_pobre`, a partir do `inse` (2019).

    Roda depois da `ThetaInse2019`, sobre o `inse` (média 5, DP 1 na
    amostra).

    - `nivel_inse`: as oito faixas do INEP (Tabela 2 da nota técnica): até
      3; 3 a 4; 4 a 4,5; 4,5 a 5; 5 a 5,5; 5,5 a 6; 6 a 7; 7 ou mais. Cada
      faixa inclui o limite de baixo e exclui o de cima. Categórica
      ordenada. Como o `inse` foi padronizado na amostra, as faixas são em
      DP da amostra, e não do Brasil: os percentuais por nível não batem
      com os da Tabela 2.
    - `is_pobre` (bool): `inse` < `corte`. O padrão, 4, é "níveis I e II",
      1 DP abaixo da média (`questoes_metodologicas.md`, §5). É o lado do
      aluno na interação pobre × forma de acesso do diretor, por isso o
      papel `tratamento`.
    - `inse` não pode ter NA (`ValorInvalidoError`).

    Args:
        corte: limite do `inse` abaixo do qual o aluno é pobre.
        verbose: imprime o bloco da feature.

    Exemplo:
        FeaturesDispatch(2019).pobreza_inse()(base)
        FeaturesDispatch(2019).pobreza_inse(corte=3.0)(base)   # só o nível I
    """

    colunas = (_INSE,)
    criadas = POBREZA_INSE

    def __init__(self, corte: float = CORTE_PADRAO, verbose: bool = True):
        super().__init__(verbose=verbose)
        self.corte = float(corte)
        self.descricao = (
            f"Níveis do INSE (I a VIII, faixas do INEP) e is_pobre = inse < {self.corte:g}"
            + (" (níveis I e II, 1 DP abaixo da média)" if self.corte == CORTE_PADRAO else "")
        )

    def calcular(self, df: pd.DataFrame) -> pd.DataFrame:
        inse = df[_INSE]
        faltando = int(inse.isna().sum())
        if faltando:
            raise ValorInvalidoError(f"{type(self).__name__}: {fmt_int(faltando)} alunos com '{_INSE}' NA")
        df[_NIVEL] = pd.cut(inse, bins=list(LIMITES_NIVEIS), labels=list(NIVEIS), right=False, ordered=True)
        df[_POBRE] = (inse < self.corte).to_numpy(dtype=bool)
        return df

    def detalhes(self, saida: pd.DataFrame) -> list[str]:
        alunos = len(saida)
        pobres = int(saida[_POBRE].sum())
        por_escola = saida.groupby(self.CHAVE_ESCOLA)[_POBRE].sum()
        escolas = len(por_escola)
        sem = int((por_escola == 0).sum())
        um = int((por_escola == 1).sum())
        contagem = saida[_NIVEL].value_counts(sort=False)
        niveis = " · ".join(f"{n} {fmt_pct(int(contagem[n]), alunos, 1)}" for n in NIVEIS)
        return [
            f"pobres: {fmt_int(pobres)} alunos ({fmt_pct(pobres, alunos)})"
            f" · mediana de {por_escola.median():g} por escola",
            f"escolas sem pobre: {fmt_int(sem)} ({fmt_pct(sem, escolas)})"
            f" · com um só: {fmt_int(um)} ({fmt_pct(um, escolas)})",
            *textwrap.wrap(f"níveis: {niveis}", width=LARGURA, subsequent_indent=" " * 8),
        ]
