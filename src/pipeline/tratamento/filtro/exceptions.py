"""Exceções do subpacote `tratamento.filtro`.

Por convenção do projeto, as classes de erro de um subpacote ficam todas
aqui, em `exceptions.py` (exceção à regra de uma classe por arquivo).
"""


class FiltroInvalidoError(TypeError):
    """Um filtro não respeita o contrato de `BaseFiltroTratamento`.

    Aparece quando se registra no orquestrador algo que não é filtro, ou
    quando um filtro devolve algo que não é um recorte de linhas do
    DataFrame que recebeu (outro tipo, colunas alteradas, linhas novas).
    """
