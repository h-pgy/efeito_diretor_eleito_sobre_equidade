"""Composição socioeconômica da escola em 2019: INSE médio e proporção de pobres."""

import pandas as pd

from src.pipeline.features.ano_2019.mapeamento_colunas import (
    COMPOSICAO_ESCOLA,
    POBREZA_INSE,
    THETA_INSE,
)
from src.pipeline.features.base import BaseFeature
from src.pipeline.features.exceptions import ValorInvalidoError
from src.pipeline.tratamento.variaveis.base import Papel
from src.utils.formatacao import fmt_int

_INSE = THETA_INSE[Papel.INSE][-1]
(_POBRE,) = POBREZA_INSE[Papel.TRATAMENTO]
_MEDIO, _PROP = COMPOSICAO_ESCOLA[Papel.CONTROLE]


class ComposicaoEscola2019(BaseFeature):
    """INSE médio e proporção de pobres de cada escola (2019).

    Roda depois da `PobrezaInse2019`, porque a proporção de pobres depende do
    corte. Separa o efeito de ser pobre do efeito de estudar numa escola
    pobre (decomposição de Mundlak; `questoes_metodologicas.md`, §6). As
    duas colunas saem; qual entra no modelo é decidido na modelagem.

    - `inse_medio_escola`: média do `inse` dos alunos da escola na amostra.
    - `prop_pobres_escola`: proporção de alunos com `is_pobre` na escola.
    - As médias incluem o próprio aluno (média do cluster, como no Mundlak),
      e usam só os alunos do 5º ano que estão na amostra, não a escola toda.
    - `inse` e `is_pobre` não podem ter NA (`ValorInvalidoError`).

    Exemplo:
        FeaturesDispatch(2019).composicao_escola()(base)
    """

    colunas = (_INSE, _POBRE)
    criadas = COMPOSICAO_ESCOLA
    descricao = (
        "Composição da escola: INSE médio e proporção de pobres, entre os alunos "
        "da amostra (incluindo o próprio aluno)"
    )

    def calcular(self, df: pd.DataFrame) -> pd.DataFrame:
        faltando = {c: int(df[c].isna().sum()) for c in self.colunas if df[c].isna().any()}
        if faltando:
            raise ValorInvalidoError(f"{type(self).__name__}: colunas com NA: {faltando}")
        grupos = df.groupby(self.CHAVE_ESCOLA)
        df[_MEDIO] = grupos[_INSE].transform("mean").to_numpy(dtype="float64")
        df[_PROP] = grupos[_POBRE].transform("mean").to_numpy(dtype="float64")
        return df

    def detalhes(self, saida: pd.DataFrame) -> list[str]:
        escolas = saida.drop_duplicates(self.CHAVE_ESCOLA)
        n = saida.groupby(self.CHAVE_ESCOLA).size()
        linhas = [f"alunos por escola na amostra: mediana {n.median():g} · mín {n.min()} · máx {fmt_int(int(n.max()))}"]
        for coluna in (_MEDIO, _PROP):
            q = escolas[coluna].quantile([0, 0.25, 0.5, 0.75, 1])
            linhas.append(
                f"{coluna} (escolas): mín {q[0]:.2f} · p25 {q[0.25]:.2f} · mediana {q[0.5]:.2f}"
                f" · p75 {q[0.75]:.2f} · máx {q[1]:.2f}"
            )
        return linhas
