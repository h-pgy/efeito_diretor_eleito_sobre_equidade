"""Exceções do subpacote `utils.nomes_colunas`.

Por convenção do projeto, as classes de erro de um subpacote ficam todas
aqui, em `exceptions.py` (exceção à regra de uma classe por arquivo).
"""


class ColunasDuplicadasError(ValueError):
    """Duas ou mais colunas ficariam com o mesmo nome depois de padronizadas.

    Ex.: `ID_ESCOLA` e `id_escola` no mesmo DataFrame viram ambas
    `id_escola`. Renomear em silêncio deixaria colunas repetidas.
    """

    def __init__(self, colisoes: dict[str, list[str]]):
        self.colisoes = colisoes
        detalhe = "; ".join(f"{novo} <- {originais}" for novo, originais in colisoes.items())
        super().__init__(f"Colunas com o mesmo nome depois de padronizar: {detalhe}")
