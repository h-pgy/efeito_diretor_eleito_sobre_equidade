"""Bases abstratas do data_loader: contrato dos loaders e dispatch por ano."""

from src.domain.extracao.data_loader.base.base_dispatch import BaseDispatch
from src.domain.extracao.data_loader.base.base_loader import CHUNKSIZE_PADRAO, BaseLoader

__all__ = ["CHUNKSIZE_PADRAO", "BaseDispatch", "BaseLoader"]
