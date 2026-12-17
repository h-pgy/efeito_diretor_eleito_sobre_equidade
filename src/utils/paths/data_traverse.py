"""Resolve o caminho absoluto dos dados originais por fonte e ano.

Estrutura esperada em `data/original_data`:

    original_data/
        <ano>/
            saeb/
                microdados_saeb_<ano>/DADOS/...
            censo_escolar/
                microdados_educacao_basica_<ano>/DADOS/...

Os loaders usam este módulo para não montar caminhos na mão.
"""

from enum import StrEnum
from pathlib import Path

from src.config import CACHE_DIR, ORIGINAL_DATA_DIR
from src.utils.paths.generic_paths import resolve_path


class Fonte(StrEnum):
    """Fontes de dados; o valor é o nome da pasta em `original_data/<ano>/`."""

    SAEB = "saeb"
    CENSO = "censo_escolar"


def original_data_path(fonte: Fonte | str, ano: int) -> Path:
    """Pasta da fonte no ano: `original_data/<ano>/<fonte>`.

    Exemplo:
        original_data_path(Fonte.SAEB, 2019)
        -> <ROOT>/data/original_data/2019/saeb
    """
    return resolve_path(ORIGINAL_DATA_DIR, str(ano), Fonte(fonte).value)


def microdados_path(fonte: Fonte | str, ano: int) -> Path:
    """Pasta descompactada dos microdados (`microdados_*`) da fonte no ano.

    O nome dessa pasta muda entre fontes e anos (ex.: `microdados_saeb_2019`,
    `microdados_educacao_basica_2019`), então ela é localizada pelo prefixo.
    Ignora o `.zip`.
    """
    base = original_data_path(fonte, ano)
    candidatas = [p for p in base.glob("microdados_*") if p.is_dir()]
    if len(candidatas) != 1:
        raise FileNotFoundError(
            f"Esperava exatamente uma pasta microdados_* descompactada em {base}, "
            f"encontrei {len(candidatas)}: {[p.name for p in candidatas]}"
        )
    return candidatas[0]


def dados_path(fonte: Fonte | str, ano: int, filename: str | None = None) -> Path:
    """Pasta `DADOS` dos microdados (ou um arquivo dentro dela, se `filename`).

    Exemplo:
        dados_path(Fonte.SAEB, 2019, "TS_ALUNO_5EF.csv")
        -> <ROOT>/data/original_data/2019/saeb/microdados_saeb_2019/DADOS/TS_ALUNO_5EF.csv
    """
    return resolve_path(microdados_path(fonte, ano), "DADOS", filename=filename)


def cache_path(fonte: Fonte | str, ano: int, filename: str | None = None) -> Path:
    """Pasta de cache da fonte no ano (ou um arquivo dentro dela, se `filename`).

    Espelha `original_data/`: `cache/<ano>/<fonte>`.

    Exemplo:
        cache_path(Fonte.SAEB, 2019)
        -> <ROOT>/data/cache/2019/saeb
    """
    return resolve_path(CACHE_DIR, str(ano), Fonte(fonte).value, filename=filename)
