"""Exceções do subpacote `features`.

Por convenção do projeto, as classes de erro de um subpacote ficam todas
aqui, em `exceptions.py` (exceção à regra de uma classe por arquivo).
"""


class FeatureInvalidaError(TypeError):
    """Uma feature não respeita o contrato de `BaseFeature`.

    Aparece quando `calcular` devolve algo que não é DataFrame, quando mexe
    nas linhas (remove, acrescenta ou reordena), quando uma coluna criada
    já existia na entrada ou não saiu, quando uma coluna descartada ficou ou
    quando alguma outra coluna sumiu ou apareceu.
    """


class ValorInvalidoError(ValueError):
    """Os dados de entrada de uma feature não permitem calculá-la.

    Aparece, por exemplo, quando o denominador de uma razão é NA ou ≤ 0, ou
    quando uma variável da escola não é constante dentro da escola. Melhor
    parar do que calcular errado em silêncio.
    """
