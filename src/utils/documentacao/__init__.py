"""Leitura da documentação dos microdados (dicionários, Leia-me, notas técnicas).

A estrutura das pastas e das planilhas muda entre fontes e anos, então nada
aqui assume caminhos fixos: os arquivos são localizados por padrão de nome
fora da pasta `DADOS`.

Uso pela linha de comando: `python -m src.utils.documentacao --help`.
"""

from src.utils.documentacao.dicionario import (
    abas_dicionario,
    buscar_variavel,
    ler_dicionario,
    localizar_dicionarios,
)
from src.utils.documentacao.documentos import listar_documentos
from src.utils.documentacao.pdf import buscar_pdf, ler_pdf

__all__ = [
    "abas_dicionario",
    "buscar_pdf",
    "buscar_variavel",
    "ler_dicionario",
    "ler_pdf",
    "listar_documentos",
    "localizar_dicionarios",
]
