"""Merge de 2019: alunos do SAEB + escolas, gestor e matrícula do Censo Escolar."""

import pandas as pd

from src.pipeline.merge.base import BaseMerge, TabelaEscola
from src.pipeline.tratamento.variaveis.censo.ano_2019.mapeamento_colunas import (
    ESCOLAS,
    GESTOR,
    MATRICULA,
)
from src.pipeline.tratamento.variaveis.saeb.ano_2019.mapeamento_colunas import ALUNOS


class MergeBaseEstudo2019(BaseMerge):
    """Monta a base do estudo de 2019: um aluno do SAEB por linha, com as variáveis da escola.

    Recebe no construtor as tabelas de escola já filtradas e tratadas, e os
    alunos (`TratamentoAlunosSaeb2019`) no `__call__`. Ordem e perdas
    esperadas em `notas/metodologia/merges.md`:

    1. `escolas` (`TratamentoEscolasCenso2019`): funciona como filtro de
       elegibilidade; sai o aluno de escola fora dos critérios (caveat 4 de
       `escolas.md`).
    2. `gestor` (`TratamentoGestorCenso2019`): traz o tratamento; sai o
       aluno de escola sem diretor, com dois diretores ou com diretor de
       acesso "Outro" (caveats 2, 3 e 4 de `gestor.md`).
    3. `matricula` (`AgregacaoMatriculaCenso2019`): tamanho da escola e
       média de alunos por turma de 5º ano.

    Exemplo:
        merge = MergeDispatch(2019).base_estudo(escolas=esc, gestor=ges, matricula=mat)
        base = merge(alunos)
    """

    PAPEIS_ALUNOS = ALUNOS
    TABELAS = (
        TabelaEscola("escolas", ESCOLAS, "Censo ESCOLAS: elegibilidade e controles da escola"),
        TabelaEscola("gestor", GESTOR, "Censo GESTOR: forma de acesso e escolaridade do diretor"),
        TabelaEscola("matricula", MATRICULA, "Censo MATRICULA agregada: tamanho da escola e da turma"),
    )

    def __init__(
        self,
        escolas: pd.DataFrame,
        gestor: pd.DataFrame,
        matricula: pd.DataFrame,
        verbose: bool = True,
    ):
        super().__init__({"escolas": escolas, "gestor": gestor, "matricula": matricula}, verbose=verbose)
