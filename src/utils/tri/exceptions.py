"""Exceções do subpacote `utils.tri`.

Por convenção do projeto, as classes de erro de um subpacote ficam todas
aqui, em `exceptions.py` (exceção à regra de uma classe por arquivo).
"""


class ModeloNaoAjustadoError(RuntimeError):
    """Um atributo ou o `transform` foi pedido antes do `fit`."""


class RespostasInvalidasError(ValueError):
    """A matriz de respostas não serve para o GRM.

    Aparece quando a matriz não é bidimensional, tem valor não inteiro, tem
    linha sem nenhuma resposta, tem item com menos de duas categorias ou
    com categoria vazia no meio (o mirt colapsaria a categoria e os índices
    da posteriori desalinhariam), ou quando, no `transform`, os itens ou as
    categorias não batem com os calibrados.
    """


class AjusteInvalidoError(RuntimeError):
    """O ajuste do mirt terminou, mas o resultado não é confiável.

    Aparece quando o EM não convergiu ou quando o θ sai invertido (correlação
    negativa com o escore bruto dos itens).
    """
