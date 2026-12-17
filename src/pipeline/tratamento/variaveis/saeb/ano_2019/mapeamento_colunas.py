"""Mapeamento de colunas do tratamento de variáveis do SAEB 2019: o papel de cada coluna da saída.

Um dicionário por tabela, `{Papel: colunas}`, com os nomes da saída (já em
snake_case). O `BaseTratamento` confere que a saída tem exatamente estas
colunas, cada uma com um papel só, e imprime o mapa ao terminar. Para
recuperar depois (ex.: as colunas do INSE na TRI):

    from src.pipeline.tratamento.variaveis.saeb.ano_2019.mapeamento_colunas import ALUNOS
    ALUNOS[Papel.INSE]

Mesma ideia do `colunas.py` dos loaders: a configuração fica fora da classe.
"""

from src.pipeline.tratamento.variaveis.base.papel import Papel
from src.pipeline.tratamento.variaveis.saeb.ano_2019.recodificacao_inse import NOMES_INSE

ALUNOS: dict[Papel, tuple[str, ...]] = {
    Papel.CHAVE: ("id_aluno", "id_escola", "id_turma", "id_municipio"),
    Papel.Y: ("proficiencia_mt_saeb",),
    Papel.CONTROLE: ("is_capital", "is_preto_pardo_indigena", "is_raca_nao_declarada"),
    Papel.INSE: tuple(NOMES_INSE.values()),
}
