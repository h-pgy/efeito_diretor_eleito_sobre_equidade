"""Filtros de linhas das tabelas do SAEB 2019 (alunos e diretor), um por arquivo."""

from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_consistente_censo import (
    FiltroConsistenteCenso,
)
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_escola_diretor_unico import (
    FiltroEscolaDiretorUnico,
)
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_escola_identificada import (
    FiltroEscolaIdentificada,
)
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_fez_prova_mt import FiltroFezProvaMT
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_itens_inse import FiltroItensInse
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_preencheu_questionario import (
    FiltroPreencheuQuestionario,
)
from src.pipeline.tratamento.filtro.saeb.ano_2019.filtros.filtro_sp_municipal import FiltroSpMunicipal

__all__ = [
    "FiltroConsistenteCenso",
    "FiltroEscolaDiretorUnico",
    "FiltroEscolaIdentificada",
    "FiltroFezProvaMT",
    "FiltroItensInse",
    "FiltroPreencheuQuestionario",
    "FiltroSpMunicipal",
]
