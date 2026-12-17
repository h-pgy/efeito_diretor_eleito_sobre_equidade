"""Filtros de linhas das tabelas do Censo Escolar 2019, um por arquivo."""

from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_acesso_classificavel import (
    ACESSOS_CLASSIFICAVEIS,
    FiltroAcessoClassificavel,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_acesso_informado import (
    FiltroAcessoInformado,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_cargo_diretor import (
    FiltroCargoDiretor,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_em_funcionamento import (
    FiltroEmFuncionamento,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_escola_regular import (
    FiltroEscolaRegular,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_escola_um_diretor import (
    FiltroEscolaUmDiretor,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_fora_localizacao_diferenciada import (
    FiltroForaLocalizacaoDiferenciada,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_fora_unidade_prisional import (
    FiltroForaUnidadePrisional,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_matricula_escolarizacao import (
    ATENDIMENTOS_ESCOLARIZACAO,
    FiltroMatriculaEscolarizacao,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_nao_educacao_indigena import (
    FiltroNaoEducacaoIndigena,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_oferece_anos_iniciais import (
    FiltroOfereceAnosIniciais,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_sp_municipal import (
    FiltroSpMunicipal,
)
from src.pipeline.tratamento.filtro.censo.ano_2019.filtros.filtro_vinculo_secretaria_educacao import (
    FiltroVinculoSecretariaEducacao,
)

__all__ = [
    "ACESSOS_CLASSIFICAVEIS",
    "ATENDIMENTOS_ESCOLARIZACAO",
    "FiltroAcessoClassificavel",
    "FiltroAcessoInformado",
    "FiltroCargoDiretor",
    "FiltroEmFuncionamento",
    "FiltroEscolaRegular",
    "FiltroEscolaUmDiretor",
    "FiltroForaLocalizacaoDiferenciada",
    "FiltroForaUnidadePrisional",
    "FiltroMatriculaEscolarizacao",
    "FiltroNaoEducacaoIndigena",
    "FiltroOfereceAnosIniciais",
    "FiltroSpMunicipal",
    "FiltroVinculoSecretariaEducacao",
]
