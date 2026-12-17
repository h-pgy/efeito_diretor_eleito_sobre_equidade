"""Papel de uma variável no estudo (chave, Y, tratamento, controle, INSE)."""

from enum import StrEnum


class Papel(StrEnum):
    """Para que serve cada coluna que sai do tratamento de variáveis.

    A ordem dos membros é a ordem do print do tratamento.

    - CHAVE: identificadores, para os merges e para os níveis do modelo.
    - Y: a variável resposta (proficiência em MT).
    - TRATAMENTO: forma de ingresso do diretor (eleito, concursado, indicado).
    - CONTROLE: controles do modelo.
    - INSE: itens que entram na TRI do INSE, depois do merge.
    """

    CHAVE = "chave"
    Y = "y"
    TRATAMENTO = "tratamento"
    CONTROLE = "controle"
    INSE = "inse"
