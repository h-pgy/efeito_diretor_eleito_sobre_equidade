# Censo Escolar 2019: GESTOR

- **Arquivo:** `DADOS/GESTOR.CSV` (delimitado por `|`)
- **Loader:** `CensoDispatch(2019).gestor()` -> `GestorCenso2019`
- **Dicionário:** `python -m src.utils.documentacao dicionario censo_escolar 2019 gestor`
- **Unidade (uma linha = ...):** vínculo gestor x escola (`ID_GESTOR`, `CO_ENTIDADE` sem duplicatas: verificado)
- **Tamanho:** 187.740 linhas x 83 colunas. Municipais de SP: 13.127 linhas em 12.941 escolas.

## Caveats

### 1. `TP_TIPO_ACESSO_CARGO` só existe para diretores

- **Status:** tratado em `FiltroCargoDiretor` e `FiltroAcessoInformado` (`src/pipeline/tratamento/filtro/censo/ano_2019/filtros/`), no orquestrador `FiltrosGestorCenso2019`
- **O que é:** a tabela traz diretores (`TP_CARGO_GESTOR == 1`) e outros cargos de gestão (`== 2`). A forma de acesso só é preenchida para diretores.
- **Evidência:** crosstab no arquivo: 161.426 diretores, todos com acesso preenchido; 26.314 "outro cargo", todos com NA. O dicionário diz: "Não aplicável quando TP_CARGO_GESTOR igual a 2".
- **Recorte (SP, municipal):** 13.127 linhas; 11.916 diretores, nenhum com acesso vazio; os 1.211 vazios são todos de "outro cargo". `FiltroAcessoInformado` não tira nada em 2019: fica para explicitar a regra e para 2023.
- **Impacto no estudo:** o tratamento tem que vir só das linhas de diretor.
- **Como tratar:** filtrar `TP_CARGO_GESTOR == 1` antes de montar o tratamento.

### 2. Escola com mais de um diretor

- **Status:** tratado em `FiltroEscolaUmDiretor`, no orquestrador `FiltrosGestorCenso2019`: a escola com mais de um diretor sai inteira (decidido em 2026-12-16, como no `TS_DIRETOR` do SAEB)
- **O que é:** algumas escolas têm dois diretores, às vezes com formas de acesso diferentes.
- **Evidência:** entre as municipais de SP, 11.916 diretores; 105 escolas têm 2 diretores (máximo 2) e, em 67 delas, os dois têm `TP_TIPO_ACESSO_CARGO` diferentes.
- **Impacto no estudo:** um join escola -> diretor duplica alunos, e o tratamento fica ambíguo nessas 67 escolas.
- **Como tratar:** decidido excluir as escolas (todas as linhas delas). Alternativa descartada: tratar "algum eleito" como eleito.
- **Fluxo no recorte (`FiltrosGestorCenso2019`):** 13.127 linhas → 11.916 diretores (11.811 escolas) → 11.916 com acesso informado → 11.706 escolas com um diretor só (saem 210 linhas de 105 escolas). Eleitos (5 + 6) passam de 268 para 263. Falta medir quantas dessas 105 escolas têm alunos na amostra do SAEB.

### 3. Escolas ativas sem diretor declarado

- **Status:** tratado em `src/pipeline/merge/ano_2019/base_estudo.py:MergeBaseEstudo2019`: as escolas sem diretor saem na junção com o gestor, e a perda é registrada no `relatorio` do merge (medida em 2026-12-17)
- **O que é:** há escolas municipais ativas de SP sem nenhuma linha de diretor na tabela.
- **Evidência:** 1.130 das 12.939 escolas municipais ativas de SP (`ESCOLAS.CSV`, `TP_SITUACAO_FUNCIONAMENTO == 1`) não aparecem em `GESTOR.CSV` com `TP_CARGO_GESTOR == 1`.
- **Impacto no estudo:** sem tratamento definido, essas escolas saem da amostra. Falta ver quantas estão no SAEB 5º ano (muitas devem ser só de creche ou pré-escola).
- **Como tratar:** medir a perda no join com o SAEB e reportar.
- **Perda medida (2026-12-17):** das 4.321 escolas com alunos elegíveis no SAEB, 221 não têm diretor no `GESTOR` (12.194 alunos, 4,1% dos 299.461). Na mesma junção saem também 34 escolas com dois diretores (2.317 alunos, caveat 2) e 188 cujo único diretor tem acesso "Outro" (13.953 alunos, caveat 4).

### 4. Categorias mistas de acesso ao cargo

- **Status:** tratado (decidido em 2026-12-17). `FiltroAcessoClassificavel`, último filtro de `FiltrosGestorCenso2019`, tira o 7 ("Outro"); `TratamentoGestorCenso2019` (`src/pipeline/tratamento/variaveis/censo/ano_2019/gestor.py`) cria as dummies.
- **O que é:** `TP_TIPO_ACESSO_CARGO` tem 7 categorias: 1 proprietário (só privadas), 2 indicação, 3 seleção + indicação, 4 concurso, 5 eleição, 6 seleção + eleição, 7 outro.
- **Evidência:** dicionário. Diretores municipais de SP: 4 concurso = 6.309; 2 indicação = 3.473; 3 seleção + indicação = 1.335; 7 outro = 531; 6 seleção + eleição = 158; 5 eleição = 110. O formulário do gestor de 2019 (questão 17, `Cadastro_Gestor_Escolar.pdf`) não tem campo para descrever o "Outro", e nem o Leia-me nem as notas informativas falam dele.
- **Impacto no estudo:** poucos eleitos. Nas escolas que têm alunos na amostra do SAEB (4.066 com diretor, antes de tirar o 7): 94 eleitos (5 + 6), em cerca de 30 municípios; um só município (3523909) tem 18 deles.
- **Como tratar:** a etapa de seleção não muda o grupo: quem decide no fim é a gestão (indicado) ou a comunidade (eleito).
  - indicado (base) = 2 + 3; eleito (`is_eleito`, tratamento) = 5 + 6; concursado (`is_concursado`) = 4;
  - 7 sai da amostra: não se sabe o que abrange. O filtro roda depois de `FiltroEscolaUmDiretor`, para que uma escola com dois diretores, um deles "Outro", saia inteira;
  - formas diferentes dentro da mesma rede municipal são esperadas: a regra de provimento muda com o tempo e os diretores que entraram por regras antigas continuam no cargo.
- **Fluxo no recorte:** 11.706 escolas com um diretor → 11.198 sem "Outro" (saem 508). Eleitos: 263; concursados: 6.230.
