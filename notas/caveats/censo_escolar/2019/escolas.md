# Censo Escolar 2019: ESCOLAS

- **Arquivo:** `DADOS/ESCOLAS.CSV` (delimitado por `|`)
- **Loader:** `CensoDispatch(2019).escolas()` -> `EscolasCenso2019`
- **Dicionário:** `python -m src.utils.documentacao dicionario censo_escolar 2019 escola`
- **Unidade (uma linha = ...):** escola (`CO_ENTIDADE` é único: verificado)
- **Tamanho:** 228.521 linhas x 234 colunas. Municipais de SP (`CO_UF == 35`, `TP_DEPENDENCIA == 3`): 13.695.

## Caveats

### 1. Variáveis nulas para escolas paralisadas, extintas ou faltantes

- **Status:** aberto
- **O que é:** fora as variáveis de identificação, status e território, todas as variáveis da tabela só valem para escolas ativas (`TP_SITUACAO_FUNCIONAMENTO == 1`) e não faltantes (`TP_FALTANTE == 0`). Nas demais, elas vêm nulas.
- **Evidência:** nota de rodapé (2) da aba "Tabela de Escola" do dicionário. Entre as municipais de SP: 12.939 ativas, 627 paralisadas e 129 extintas no ano.
- **Impacto no estudo:** NA em controles de escola (infraestrutura etc.) que não vem de não resposta. As escolas do SAEB devem ser todas ativas, mas convém conferir no join.
- **Como tratar:** filtrar as escolas ativas antes de usar os controles de escola.

### 2. Código 88888 em quantitativos de profissionais

- **Status:** aberto
- **O que é:** nas variáveis `QT_PROF_*`, os valores acima do percentil 99 da razão profissionais/matrícula foram trocados pelo código 88888.
- **Evidência:** nota de rodapé (*) da aba "Tabela de Escola" do dicionário.
- **Impacto no estudo:** se algum `QT_PROF_*` entrar como controle, o 88888 vira um outlier enorme.
- **Como tratar:** tratar o 88888 como NA, ou como categoria "extremo", na limpeza.

### 3. Variáveis de gestão democrática não devem entrar como controle

- **Status:** decidido (não usar como controle)
- **O que é:** `IN_ORGAO_CONSELHO_ESCOLAR`, `IN_ORGAO_GREMIO_ESTUDANTIL` (e, em geral, os `IN_ORGAO_*`) medem órgãos colegiados da escola.
- **Evidência:** argumento causal, não empírico: a eleição de diretor faz parte do mesmo pacote de gestão democrática. Conselho e grêmio tendem a ser consequência ou mediadores do tratamento, não confundidores.
- **Impacto no estudo:** controlar por eles absorveria parte do efeito do diretor eleito (controle ruim).
- **Como tratar:** fora dos controles. Podem servir em análise de mecanismo, separada do modelo principal.

### 4. Localização diferenciada: assentamento, terra indígena e quilombo

- **Status:** decidido (excluir)
- **O que é:** `TP_LOCALIZACAO_DIFERENCIADA` vale 0 (não diferenciada), 1 (assentamento), 2 (terra indígena) ou 3 (comunidade remanescente de quilombo).
- **Evidência:** entre as municipais de SP ativas, 36 em assentamento, 4 em terra indígena e 20 em quilombo. No SAEB 2019 (alunos com nota de MT), 12 escolas e 272 alunos: 11 escolas em assentamento (237 alunos) e 1 em quilombo (35).
- **Impacto no estudo:** são escolas pobres e rurais, então a exclusão tira alguns alunos pobres da amostra. Por outro lado, são contextos muito específicos (ex.: assentamentos do MST), que não se comparam com o resto da rede.
- **Como tratar:** `FiltroForaLocalizacaoDiferenciada` mantém só `== 0` (decisão de 2026-12-17). Registrar a perda no fluxo da amostra.

### 5. `IN_ESPECIAL_EXCLUSIVA` não identifica escola especial

- **Status:** decidido (não filtrar)
- **O que é:** o indicador vale 1 quando a escola tem **ao menos uma** turma exclusiva de educação especial, e não quando é uma escola especial.
- **Evidência:** dicionário (aba "Tabela de Escola"). No SAEB 2019, 32 escolas municipais de SP com `IN_ESPECIAL_EXCLUSIVA == 1` têm, em média, 80 alunos de 5º ano com nota (2.572 no total): são escolas comuns.
- **Impacto no estudo:** filtrar por esse indicador tiraria escolas regulares sem motivo.
- **Como tratar:** não usar como filtro. O critério de escola comum é `IN_COMUM_FUND_AI == 1`.

### 6. Local de funcionamento: exigir prédio escolar tira anexos

- **Status:** decidido (excluir só unidade prisional e socioeducativa)
- **O que é:** os `IN_LOCAL_FUNC_*` não são exclusivos entre si. Exigir `IN_LOCAL_FUNC_PREDIO_ESCOLAR == 1` e nenhum outro local, como fazia o notebook antigo, tira escolas regulares.
- **Evidência:** 15 escolas do SAEB 2019 (685 alunos) sairiam: 7 funcionam em salas de outra escola (anexos), 4 em "outros" e 4 em prédio escolar mais galpão. Os três indicadores de unidade prisional ou socioeducativa valem 0 em todas as municipais de SP.
- **Como tratar:** `FiltroForaUnidadePrisional` tira só as escolas com `IN_LOCAL_FUNC_UNID_PRISIONAL`, `IN_LOCAL_FUNC_PRISIONAL_SOCIO` ou `IN_LOCAL_FUNC_SOCIOEDUCATIVO` igual a 1. Em 2019 não tira nenhuma, mas deixa o critério explícito.
- **Nota:** `TP_FALTANTE`, citado na nota (2) do dicionário, não existe no CSV de 2019.
