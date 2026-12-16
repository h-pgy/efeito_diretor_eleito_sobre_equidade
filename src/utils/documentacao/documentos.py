"""Lista os documentos que acompanham os microdados de uma fonte/ano."""

from pathlib import Path

import pandas as pd

from src.utils.documentacao._texto import normalizar
from src.utils.paths import Fonte, microdados_path

# Palavras (sem acento) no caminho do arquivo -> categoria. A primeira que bater vence.
_CATEGORIAS: list[tuple[str, str]] = [
    ("dicionario", "dicionario"),
    ("tabelas auxiliares", "dicionario"),
    ("leia-me", "metodologia"),
    ("leia_me", "metodologia"),
    ("nota tecnica", "metodologia"),
    ("nota informativa", "metodologia"),
    ("relatorio", "metodologia"),
    ("amostragem", "metodologia"),
    ("registro_de_alteracoes", "metodologia"),
    ("filtros", "metodologia"),
    ("portaria", "normativo"),
    ("questionario", "questionario"),
    ("cadastro_", "questionario"),
    ("escala", "escala_proficiencia"),
    ("matriz", "matriz_referencia"),
    ("input", "input_leitura"),
    ("planilhas de resultados", "resultados_agregados"),
]


def _categoria(relativo: Path) -> str:
    alvo = normalizar(relativo.as_posix())
    for chave, categoria in _CATEGORIAS:
        if chave in alvo:
            return categoria
    return "outro"


def listar_documentos(fonte: Fonte | str, ano: int) -> pd.DataFrame:
    """Todos os arquivos da pasta de microdados fora de `DADOS/`, com categoria.

    Ignora arquivos temporários do Office (`~$...`). Colunas: `categoria`,
    `pasta`, `arquivo`, `extensao`, `caminho` (absoluto).
    """
    raiz = microdados_path(fonte, ano)
    linhas = []
    for caminho in sorted(raiz.rglob("*")):
        relativo = caminho.relative_to(raiz)
        if not caminho.is_file() or relativo.parts[0].upper() == "DADOS":
            continue
        if caminho.name.startswith("~$"):
            continue
        linhas.append(
            {
                "categoria": _categoria(relativo),
                "pasta": relativo.parent.as_posix(),
                "arquivo": caminho.name,
                "extensao": caminho.suffix.lower(),
                "caminho": str(caminho),
            }
        )
    return pd.DataFrame(linhas)
