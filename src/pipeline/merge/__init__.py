"""Merge: junta as tabelas tratadas de SAEB e Censo na base do estudo (dispatch só por ano)."""

from src.pipeline.merge.base import BaseMerge, PassoMerge, TabelaEscola
from src.pipeline.merge.dispatch import MergeDispatch
from src.pipeline.merge.exceptions import MergeInvalidoError

__all__ = ["BaseMerge", "MergeDispatch", "MergeInvalidoError", "PassoMerge", "TabelaEscola"]
