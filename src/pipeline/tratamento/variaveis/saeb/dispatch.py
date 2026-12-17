"""Dispatch do tratamento de variáveis do SAEB: devolve o tratamento de cada tabela para o ano escolhido."""

from typing import Any

from src.pipeline.base import BaseDispatch
from src.pipeline.tratamento.variaveis.base import BaseTratamento
from src.pipeline.tratamento.variaveis.saeb.ano_2019 import TratamentoAlunosSaeb2019


class SaebTratamentoDispatch(BaseDispatch[BaseTratamento]):
    """Factory dos tratamentos de variáveis do SAEB.

    Para registrar um ano: criar a classe em `ano_XXXX/<tabela>.py`
    (ex.: `TratamentoAlunosSaeb2019(BaseTratamento)`) e acrescentar uma
    linha no registro da tabela:

        _ALUNOS: dict[int, type[BaseTratamento]] = {
            2019: TratamentoAlunosSaeb2019,
        }

    O `TS_DIRETOR` não tem tratamento: fica fora do pipeline
    (`notas/metodologia/merges.md`).
    """

    FONTE = "SAEB"
    ETAPA = "tratamento"
    ANOS = (2019, 2023)

    _ALUNOS: dict[int, type[BaseTratamento]] = {
        2019: TratamentoAlunosSaeb2019,
    }

    def alunos(self, **kwargs: Any) -> BaseTratamento:
        """Tratamento das variáveis dos alunos (`TS_ALUNO_5EF`)."""
        return self._resolve(self._ALUNOS, "alunos", **kwargs)
