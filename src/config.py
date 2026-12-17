"""Configurações globais do projeto."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
ORIGINAL_DATA_DIR = DATA_DIR / "original_data"
CACHE_DIR = DATA_DIR / "cache"
