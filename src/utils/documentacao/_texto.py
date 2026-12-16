"""Normalização de texto para comparar nomes sem acento nem caixa."""

import math
import unicodedata


def normalizar(texto: object) -> str:
    """Minúsculas, sem acentos e sem espaços nas pontas. NaN/None vira ""."""
    if texto is None or (isinstance(texto, float) and math.isnan(texto)):
        return ""
    sem_acento = (
        unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    )
    return sem_acento.lower().strip()
