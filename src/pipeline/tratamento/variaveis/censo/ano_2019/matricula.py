"""Agregação das matrículas do Censo Escolar 2019 por escola (`MATRICULA_<REGIAO>`)."""

import pandas as pd

from src.pipeline.tratamento.filtro.censo.ano_2019.filtros import ATENDIMENTOS_ESCOLARIZACAO
from src.pipeline.tratamento.variaveis.base import BaseTratamento, TipoTratamento
from src.pipeline.tratamento.variaveis.censo.ano_2019.mapeamento_colunas import MATRICULA
from src.pipeline.tratamento.variaveis.exceptions import CodigoInesperadoError

# TP_ETAPA_ENSINO no dicionário do Censo 2019: 18 = Ensino Fundamental de 9
# anos, 5º ano.
_ETAPA_5_ANO = 18


class AgregacaoMatriculaCenso2019(BaseTratamento):
    """Resume as matrículas do Censo Escolar 2019 numa linha por escola.

    Espera a saída de `FiltrosMatriculaCenso2019`: SP municipal, só
    matrículas de escolarização. Com atividade complementar ou AEE na
    entrada, levanta `CodigoInesperadoError`, porque as contagens sairiam
    infladas.

    - `n_alunos`: alunos distintos (`ID_ALUNO`) da escola, em todas as
      etapas. É o tamanho da escola e o denominador das razões por aluno
      (desktops, apoio pedagógico), calculadas depois do merge, com a
      `ESCOLAS`. Um aluno pode ter mais de uma matrícula de escolarização na
      mesma escola (caveat 2 de `matricula_sudeste.md`), então conta-se
      aluno, não matrícula.
    - `media_alunos_turma_5ano`: média, entre as turmas de 5º ano da escola,
      do número de alunos distintos por turma (`ID_TURMA`). Turma de 5º ano
      é a que tem ao menos uma matrícula com `TP_ETAPA_ENSINO == 18`. Na
      multisseriada (ex.: 4º e 5º anos juntos), contam todos os alunos da
      turma, porque esse é o tamanho real da turma. Turmas de classe
      especial exclusiva entram. Escola sem turma de 5º ano fica com NA (ela
      não tem aluno no SAEB do 5º ano e sai no merge).

    A matrícula só cruza com o SAEB no nível da escola: o `ID_ALUNO` do Censo
    não é o do SAEB (caveat 3 de `matricula_sudeste.md`).

    Exemplo:
        CensoTratamentoDispatch(2019).matricula()(df_matricula_filtrada)
    """

    TIPO = TipoTratamento.AGREGACAO
    colunas = ("CO_ENTIDADE", "ID_ALUNO", "ID_TURMA", "TP_TIPO_ATENDIMENTO_TURMA", "TP_ETAPA_ENSINO")
    papeis = MATRICULA
    UNIDADE = "escolas"
    descricao = "Agrega as matrículas por escola: total de alunos e média de alunos por turma de 5º ano"

    def tratar(self, df: pd.DataFrame) -> pd.DataFrame:
        atendimento = df["TP_TIPO_ATENDIMENTO_TURMA"]
        inesperados = atendimento[~atendimento.isin(ATENDIMENTOS_ESCOLARIZACAO)].unique().tolist()
        if inesperados:
            raise CodigoInesperadoError(
                "TP_TIPO_ATENDIMENTO_TURMA", inesperados, sorted(ATENDIMENTOS_ESCOLARIZACAO)
            )

        n_alunos = df.groupby("CO_ENTIDADE")["ID_ALUNO"].nunique().rename("N_ALUNOS")

        turmas_5ano = df.loc[df["TP_ETAPA_ENSINO"] == _ETAPA_5_ANO, "ID_TURMA"].unique()
        em_turma_5ano = df[df["ID_TURMA"].isin(turmas_5ano)]
        alunos_turma = em_turma_5ano.groupby(["CO_ENTIDADE", "ID_TURMA"])["ID_ALUNO"].nunique()
        media_turma = alunos_turma.groupby(level="CO_ENTIDADE").mean().rename("MEDIA_ALUNOS_TURMA_5ANO")

        # join à esquerda: escola sem turma de 5º ano fica com NA na média
        return n_alunos.to_frame().join(media_turma).reset_index()
