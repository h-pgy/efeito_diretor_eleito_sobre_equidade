"""Filtros de linhas dos alunos do SAEB 2019, um por arquivo."""

from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_consistente_censo import (
    FiltroConsistenteCenso,
)
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_escola_identificada import (
    FiltroEscolaIdentificada,
)
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_fez_prova_mt import FiltroFezProvaMT
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_itens_inse import FiltroItensInse
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_preencheu_questionario import (
    FiltroPreencheuQuestionario,
)

__all__ = [
    "FiltroConsistenteCenso",
    "FiltroEscolaIdentificada",
    "FiltroFezProvaMT",
    "FiltroItensInse",
    "FiltroPreencheuQuestionario",
]
