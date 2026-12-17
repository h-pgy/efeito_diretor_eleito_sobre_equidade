"""Colunas que os loaders do Censo Escolar 2019 leem por padrão (`CsvLoader.COLUNAS`).

Ficam fora dos arquivos dos loaders de propósito: o cache guarda a tabela
inteira e não depende desta lista, e o hash do cache é o do arquivo `.py` do
loader. Assim, mudar uma lista aqui não refaz o cache.

Critérios de escolha: `notas/metodologia/questoes_metodologicas.md` e os
caveats de cada tabela.
"""

ESCOLAS: tuple[str, ...] = (
    # Chaves
    "CO_ENTIDADE",  # = ID_ESCOLA do SAEB
    "CO_MUNICIPIO",
    # Rede e situação (o recorte é feito na limpeza, não na leitura)
    "CO_UF",
    "TP_DEPENDENCIA",
    "TP_SITUACAO_FUNCIONAMENTO",
    # Elegibilidade (filtros de FiltrosEscolasCenso2019)
    "IN_REGULAR",
    "IN_COMUM_FUND_AI",
    "IN_VINCULO_SECRETARIA_EDUCACAO",
    "IN_VINCULO_SEGURANCA_PUBLICA",
    "IN_VINCULO_SECRETARIA_SAUDE",
    "IN_VINCULO_OUTRO_ORGAO",
    "IN_EDUCACAO_INDIGENA",
    "IN_LOCAL_FUNC_PRISIONAL_SOCIO",
    "IN_LOCAL_FUNC_SOCIOEDUCATIVO",
    "IN_LOCAL_FUNC_UNID_PRISIONAL",
    # Contexto
    "TP_LOCALIZACAO",
    "TP_LOCALIZACAO_DIFERENCIADA",
)

GESTOR: tuple[str, ...] = (
    # Chaves
    "CO_ENTIDADE",
    "ID_GESTOR",
    "CO_MUNICIPIO",
    # Recorte
    "CO_UF",
    "TP_DEPENDENCIA",
    "TP_CARGO_GESTOR",  # 1 = diretor
    # Tratamento e checagem
    "TP_TIPO_ACESSO_CARGO",
    "TP_TIPO_CONTRATACAO",
    # Escolaridade do diretor (o SAEB 2019 não pergunta)
    "TP_ESCOLARIDADE",
    "IN_ESPECIALIZACAO",
    "IN_MESTRADO",
    "IN_DOUTORADO",
    "IN_POS_NENHUM",
)

# Fora do modelo principal; fica para robustez (proporção de alunos com
# deficiência no 5º ano da escola). Só entra agregada por escola: o ID_ALUNO
# do Censo não cruza com o do SAEB.
MATRICULA: tuple[str, ...] = (
    # Chaves e recorte
    "CO_ENTIDADE",
    "ID_ALUNO",
    "ID_MATRICULA",
    "ID_TURMA",
    "CO_UF",
    "TP_DEPENDENCIA",
    # Quem conta
    "TP_ETAPA_ENSINO",  # 18 = 5º ano
    "TP_TIPO_ATENDIMENTO_TURMA",  # tirar atividade complementar e AEE
    "IN_REGULAR",
    "IN_ESPECIAL_EXCLUSIVA",
    # Deficiência
    "IN_NECESSIDADE_ESPECIAL",
    "IN_DEF_INTELECTUAL",
    "IN_DEF_MULTIPLA",
    "IN_AUTISMO",
    "IN_SUPERDOTACAO",
)
