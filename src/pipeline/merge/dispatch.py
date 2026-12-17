"""Dispatch do merge: devolve o merge do ano escolhido (só por ano, porque junta fontes)."""

from typing import Any

from src.pipeline.base import BaseDispatch
from src.pipeline.merge.ano_2019 import MergeBaseEstudo2019
from src.pipeline.merge.base import BaseMerge


class MergeDispatch(BaseDispatch[BaseMerge]):
    """Factory dos merges por ano.

    O merge junta SAEB e Censo, então não há pacote por fonte: um
    subpacote por ano (`ano_XXXX/`). Para registrar um ano: criar a classe
    em `ano_XXXX/base_estudo.py` e acrescentar uma linha no registro:

        _BASE_ESTUDO: dict[int, type[BaseMerge]] = {
            2019: MergeBaseEstudo2019,
        }

    Exemplo:
        merge = MergeDispatch(2019).base_estudo(escolas=esc, gestor=ges, matricula=mat)
        base = merge(alunos)
    """

    FONTE = "Merge SAEB × Censo Escolar"
    ETAPA = "merge"
    ANOS = (2019, 2023)

    _BASE_ESTUDO: dict[int, type[BaseMerge]] = {
        2019: MergeBaseEstudo2019,
    }

    def base_estudo(self, **kwargs: Any) -> BaseMerge:
        """Merge da base do estudo (alunos + escolas, gestor e matrícula). Os kwargs são as tabelas de escola e `verbose`."""
        return self._resolve(self._BASE_ESTUDO, "base_estudo", **kwargs)
