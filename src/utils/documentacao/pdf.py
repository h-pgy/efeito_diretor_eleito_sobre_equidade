"""Extração de texto de PDFs da documentação (via `pdftotext`, do poppler)."""

import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd

from src.utils.documentacao._texto import normalizar


def ler_pdf(
    caminho: str | Path, primeira: int | None = None, ultima: int | None = None
) -> str:
    """Texto do PDF, mantendo o layout. Páginas separadas por form feed (\\f).

    Requer o binário `pdftotext` (pacote poppler-utils).
    """
    if shutil.which("pdftotext") is None:
        raise RuntimeError("pdftotext não encontrado: instale poppler-utils.")
    cmd = ["pdftotext", "-layout"]
    if primeira:
        cmd += ["-f", str(primeira)]
    if ultima:
        cmd += ["-l", str(ultima)]
    cmd += [str(caminho), "-"]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def buscar_pdf(caminho: str | Path, termo: str, contexto: int = 2) -> pd.DataFrame:
    """Linhas do PDF que contêm `termo` (sem acento/caixa; aceita regex).

    Colunas: `pagina`, `linha`, `trecho` (a linha com `contexto` linhas antes e depois).
    """
    padrao = re.compile(normalizar(termo))
    resultados = []
    for n_pag, pagina in enumerate(ler_pdf(caminho).split("\f"), start=1):
        linhas = pagina.splitlines()
        for i, linha in enumerate(linhas):
            if padrao.search(normalizar(linha)):
                ini, fim = max(0, i - contexto), i + contexto + 1
                resultados.append(
                    {
                        "pagina": n_pag,
                        "linha": i + 1,
                        "trecho": "\n".join(linhas[ini:fim]),
                    }
                )
    return pd.DataFrame(resultados, columns=["pagina", "linha", "trecho"])
