"""Uma tabela de escola que o merge junta aos alunos."""

from collections.abc import Mapping
from dataclasses import dataclass

from src.pipeline.tratamento.variaveis.base import Papel


@dataclass(frozen=True)
class TabelaEscola:
    """Declaração de uma junção do merge: qual tabela, com que papéis e para quê.

    Attributes:
        nome: nome da tabela no construtor do merge (ex.: "escolas").
        papeis: `{Papel: colunas}` da saída do tratamento da tabela (o
            mapeamento de `<fonte>/ano_XXXX/mapeamento_colunas.py`). O merge
            confere que a tabela tem exatamente essas colunas.
        descricao: frase curta do que a junção traz e de quem sai nela.
    """

    nome: str
    papeis: Mapping[Papel, tuple[str, ...]]
    descricao: str = ""
