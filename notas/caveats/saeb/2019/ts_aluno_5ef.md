# SAEB 2019: TS_ALUNO_5EF

- **Arquivo:** `microdados_saeb_2019/DADOS/TS_ALUNO_5EF.csv` (~870 MB)
- **Loader:** `SaebDispatch(2019).alunos()` -> `AlunosSaeb2019`
- **Dicionário:** `python -m src.utils.documentacao dicionario saeb 2019 TS_ALUNO_5EF`
- **Unidade (uma linha = ...):** um aluno do 5º ano. `ID_ALUNO` é único (2.581.685 linhas).
- **Formato:** separado por vírgula; `"."` marca resposta ausente no questionário (o loader já lê `"."` como NA).

## Caveats

### 1. Nomes no dicionário diferem dos do CSV

- **Status:** tratado em `src/utils/documentacao/dicionario.py` (`_casar_com_csv`), só para a consulta ao dicionário
- **O que é:** 43 variáveis têm grafia diferente no dicionário e no CSV. Exemplos: `TX_RESP_Q003a` no dicionário é `TX_RESP_Q003A` no CSV; `TX_RESP_BLOCO_1_LP` é `TX_RESP_BLOCO1_LP`; `ID_ESCOLA1` é `ID_ESCOLA` com a chamada da nota de rodapé 1 colada.
- **Impacto no estudo:** `usecols` com o nome do dicionário falha. Use sempre o nome do CSV (coluna `variavel` do utilitário).

### 2. Alunos sem proficiência

- **Status:** tratado em `FiltroFezProvaMT` (`src/pipeline/tratamento/filtro/saeb/ano_2019/filtros/`); falta checar se a perda se concentra em pobres
- **O que é:** 385.744 alunos (14,9%) têm `IN_PROFICIENCIA_MT = 0` e `PROFICIENCIA_MT_SAEB` vazio. Todos os que têm `IN_PROFICIENCIA_MT = 1` têm nota. Ausentes na prova de MT: 378.041 (`IN_PRESENCA_MT = 0`).
- **Recorte (SP, municipal):** 369.166 alunos, 319.953 com proficiência em MT.
- **Impacto no estudo:** o Y é a proficiência em MT; quem não tem nota sai da amostra.
- **Flags que não batem:** no recorte, 265 alunos têm `IN_PROFICIENCIA_MT = 1` (com nota) e `IN_PREENCHIMENTO_MT = 0` ("prova não preenchida"). A flag de proficiência considera itens de LP e MT ("no mínimo três itens respondidos no caderno de LP e MT", dicionário), o que pode explicar a diferença.
- **Como tratar:** exigir `IN_PRESENCA_MT == 1`, `IN_PREENCHIMENTO_MT == 1` e `IN_PROFICIENCIA_MT == 1` (as três), o que tira também os 265 incoerentes: ficam 319.688 alunos no recorte. Reportar a perda e checar se ela se concentra em alunos pobres.

### 3. Códigos de escola e município mascarados (começam com 6)

- **Status:** tratado em `FiltroEscolaIdentificada`; falta comparar as escolas mascaradas com as demais
- **O que é:** escolas que não cumpriram os critérios de divulgação ou que só participaram da parte amostral têm códigos fictícios (começam com "6"). O código é o mesmo em todas as bases do SAEB 2019, mas não existe no Censo.
- **Evidência:** nota de rodapé 1 da aba no dicionário; Leia-me, seção 6. 211.295 alunos com escola mascarada.
- **Recorte (SP, municipal):** 14.779 alunos em 268 escolas mascaradas.
- **Impacto no estudo:** esses alunos cruzam com `TS_DIRETOR`, mas não com o Censo. Saem da amostra quando o tratamento vier do Censo.
- **Como tratar:** filtrar antes do INSE (o θ é estimado só na amostra final), não no merge; reportar a perda; ver se as escolas mascaradas diferem das demais (ex.: tamanho, já que o mascaramento depende de taxa de participação).

### 4. Parte amostral, pesos e consistência com o Censo

- **Status:** decidido para pesos (não usar); aberto para `IN_SITUACAO_CENSO`
- **O que é:** a base junta a parte censitária e a amostral. `IN_AMOSTRA = 1` em 32.466 alunos. Segundo o Leia-me (seção 7), os pesos (`PESO_ALUNO_MT`) servem à expansão para UF, região e país, e não recebem peso os alunos de escolas que não atingiram o número mínimo de alunos após a consistência com o Censo 2019. `IN_SITUACAO_CENSO = 0` (não consistente com o Censo) em 9.342 alunos.
- **Impacto no estudo:** decidir se o modelo usa pesos e se exclui alunos da amostra ou não consistentes com o Censo.
- **Recorte (SP, municipal):** `IN_AMOSTRA = 0` em todos os 369.166 alunos: nenhum vem da parte amostral. Entre os 319.953 com proficiência em MT, 319.847 têm `PESO_ALUNO_MT`, com média 1,09, mediana 1,06 e máximo 19,6. Os pesos aqui não são amostrais; são ajustes de não resposta para que os totais batam com o Censo (nota técnica do INSE 2019, p. 8, descreve o mesmo para o peso do INSE nas públicas).
- **Como tratar:** decidido: sem pesos no modelo (dados censitários das públicas; o modelo estima relações dentro da amostra, não totais populacionais). Possível robustez com `PESO_ALUNO_MT`.

### 5. Não resposta no questionário (insumo do INSE)

- **Status:** tratado em `FiltroPreencheuQuestionario` e `FiltroItensInse` (mínimo de 8 respostas válidas nos 15 itens do INSE, critério do INEP); falta reportar a perda por grupo
- **O que é:** `IN_PREENCHIMENTO_QUESTIONARIO = 0` em 392.908 alunos (15,2%).
- **Impacto no estudo:** o θ do INSE replicado sai do questionário; quem não respondeu não tem θ e, portanto, não tem a variável `Pobre`.
- **Como tratar:** definir tratamento de faltantes; reportar a perda por grupo.

### 6. Não há informação de deficiência do aluno

- **Status:** aberto
- **O que é:** a tabela não tem nenhuma variável de deficiência, transtorno do espectro autista ou altas habilidades. O Leia-me só cita o atendimento especializado na aplicação, sem variável correspondente.
- **Evidência:** `python -m src.utils.documentacao buscar saeb 2019 "deficien|necessidade|habilidade|autis" --tabela TS_ALUNO_5EF` não acha nada; Leia-me, p. 8.
- **Impacto no estudo:** não dá para controlar deficiência (em especial intelectual) no nível do aluno. O Censo tem a informação (`MATRICULA`, `IN_DEF_INTELECTUAL` etc.), mas o `ID_ALUNO` do Censo não cruza com o do SAEB (`notas/caveats/censo_escolar/2019/matricula_sudeste.md`, caveat 3).
- **Como tratar:** sem controle de deficiência no modelo principal. Em robustez, usar a proporção de alunos com deficiência no 5º ano da escola (agregada da `MATRICULA`) como controle de nível 2.

### 7. "Não sei" na escolaridade dos pais e respostas "*"

- **Status:** tratado em `FiltroItensInse` (contam como resposta não válida); na raça, `*` vira `is_raca_nao_declarada` em `TratamentoAlunosSaeb2019`; nos itens do INSE, `*` e o `F` dos pais viram NA em `TratamentoAlunosSaeb2019`
- **O que é:** nos itens do questionário, além do `"."` (lido como NA), aparece `"*"`, que não é categoria de resposta no dicionário (provavelmente marcação dupla ou inválida; o Leia-me 2019 não explica). Na escolaridade da mãe (`TX_RESP_Q004`) e do pai (`TX_RESP_Q005`), a opção `F` é "Não sei", e o INEP a trata como faltante no INSE.
- **Evidência (recorte SP municipal, 369.166 alunos):** `TX_RESP_Q004` = `F` em 165.828 alunos e `*` em 7.144; `TX_RESP_Q009A` = `*` em 7.353; `TX_RESP_Q002` (raça) = `*` em 3.416.
- **Impacto no estudo:** o "Não sei" é a resposta mais comum sobre a mãe. Conta contra o mínimo de 8 itens válidos e vira faltante na estimação do INSE. Na raça, `*` conta como não declarada (junto com F e NA).
- **Como tratar:** `*` é faltante em todos os itens; `F` é faltante só em `Q004` e `Q005` (lista em `ITENS_INSE_NAO_SEI`, `src/pipeline/extracao/data_loader/saeb/ano_2019/colunas.py`).
