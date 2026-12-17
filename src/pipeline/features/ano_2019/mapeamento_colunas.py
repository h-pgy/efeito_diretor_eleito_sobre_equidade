"""Mapeamento de colunas das features de 2019: o papel de cada coluna criada.

Um dicionário por feature, `{Papel: colunas criadas}`. A `BaseFeature`
confere que a saída tem essas colunas e `papeis(...)` atualiza o mapa da
base (`merge.papeis`) com elas. Para recuperar depois:

    from src.pipeline.features.ano_2019.mapeamento_colunas import RAZOES_POR_ALUNO
    RAZOES_POR_ALUNO[Papel.CONTROLE]

Mesma ideia do `mapeamento_colunas.py` do tratamento: a configuração fica
fora da classe.
"""

from src.pipeline.tratamento.variaveis.base.papel import Papel

# Razões por aluno da escola (RazoesPorAluno2019). Substituem os absolutos
# `qt_desktop_aluno` e `qt_prof_pedagogia`, que saem da base.
RAZOES_POR_ALUNO: dict[Papel, tuple[str, ...]] = {
    Papel.CONTROLE: ("desktops_por_aluno", "prof_pedagogia_por_aluno"),
}
