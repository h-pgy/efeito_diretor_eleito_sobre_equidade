"""Base da etapa de merge."""

from src.pipeline.merge.base.base_merge import BaseMerge
from src.pipeline.merge.base.passo_merge import PassoMerge
from src.pipeline.merge.base.tabela_escola import TabelaEscola

__all__ = ["BaseMerge", "PassoMerge", "TabelaEscola"]
