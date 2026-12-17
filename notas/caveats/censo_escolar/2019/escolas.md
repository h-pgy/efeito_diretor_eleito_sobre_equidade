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
