"""Exceções do subpacote `filtros`.

Por convenção do projeto, as classes de erro de um subpacote ficam todas
aqui, em `exceptions.py` (exceção à regra de uma classe por arquivo).
"""

from collections.abc import Iterable
from difflib import get_close_matches


class ColunaAusenteError(KeyError):
    """O filtro usa uma coluna que não existe nos dados.

    A mensagem lista as colunas ausentes e, para cada uma, nomes parecidos
    entre as disponíveis (útil para erro de digitação ou de caixa).
    """

    def __init__(self, faltando: Iterable[str], disponiveis: Iterable[str]):
        disponiveis = list(disponiveis)
        partes = []
        for col in faltando:
            parecidas = get_close_matches(col, disponiveis, n=3)
            dica = f" (parecidas: {parecidas})" if parecidas else ""
            partes.append(f"'{col}'{dica}")
        self.mensagem = "Colunas do filtro ausentes nos dados: " + ", ".join(partes)
        super().__init__(self.mensagem)

    def __str__(self) -> str:
        return self.mensagem
