"""Exceções do subpacote `tratamento.variaveis`.

Por convenção do projeto, as classes de erro de um subpacote ficam todas
aqui, em `exceptions.py` (exceção à regra de uma classe por arquivo).
"""


class TratamentoInvalidoError(TypeError):
    """Um tratamento de variáveis não respeita o contrato de `BaseTratamento`.

    Aparece quando `tratar` devolve algo que não é DataFrame ou mexe nas
    linhas (remove, acrescenta ou reordena). Tirar linha é papel dos
    filtros, que rodam antes.
    """
