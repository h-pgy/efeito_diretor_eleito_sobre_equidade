"""Tratamentos de variáveis do Censo Escolar 2019 (recodificações e agregações)."""

from src.pipeline.tratamento.variaveis.censo.ano_2019.escolas import TratamentoEscolasCenso2019
from src.pipeline.tratamento.variaveis.censo.ano_2019.gestor import TratamentoGestorCenso2019
from src.pipeline.tratamento.variaveis.censo.ano_2019.matricula import AgregacaoMatriculaCenso2019

__all__ = ["AgregacaoMatriculaCenso2019", "TratamentoEscolasCenso2019", "TratamentoGestorCenso2019"]
