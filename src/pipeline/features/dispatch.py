"""Dispatch das features: devolve a feature do ano escolhido (só por ano, porque a base já junta as fontes)."""

from typing import Any

from src.pipeline.base import BaseDispatch
from src.pipeline.features.ano_2019 import RazoesPorAluno2019
from src.pipeline.features.base import BaseFeature


class FeaturesDispatch(BaseDispatch[BaseFeature]):
    """Factory das features da base do estudo, por ano.

    Depois do merge há uma tabela só (SAEB e Censo juntos), então não há
    pacote por fonte: um subpacote por ano (`ano_XXXX/`) e um método por
    feature. Para registrar um ano numa feature: criar a classe em
    `ano_XXXX/` e acrescentar uma linha no registro dela.

    Exemplo:
        razoes = FeaturesDispatch(2019).razoes_por_aluno()
        base = razoes(base)
        papeis = razoes.papeis(merge.papeis)
    """

    FONTE = "Features da base do estudo"
    ETAPA = "feature"
    ANOS = (2019, 2023)

    _RAZOES_POR_ALUNO: dict[int, type[BaseFeature]] = {
        2019: RazoesPorAluno2019,
    }

    def razoes_por_aluno(self, **kwargs: Any) -> BaseFeature:
        """Desktops e profissionais de apoio pedagógico por aluno da escola. Kwargs: `verbose`."""
        return self._resolve(self._RAZOES_POR_ALUNO, "razoes_por_aluno", **kwargs)
