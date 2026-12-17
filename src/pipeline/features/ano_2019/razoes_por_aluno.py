"""Razões por aluno da escola em 2019: desktops e profissionais de apoio pedagógico."""

import numpy as np
import pandas as pd

from src.pipeline.features.ano_2019.mapeamento_colunas import RAZOES_POR_ALUNO
from src.pipeline.features.base import BaseFeature
from src.pipeline.features.exceptions import ValorInvalidoError
from src.pipeline.tratamento.variaveis.base import Papel
from src.utils.formatacao import fmt_int

# Absoluto (do tratamento da ESCOLAS) → razão por aluno (criada aqui).
_RAZOES: dict[str, str] = dict(
    zip(("qt_desktop_aluno", "qt_prof_pedagogia"), RAZOES_POR_ALUNO[Papel.CONTROLE], strict=True)
)
_DENOMINADOR = "n_alunos"


class RazoesPorAluno2019(BaseFeature):
    """Desktops e profissionais de apoio pedagógico por aluno da escola (2019).

    Espera a base do estudo (`MergeBaseEstudo2019`): um aluno por linha,
    com as colunas da `ESCOLAS` e da `MATRICULA` já juntadas.

    - `desktops_por_aluno` = `qt_desktop_aluno` ÷ `n_alunos`.
      `QT_DESKTOP_ALUNO` no Censo já é "desktops para uso dos alunos".
    - `prof_pedagogia_por_aluno` = `qt_prof_pedagogia` ÷ `n_alunos`.
      `QT_PROF_PEDAGOGIA` é onde está o coordenador pedagógico;
      `QT_PROF_COORDENADOR` ficou fora no tratamento (caveat 8 de
      `escolas.md`).
    - O denominador é o total de alunos de escolarização da escola, em todas
      as etapas (`n_alunos`, da `MATRICULA`), não só os do 5º ano
      (`questoes_metodologicas.md`, §6).
    - A conta é feita no nível da escola e depois volta para os alunos. As
      colunas de entrada têm que ser constantes dentro da escola, e
      `n_alunos` tem que ser > 0 e sem NA (`ValorInvalidoError`).
    - Quantitativo NA (88888 do Censo, que virou NA no tratamento) dá razão
      NA: o descarte desses casos é decidido na modelagem, não aqui.
    - Os absolutos (`qt_desktop_aluno`, `qt_prof_pedagogia`) saem da base.
      `n_alunos` fica: é o controle de tamanho da escola.
    - As razões saem em `float64`, com NaN no lugar de NA.

    Exemplo:
        FeaturesDispatch(2019).razoes_por_aluno()(base)
    """

    colunas = (_DENOMINADOR, *_RAZOES)
    criadas = RAZOES_POR_ALUNO
    descartadas = tuple(_RAZOES)
    descricao = (
        "Desktops e profissionais de apoio pedagógico por aluno da escola "
        "(÷ n_alunos, no nível da escola); descarta os absolutos"
    )

    def calcular(self, df: pd.DataFrame) -> pd.DataFrame:
        escolas = self._por_escola(df, self.colunas)
        self._validar_denominador(escolas[_DENOMINADOR])
        for absoluto, razao in _RAZOES.items():
            valores = escolas[absoluto] / escolas[_DENOMINADOR]
            valores = pd.Series(
                valores.to_numpy(dtype="float64", na_value=np.nan), index=escolas.index
            )
            df[razao] = df[self.CHAVE_ESCOLA].map(valores).to_numpy(dtype="float64")
        return df.drop(columns=list(self.descartadas))

    def _validar_denominador(self, n_alunos: pd.Series) -> None:
        invalidas = n_alunos[n_alunos.isna() | (n_alunos <= 0)]
        if not invalidas.empty:
            raise ValorInvalidoError(
                f"{type(self).__name__}: {fmt_int(len(invalidas))} escolas com '{_DENOMINADOR}' NA ou ≤ 0 "
                f"(ex.: {invalidas.index[:5].tolist()}); a razão por aluno não existe"
            )
