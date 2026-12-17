# Censo Escolar 2019: ESCOLAS

- **Arquivo:** `DADOS/ESCOLAS.CSV` (delimitado por `|`)
- **Loader:** `CensoDispatch(2019).escolas()` -> `EscolasCenso2019`
- **Dicionário:** `python -m src.utils.documentacao dicionario censo_escolar 2019 escola`
- **Unidade (uma linha = ...):** escola (`CO_ENTIDADE` é único: verificado)
- **Tamanho:** 228.521 linhas x 234 colunas. Municipais de SP (`CO_UF == 35`, `TP_DEPENDENCIA == 3`): 13.695.

## Caveats

### 1. Variáveis nulas para escolas paralisadas, extintas ou faltantes

- **Status:** tratado em `src/pipeline/tratamento/filtro/censo/ano_2019/filtros/filtro_em_funcionamento.py:FiltroEmFuncionamento` (só escolas ativas; nenhuma das variáveis usadas tem NA no recorte)
- **O que é:** fora as variáveis de identificação, status e território, todas as variáveis da tabela só valem para escolas ativas (`TP_SITUACAO_FUNCIONAMENTO == 1`) e não faltantes (`TP_FALTANTE == 0`). Nas demais, elas vêm nulas.
- **Evidência:** nota de rodapé (2) da aba "Tabela de Escola" do dicionário. Entre as municipais de SP: 12.939 ativas, 627 paralisadas e 129 extintas no ano.
- **Impacto no estudo:** NA em controles de escola (infraestrutura etc.) que não vem de não resposta. As escolas do SAEB devem ser todas ativas, mas convém conferir no join.
- **Como tratar:** filtrar as escolas ativas antes de usar os controles de escola.

### 2. Código 88888 em quantitativos de profissionais

- **Status:** tratado em `src/pipeline/tratamento/variaveis/censo/ano_2019/escolas.py:TratamentoEscolasCenso2019` (88888 → NA em `QT_DESKTOP_ALUNO` e `QT_PROF_PEDAGOGIA`)
- **O que é:** nas variáveis `QT_PROF_*`, os valores acima do percentil 99 da razão profissionais/matrícula foram trocados pelo código 88888.
- **Evidência:** nota de rodapé (*) da aba "Tabela de Escola" do dicionário. Vale também para os equipamentos: em `QT_DESKTOP_ALUNO`, 88888 marca mais de 4 equipamentos para cada 3 matrículas. Nas 5.416 escolas de `FiltrosEscolasCenso2019`, há 3 escolas com 88888 em `QT_DESKTOP_ALUNO` e 2 em `QT_PROF_PEDAGOGIA`.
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

### 7. Código 9 ("Não informado") em indicadores `IN_*` e `TP_*`

- **Status:** aberto
- **O que é:** vários indicadores coletados pela primeira vez em 2019 têm a categoria 9 = "Não informado" ao lado de 0/1. Tratar o 9 como número infla médias e somas (a média de `IN_ORGAO_CONSELHO_ESCOLAR` dá 1,70). Outros têm NA por "não aplicável": `IN_BANDA_LARGA` em escolas sem internet e `TP_OCUPACAO_PREDIO_ESCOLAR` em escolas fora de prédio escolar.
- **Evidência:** categorias do dicionário (aba "Tabela de Escola"). Nas 5.416 escolas que saem de `FiltrosEscolasCenso2019`, 31 colunas têm o código 9. Entre elas, `IN_MATERIAL_PED_*` (711 escolas), `IN_ORGAO_*` (533), `IN_ACESSO_INTERNET_COMPUTADOR` e `IN_ACES_INTERNET_DISP_PESSOAIS` (356), `IN_REDES_SOCIAIS` (335), `TP_REDE_LOCAL` (148), `IN_EXAME_SELECAO` (107), `TP_PROPOSTA_PEDAGOGICA` e `IN_ESPACO_*` (105). Ao todo, 1.278 escolas têm 9 em algum `IN_*`. `IN_BANDA_LARGA` é NA nas 778 escolas com `IN_INTERNET == 0`. `TP_OCUPACAO_PREDIO_ESCOLAR` e `IN_PREDIO_COMPARTILHADO` são NA em 22 escolas. Dependências, saneamento e equipamentos (`IN_BIBLIOTECA*`, `IN_QUADRA_*`, `IN_AGUA_*` etc.) não têm 9 nem NA no recorte.
- **Impacto no estudo:** controle ou índice montado com essas colunas sem recodificar fica errado. Tratar o 9 como 0 subestima o que a escola tem.
- **Como tratar:** recodificar o 9 para NA no tratamento de variáveis. Nas de "não aplicável", usar a variável-mãe (`IN_INTERNET` em vez de `IN_BANDA_LARGA`).

### 8. `QT_PROF_COORDENADOR` não é coordenador pedagógico

- **Status:** decidido (não usar; 2026-12-17)
- **O que é:** o dicionário descreve `QT_PROF_COORDENADOR` como "Coordenador(a) de turno/disciplina", o que sugere coordenador de matéria. O questionário diz "Coordenador(a) de turno/disciplinar": é quem cuida da rotina do turno e do comportamento dos alunos. O coordenador pedagógico e o coordenador de área de ensino estão em `QT_PROF_PEDAGOGIA` ("profissionais de apoio e supervisão pedagógica: pedagogo(a), coordenador(a) pedagógico(a), orientador(a) educacional, supervisor(a) escolar e coordenador(a) de área de ensino").
- **Evidência:** `ANEXOS/ANEXO II/Cadastro_Escola.pdf`, p. 4, contra a aba "Tabela de Escola" do dicionário. Nas 5.416 escolas de `FiltrosEscolasCenso2019`, `QT_PROF_COORDENADOR` é zero em 58% e `QT_PROF_PEDAGOGIA`, em 47%.
- **Impacto no estudo:** usar `QT_PROF_COORDENADOR` como apoio pedagógico ao diretor mediria outra coisa.
- **Como tratar:** o apoio pedagógico vem só de `QT_PROF_PEDAGOGIA`, dividido pelo total de alunos da escola (`n_alunos` da `MATRICULA`). `QT_PROF_COORDENADOR` saiu do loader.

### 9. `QT_SALAS_UTILIZADAS` com valores impossíveis

- **Status:** decidido (não usar; 2026-12-17)
- **O que é:** algumas escolas declaram muito mais salas do que turmas. Pelo padrão, parece erro de preenchimento: em várias, as salas "fora do prédio" são um múltiplo exato das salas "dentro" (90 fora e 30 dentro; 84 e 21; 46 e 23). Isso sugere que a mesma sala foi contada uma vez por turno, ou que o total foi digitado no campo errado.
- **Evidência:** nas 5.416 escolas de `FiltrosEscolasCenso2019`, cruzando com as turmas de escolarização da `MATRICULA` (`ID_TURMA` distintos):
  - A mediana é de 1,67 turma por sala (dois turnos), com p1 de 0,5 e p99 de 3,0.
  - 535 escolas têm mais salas que turmas, e 35 têm mais que o dobro.
  - 48 escolas têm mais salas fora do prédio do que dentro.
  - Casos extremos: `35080846` tem 193 salas (todas dentro) para 29 turmas e 858 alunos; `35248551` tem 120 salas (30 dentro, 90 fora) para 25 turmas; `35244880` tem 105 (21 + 84) para 29 turmas.
- **Impacto no estudo:** `qt_salas_utilizadas` entra em número absoluto como dimensão física. Esses valores viram pontos de alavanca no modelo.
- **Como tratar:** `QT_SALAS_UTILIZADAS` saiu do loader. O porte da escola vem do `n_alunos` da `MATRICULA` e o tamanho de turma, da `media_alunos_turma_5ano`. Se a variável voltar, as opções que foram consideradas são estas:
  - marcar como NA as escolas com mais de 2 salas por turma (35 escolas), o que exige cruzar com a `MATRICULA`, depois do merge;
  - usar só `QT_SALAS_UTILIZADAS_DENTRO`, que não resolve a escola de 193 salas;
  - winsorizar no p99.
