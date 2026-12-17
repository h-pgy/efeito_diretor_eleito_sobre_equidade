"""Exceções do subpacote `merge`.

Por convenção do projeto, as classes de erro de um subpacote ficam todas
aqui, em `exceptions.py` (exceção à regra de uma classe por arquivo).
"""


class MergeInvalidoError(ValueError):
    """Uma tabela não pode entrar no merge sem duplicar ou misturar dados.

    Aparece quando falta a tabela ou a chave, quando a chave da escola se
    repete numa tabela de escola, quando o tipo da chave difere entre os
    lados, quando o aluno se repete, quando as colunas da tabela não batem
    com o mapeamento de papéis dela ou quando duas tabelas trazem a mesma
    coluna.
    """
