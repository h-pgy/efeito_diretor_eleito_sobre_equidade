"""Utilitário para resolver caminhos de arquivos e diretórios."""

from pathlib import Path


def resolve_path(base: str | Path, *subdirs: str, filename: str | None = None) -> Path:
    """Junta `base` com N subdiretórios e, opcionalmente, um nome de arquivo.

    Cria o diretório (e os intermediários) se ainda não existir. Não cria o
    arquivo: só devolve o caminho completo até ele.

    Exemplo:
        resolve_path(DATA_DIR, "saeb", "2019", filename="TS_ALUNO_5EF.csv")
        -> <DATA_DIR>/saeb/2019/TS_ALUNO_5EF.csv
    """
    directory = Path(base).joinpath(*subdirs)
    directory.mkdir(parents=True, exist_ok=True)
    return directory / filename if filename else directory
