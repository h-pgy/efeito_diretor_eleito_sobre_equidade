"""Recodificação dos 15 itens do INSE 2019 no padrão do INEP.

Fonte: nota técnica do INSE 2019 (`notas/referencias/indicador_nivel_socioeconomico_saeb_2019_nota_tecnica (1).pdf`),
Anexo, Tabela 1 e notas. Os códigos são os do INEP, inclusive o início em
0 ou em 1 de cada item, para a replicação ser fiel:

- Q008 e Q009 (mãe e pai; no CSV do 5º ano, Q004 e Q005): 1 não completou
  o 5º ano do EF; 2 EF até o 5º ano; 3 EF completo; 4 EM completo;
  5 superior completo. "Não sei" (F) é faltante.
- Q019 (geladeira): 1 nenhuma ou uma; 2 duas ou mais.
- Q022 a Q024 (quartos, televisão, banheiro): 1 nenhum ou um; 2 dois;
  3 três ou mais.
- Q021 e Q025 (computador, carro): 0 nenhum; 1 um; 2 dois ou mais.
- Q027 a Q034 (wi-fi, mesa, garagem, micro-ondas, aspirador, máquina de
  lavar, freezer): 0 não; 1 sim.

No CSV do 5º ano as alternativas são letras (dicionário do SAEB 2019):
escolaridade A a F; bens de Q009 A nenhum, B 1, C 2, D 3 ou mais; itens de
Q010 A não, B sim. `"*"` (resposta inválida, caveat 7) e NA são faltantes
em todos os itens, como no `FiltroItensInse`.
"""

from src.pipeline.extracao.data_loader.saeb.ano_2019.colunas import (
    ITENS_INSE,
    ITENS_INSE_NAO_SEI,
)

_ESCOLARIDADE = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5}
_NENHUM_OU_UM__DOIS_OU_MAIS = {"A": 1, "B": 1, "C": 2, "D": 2}
_NENHUM_OU_UM__DOIS__TRES_OU_MAIS = {"A": 1, "B": 1, "C": 2, "D": 3}
_NENHUM__UM__DOIS_OU_MAIS = {"A": 0, "B": 1, "C": 2, "D": 2}
_NAO_SIM = {"A": 0, "B": 1}

# Nome novo de cada item, na ordem de `ITENS_INSE`. Comentário: código do
# item na nota técnica.
NOMES_INSE: dict[str, str] = {
    "TX_RESP_Q004": "inse_escolaridade_mae",  # Q008
    "TX_RESP_Q005": "inse_escolaridade_pai",  # Q009
    "TX_RESP_Q009A": "inse_geladeira",  # Q019
    "TX_RESP_Q009C": "inse_computador",  # Q021
    "TX_RESP_Q009D": "inse_quartos",  # Q022
    "TX_RESP_Q009E": "inse_televisao",  # Q023
    "TX_RESP_Q009F": "inse_banheiro",  # Q024
    "TX_RESP_Q009G": "inse_carro",  # Q025
    "TX_RESP_Q010B": "inse_wifi",  # Q027
    "TX_RESP_Q010D": "inse_mesa_estudo",  # Q029
    "TX_RESP_Q010E": "inse_garagem",  # Q030
    "TX_RESP_Q010F": "inse_micro_ondas",  # Q031
    "TX_RESP_Q010G": "inse_aspirador",  # Q032
    "TX_RESP_Q010H": "inse_maquina_lavar",  # Q033
    "TX_RESP_Q010I": "inse_freezer",  # Q034
}

# Letra do CSV → código do INEP.
CODIGOS_INSE: dict[str, dict[str, int]] = {
    "TX_RESP_Q004": _ESCOLARIDADE,
    "TX_RESP_Q005": _ESCOLARIDADE,
    "TX_RESP_Q009A": _NENHUM_OU_UM__DOIS_OU_MAIS,
    "TX_RESP_Q009C": _NENHUM__UM__DOIS_OU_MAIS,
    "TX_RESP_Q009D": _NENHUM_OU_UM__DOIS__TRES_OU_MAIS,
    "TX_RESP_Q009E": _NENHUM_OU_UM__DOIS__TRES_OU_MAIS,
    "TX_RESP_Q009F": _NENHUM_OU_UM__DOIS__TRES_OU_MAIS,
    "TX_RESP_Q009G": _NENHUM__UM__DOIS_OU_MAIS,
    "TX_RESP_Q010B": _NAO_SIM,
    "TX_RESP_Q010D": _NAO_SIM,
    "TX_RESP_Q010E": _NAO_SIM,
    "TX_RESP_Q010F": _NAO_SIM,
    "TX_RESP_Q010G": _NAO_SIM,
    "TX_RESP_Q010H": _NAO_SIM,
    "TX_RESP_Q010I": _NAO_SIM,
}

# Letras que são faltante (e não erro) em cada item.
FALTANTES_INSE: dict[str, frozenset[str]] = {
    item: frozenset({"*", "F"} if item in ITENS_INSE_NAO_SEI else {"*"}) for item in ITENS_INSE
}

if not tuple(NOMES_INSE) == tuple(CODIGOS_INSE) == ITENS_INSE:
    raise RuntimeError("NOMES_INSE e CODIGOS_INSE devem cobrir exatamente ITENS_INSE, na mesma ordem")
