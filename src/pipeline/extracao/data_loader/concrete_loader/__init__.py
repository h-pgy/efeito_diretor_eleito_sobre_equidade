"""Loaders concretos por formato de arquivo: herdam de `BaseLoader` e implementam a leitura.

Os loaders de cada fonte/ano (`saeb/`, `censo/`) herdam daqui e só declaram
fonte, ano, arquivo e opções de leitura.
"""

from src.pipeline.extracao.data_loader.concrete_loader.csv_loader import CsvLoader

__all__ = ["CsvLoader"]
