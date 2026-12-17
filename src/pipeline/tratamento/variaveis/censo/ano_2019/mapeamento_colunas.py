"""Mapeamento de colunas do tratamento de variáveis do Censo Escolar 2019: o papel de cada coluna da saída.

Um dicionário por tabela, `{Papel: colunas}`, com os nomes da saída (já em
snake_case). O `BaseTratamento` confere que a saída tem exatamente estas
colunas, cada uma com um papel só, e imprime o mapa ao terminar. Para
recuperar depois:

    from src.pipeline.tratamento.variaveis.censo.ano_2019.mapeamento_colunas import GESTOR
    GESTOR[Papel.TRATAMENTO]

Mesma ideia do `colunas.py` dos loaders: a configuração fica fora da classe.
"""

from src.pipeline.tratamento.variaveis.base.papel import Papel

# Bases: diretor indicado (is_eleito e is_concursado falsos) e diretor sem
# superior completo (is_graduacao e is_pos_graduacao falsos).
GESTOR: dict[Papel, tuple[str, ...]] = {
    Papel.CHAVE: ("id_escola",),  # CO_ENTIDADE (base/chaves.py)
    Papel.TRATAMENTO: ("is_eleito", "is_concursado"),
    Papel.CONTROLE: ("is_graduacao", "is_pos_graduacao"),
}
