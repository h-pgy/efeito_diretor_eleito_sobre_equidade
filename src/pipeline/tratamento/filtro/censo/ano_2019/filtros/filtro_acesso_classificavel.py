"""Filtro: diretores com forma de acesso que entra na classificação do tratamento."""

import pandas as pd

from src.pipeline.tratamento.filtro.base import BaseFiltroTratamento

# TP_TIPO_ACESSO_CARGO (dicionário do Censo 2019) que viram indicado (2, 3),
# concursado (4) ou eleito (5, 6). Saem o 7 ("Outro") e o 1 (proprietário,
# só em escola privada). O mapa para as dummies está em
# `variaveis/censo/ano_2019/gestor.py`.
ACESSOS_CLASSIFICAVEIS: frozenset[int] = frozenset({2, 3, 4, 5, 6})


class FiltroAcessoClassificavel(BaseFiltroTratamento):
    """Mantém diretores com forma de acesso indicado, concursado ou eleito.

    O código 7 ("Outro") sai: o formulário de 2019 (questão 17) não tem
    campo para descrevê-lo e a documentação não diz o que ele abrange, então
    não dá para pô-lo em nenhum grupo (caveat 4 de `gestor.md`). O 1
    (proprietário) só existe em escola privada e não aparece no recorte.

    Roda depois de `FiltroEscolaUmDiretor`: uma escola com dois diretores,
    um deles "Outro", continua ambígua e sai inteira, em vez de ficar com o
    diretor que sobrou.
    """

    colunas = ("TP_TIPO_ACESSO_CARGO",)
    descricao = "Mantém diretores indicados, concursados ou eleitos (tira 'Outro')"

    def aplicar(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["TP_TIPO_ACESSO_CARGO"].isin(ACESSOS_CLASSIFICAVEIS)]
