# SAEB 2019: TS_DIRETOR

- **Arquivo:** `microdados_saeb_2019/DADOS/TS_DIRETOR.csv`
- **Loader:** `SaebDispatch(2019).diretor()` -> `DiretorSaeb2019`
- **Dicionário:** `python -m src.utils.documentacao dicionario saeb 2019 TS_DIRETOR`
- **Unidade (uma linha = ...):** um questionário de diretor respondido (não uma escola; ver caveat 1).
- **Tamanho:** 74.176 linhas x 262 colunas.
- **Uso no estudo:** fora do pipeline principal (decidido em 2026-12-17; ver `notas/metodologia/merges.md`). Loader e `FiltrosDiretorSaeb2019` ficam prontos para análises de mecanismo.
- **Formato:** separado por vírgula; resposta ausente vem como campo vazio (não como `"."`, como em `TS_ALUNO_5EF`).

## Caveats

### 1. `ID_ESCOLA` não é único: há escolas com mais de um questionário

- **Status:** tratado em `FiltroEscolaDiretorUnico`, no orquestrador `FiltrosDiretorSaeb2019`: a escola com mais de um questionário sai inteira (decidido em 2026-12-16)
- **O que é:** 847 escolas aparecem mais de uma vez (837 com duas linhas, 10 com três; 1.704 linhas ao todo). Nenhuma linha repetida é idêntica, e as respostas divergem já nas primeiras perguntas (Q002 difere em 730 das 847 escolas). Todas essas linhas têm `IN_PREENCHIMENTO_QUESTIONARIO = 1`.
- **Evidência:** contagem com `df.ID_ESCOLA.duplicated(keep=False)`. O Leia-me (seção "Questionário do Diretor") diz que o questionário foi eletrônico e que o diretor se identificava por CPF + código INEP da escola, então duas pessoas podem ter respondido pela mesma escola.
- **Recorte (SP, municipal):** 4.981 linhas para 4.927 escolas: 53 escolas repetidas (52 com duas linhas, 1 com três).
- **Impacto no estudo:** um merge com alunos por `ID_ESCOLA` duplica os alunos dessas escolas. Variáveis de escola (nível 2) ficam ambíguas.
- **Como tratar:** decidido descartar as escolas duplicadas (todas as linhas delas). No recorte, o filtro roda depois dos de escola mascarada e de questionário preenchido e tira 107 linhas de 53 escolas: ficam 4.410 escolas, uma linha cada. Alternativas descartadas: escolher uma linha (ex.: mais tempo na escola, Q006/Q007) ou agregar. Vale checar no Censo (`GESTOR.CSV`) se essas escolas têm mais de um gestor com `TP_CARGO_GESTOR = 1`. Ligado à questão 3 de `notas/metodologia/questoes_metodologicas.md` ("regra para escolas com mais de um gestor").

### 2. Não há pergunta sobre a forma de acesso ao cargo

- **Status:** aberto (decide a fonte do tratamento)
- **O que é:** o questionário do diretor de 2019 não pergunta como o diretor chegou ao cargo (eleição, indicação, concurso). A busca por "elei", "indica" e "concurso" no dicionário da aba só acha falsos positivos ("indicador", Q165).
- **Evidência:** `python -m src.utils.documentacao buscar saeb 2019 "elei|indica|concurso" --tabela TS_DIRETOR`. Fora desta tabela, só `TS_SECRETARIO_MUNICIPAL` (Q048: critérios da rede para escolher diretores, "Consulta pública/eleição").
- **Impacto no estudo:** em 2019 o tratamento (eleito, concursado ou indicado) tem que vir do Censo Escolar, `GESTOR.CSV`, variável `TP_TIPO_ACESSO_CARGO`. A nota metodológica (questão 3) cita o SAEB como fonte alternativa: em 2019 não é.
- **Como tratar:** usar o Censo para o tratamento; `TS_SECRETARIO_MUNICIPAL` pode servir como checagem no nível da rede.

### 3. Códigos de escola e município mascarados (começam com 6)

- **Status:** tratado em `FiltroEscolaIdentificada` (`src/pipeline/tratamento/filtro/saeb/ano_2019/filtros/`), no orquestrador `FiltrosDiretorSaeb2019`
- **O que é:** códigos de escola e município que começam com "6" são fictícios. A escola mascarada tem os dois códigos trocados, e o código fictício é o mesmo em todas as bases do SAEB 2019, mas não existe no Censo.
- **Evidência:** nota de rodapé 2 da aba `TS_DIRETOR` no dicionário; Leia-me, seção 6 ("Mascaramento das bases"). 10.760 linhas mascaradas no total.
- **Recorte (SP, municipal):** 253 escolas mascaradas, com `ID_UF` e `ID_DEPENDENCIA_ADM` ainda válidos.
- **Impacto no estudo:** essas escolas cruzam com `TS_ALUNO_5EF`, mas não com o Censo. Sem Censo, ficam sem tratamento (forma de acesso do diretor) em 2019.
- **Como tratar:** perda inevitável no cruzamento com o Censo. Reportar quantas escolas e alunos saem por isso.

### 4. "Não" e "em branco" são indistinguíveis em perguntas de checkbox

- **Status:** aberto (só importa se usarmos essas perguntas)
- **O que é:** nas perguntas marcadas com "Não¹" no dicionário, a resposta B ("Não") inclui quem deixou em branco, porque o aplicativo apresentou as opções como checkboxes.
- **Evidência:** nota de rodapé 1 da aba `TS_DIRETOR`. Ex.: Q131, Q133, Q175 a Q182, Q233.
- **Impacto no estudo:** "Não" nessas perguntas é "não marcou", não uma negativa. Só afeta controles tirados delas.
- **Como tratar:** interpretar como "não marcou"; evitar usá-las como controle sem checar essa nota.

### 5. 6.290 questionários não preenchidos

- **Status:** tratado em `FiltroPreencheuQuestionario`, no orquestrador `FiltrosDiretorSaeb2019`
- **O que é:** `IN_PREENCHIMENTO_QUESTIONARIO = 0` em 6.290 linhas (8,5%): a escola está na base, mas as respostas estão vazias.
- **Recorte (SP, municipal):** 223 linhas com `IN_PREENCHIMENTO_QUESTIONARIO = 0` (12 delas em escolas mascaradas). A flag bate com as respostas: nenhuma linha com 0 tem alguma `TX_RESP_*` preenchida, e nenhuma com 1 está toda vazia. Entre as preenchidas, o número de respostas não vazias vai de 140 a 249 (mediana 211, de 253 perguntas), e não há `"*"`.
- **Fluxo no recorte (`FiltrosDiretorSaeb2019`):** 4.981 linhas → 4.728 sem escola mascarada → 4.517 com questionário preenchido (4.463 escolas) → 4.410 sem escola com mais de um questionário (caveat 1).
- **Impacto no estudo:** controles de diretor ficam ausentes para essas escolas. Não afeta o tratamento, que vem do Censo (caveat 2).
- **Como tratar:** filtrar ou tratar como faltante, se usarmos variáveis desta tabela.

### 6. Não há escolaridade do diretor

- **Status:** contornado (usar o Censo)
- **O que é:** o bloco de perfil do questionário (Q001 a Q033) traz cor/raça, tempo como professor e como diretor, horas de trabalho e autoavaliação de preparo, mas nenhuma pergunta de escolaridade ou pós-graduação.
- **Evidência:** `python -m src.utils.documentacao buscar saeb 2019 "escolaridade|graduação|especializa|mestrado" --tabela TS_DIRETOR` só acha falsos positivos (formação de turmas, formação continuada da escola).
- **Impacto no estudo:** o controle de escolaridade do diretor tem que vir do Censo, `GESTOR.CSV`: `TP_ESCOLARIDADE`, `IN_ESPECIALIZACAO`, `IN_MESTRADO`, `IN_DOUTORADO`, `IN_POS_NENHUM`.
- **Como tratar:** tirar do `GESTOR`, da mesma linha de diretor que define o tratamento (assim a regra para escolas com dois diretores vale para os dois).
