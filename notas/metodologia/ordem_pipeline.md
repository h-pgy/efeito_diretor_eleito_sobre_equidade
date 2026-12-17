# Ordem do pipeline

Decidido em 2026-12-17. Cada etapa recebe um `DataFrame` e devolve um `DataFrame`.

1. **Loaders** (`extracao/data_loader/`), por fonte e ano.
2. **Filtros** (`tratamento/filtro/`), por fonte e ano: só tiram linhas.
3. **Tratamento de variáveis** (`tratamento/variaveis/`), por fonte e ano, tabela por tabela, **antes do merge**. Só recodificações que não dependem da amostra final:
   - `GESTOR`: `TP_TIPO_ACESSO_CARGO` → eleito / concursado / indicado (regra das categorias mistas: questão 3 de `questoes_metodologicas.md`); escolaridade do diretor.
   - `TS_ALUNO_5EF`: raça; os 15 itens do INSE recodificados no padrão do INEP (questão 4).
   - `ESCOLAS`: localização, infraestrutura.
   - A saída sai com as colunas em snake_case minúsculo (`ID_ESCOLA` → `id_escola`).
   - Por que antes do merge: o resultado é o mesmo, mas os códigos mudam entre 2019 e 2023, e aqui o tratamento ainda tem o dispatch por fonte e ano. Depois do merge as colunas estão misturadas e com prefixo.
4. **Merge** (alunos + escolas + gestor), roteiro em `merges.md`. **Dispatch só por ano** (não por fonte, porque junta fontes): uma classe por ano, que recebe as tabelas de escola e de gestor no construtor e os alunos no `__call__`, e guarda o relatório de perdas.
5. **Features da amostra final**, depois do merge, porque dependem de quem ficou:
   - θ do INSE por TRI (`mirt`): estimado sobre a amostra do estudo. Antes do merge entrariam alunos que saem depois (escolas mascaradas, fora da elegibilidade, sem diretor ou com dois), e a referência da escala mudaria.
   - Corte de pobreza (vem do θ).
   - Composição da escola: INSE médio ou proporção de pobres (Mundlak).
6. **Modelos:** OLS, depois o multinível com slope aleatório para `Pobre`.

## Exceção: tamanho da escola

Não calcular na base final: ela só tem alunos que fizeram a prova e responderam itens suficientes do questionário, e a não resposta mudaria o "tamanho". Contar os alunos (ou turmas) do 5º ano na tabela de alunos **antes dos filtros de aluno** (ao menos antes dos de questionário) e levar a contagem como variável da escola.
