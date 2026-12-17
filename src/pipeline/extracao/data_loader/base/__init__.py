"""Bases abstratas do data_loader: o contrato dos loaders."""

from src.pipeline.extracao.data_loader.base.base_loader import CHUNKSIZE_PADRAO, BaseLoader

__all__ = ["CHUNKSIZE_PADRAO", "BaseLoader"]
