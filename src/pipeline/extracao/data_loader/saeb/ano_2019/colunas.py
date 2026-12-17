"""Colunas que os loaders do SAEB 2019 leem por padrão (`CsvLoader.COLUNAS`).

Ficam fora dos arquivos dos loaders de propósito: o cache guarda a tabela
inteira e não depende desta lista, e o hash do cache é o do arquivo `.py` do
loader. Assim, mudar uma lista aqui não refaz o cache.

Critérios de escolha: `notas/metodologia/questoes_metodologicas.md` e os
caveats de cada tabela.
"""

# Os 15 itens do INSE 2019 (nota técnica do INEP, Quadro 1), com os nomes do
# CSV do 5º ano. Usados pelo loader, pelo filtro de itens válidos e, depois,
# pela estimação do INSE.
ITENS_INSE: tuple[str, ...] = (
    "TX_RESP_Q004",  # escolaridade da mãe
    "TX_RESP_Q005",  # escolaridade do pai
    "TX_RESP_Q009A",  # geladeira
    "TX_RESP_Q009C",  # computador
    "TX_RESP_Q009D",  # quartos
    "TX_RESP_Q009E",  # televisão
    "TX_RESP_Q009F",  # banheiro
    "TX_RESP_Q009G",  # carro
    "TX_RESP_Q010B",  # wi-fi
    "TX_RESP_Q010D",  # mesa para estudar
    "TX_RESP_Q010E",  # garagem
    "TX_RESP_Q010F",  # micro-ondas
    "TX_RESP_Q010G",  # aspirador
    "TX_RESP_Q010H",  # máquina de lavar
    "TX_RESP_Q010I",  # freezer
)

# Itens do INSE em que "F" ("Não sei") não é resposta válida (o INEP trata
# como faltante).
ITENS_INSE_NAO_SEI: tuple[str, ...] = ("TX_RESP_Q004", "TX_RESP_Q005")

ALUNOS: tuple[str, ...] = (
    # Chaves
    "ID_ALUNO",
    "ID_ESCOLA",  # = CO_ENTIDADE do Censo
    "ID_TURMA",
    "ID_MUNICIPIO",  # = CO_MUNICIPIO do Censo
    # Recorte e contexto
    "ID_UF",
    "ID_DEPENDENCIA_ADM",
    "ID_AREA",  # 1 = capital (robustez sem a capital)
    "ID_LOCALIZACAO",
    # Y e validade da prova
    "PROFICIENCIA_MT_SAEB",
    "ERRO_PADRAO_MT_SAEB",
    "IN_PRESENCA_MT",
    "IN_PREENCHIMENTO_MT",
    "IN_PROFICIENCIA_MT",  # 1 = respondeu ao menos 3 itens; tem nota
    "IN_SITUACAO_CENSO",
    "IN_AMOSTRA",  # só para documentar (0 em todo o recorte SP municipal)
    # Raça
    "TX_RESP_Q002",
    # Questionário e os 15 itens do INSE
    "IN_PREENCHIMENTO_QUESTIONARIO",
    *ITENS_INSE,
)
