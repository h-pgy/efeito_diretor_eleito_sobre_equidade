"""Dispatch do SAEB: devolve o loader de cada tabela para o ano escolhido."""

from typing import Any

from src.pipeline.base import BaseDispatch
from src.pipeline.extracao.data_loader.base import BaseLoader
from src.pipeline.extracao.data_loader.saeb.ano_2019 import (
    AlunosSaeb2019,
    DiretorSaeb2019,
)


class SaebDispatch(BaseDispatch[BaseLoader]):
    """Factory dos loaders do SAEB.

    Exemplo:
        loader = SaebDispatch(2019).alunos(usecols=["ID_ALUNO", "PROFICIENCIA_MT_SAEB"])
        df = loader()
    """

    FONTE = "SAEB"
    ETAPA = "loader"
    ANOS = (2019, 2023)

    _ALUNOS: dict[int, type[BaseLoader]] = {
        2019: AlunosSaeb2019,
    }

    _DIRETOR: dict[int, type[BaseLoader]] = {
        2019: DiretorSaeb2019,
    }

    def alunos(self, **kwargs: Any) -> BaseLoader:
        """Loader da tabela de alunos (5º ano) do ano escolhido."""
        return self._resolve(self._ALUNOS, "alunos", **kwargs)

    def diretor(self, **kwargs: Any) -> BaseLoader:
        """Loader do questionário do diretor do ano escolhido."""
        return self._resolve(self._DIRETOR, "diretor", **kwargs)
