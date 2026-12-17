"""Exceções do subpacote `tratamento.variaveis`.

Por convenção do projeto, as classes de erro de um subpacote ficam todas
aqui, em `exceptions.py` (exceção à regra de uma classe por arquivo).
"""


class TratamentoInvalidoError(TypeError):
    """Um tratamento de variáveis não respeita o contrato de `BaseTratamento`.

    Aparece quando a subclasse não declara o `TIPO`, quando `tratar` devolve
    algo que não é DataFrame, quando uma recodificação mexe nas linhas
    (remove, acrescenta ou reordena; tirar linha é papel dos filtros) ou
    quando uma agregação devolve chave repetida.
    """


class CodigoInesperadoError(ValueError):
    """Uma coluna tem códigos fora dos previstos no dicionário de dados.

    Aparece quando uma recodificação encontra um valor (ou NA) que o
    mapeamento não cobre. Melhor parar do que recodificar errado em silêncio.
    """

    def __init__(self, coluna: str, inesperados: list[object], esperados: list[object]) -> None:
        self.coluna = coluna
        self.inesperados = inesperados
        self.esperados = esperados
        super().__init__(f"{coluna}: códigos inesperados {inesperados}; esperados {esperados}")


class PapeisInvalidosError(ValueError):
    """A saída de um tratamento não bate com os papéis declarados para a tabela.

    Aparece quando uma coluna da saída não tem papel, quando um papel aponta
    para uma coluna que não saiu ou quando uma coluna tem mais de um papel.
    Os papéis ficam em `<fonte>/ano_XXXX/mapeamento_colunas.py`.
    """
