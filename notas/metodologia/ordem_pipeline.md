# Ordem do pipeline

Decidido em 2026-12-17. Cada etapa recebe um `DataFrame` e devolve um `DataFrame`.

1. **Loaders** (`extracao/data_loader/`), por fonte e ano.
2. **Filtros** (`tratamento/filtro/`), por fonte e ano: só tiram linhas.
3. **Tratamento de variáveis** (`tratamento/variaveis/`), por fonte e ano, tabela por tabela, **antes do merge**. Só recodificações que não dependem da amostra final:
   - `GESTOR`: `TP_TIPO_ACESSO_CARGO` → eleito / concursado / indicado (regra das categorias mistas: questão 3 de `questoes_metodologicas.md`); escolaridade do diretor.
   - `TS_ALUNO_5EF`: raça; os 15 itens do INSE recodificados no padrão do INEP (questão 4).
   - `ESCOLAS`: localização; 88888 → NA nos quantitativos.
   - `MATRICULA`: **agregação** por escola (`TipoTratamento.AGREGACAO`): total de alunos (todas as etapas) e média de alunos por turma de 5º ano. A agregação é a única forma de tratamento que muda as linhas.
   - A saída sai com as colunas em snake_case minúsculo (`ID_ESCOLA` → `id_escola`).
   - Por que antes do merge: o resultado é o mesmo, mas os códigos mudam entre 2019 e 2023, e aqui o tratamento ainda tem o dispatch por fonte e ano. Depois do merge as colunas das fontes estão misturadas.
4. **Merge** (alunos + escolas + gestor), roteiro em `merges.md`. **Dispatch só por ano** (não por fonte, porque junta fontes): uma classe por ano, que recebe as tabelas de escola e de gestor no construtor e os alunos no `__call__`, e guarda o relatório de perdas.
5. **Features da amostra final**, depois do merge, porque dependem de quem ficou:
   - θ do INSE por TRI (`mirt`): estimado sobre a amostra do estudo. Antes do merge entrariam alunos que saem depois (escolas mascaradas, fora da elegibilidade, sem diretor ou com dois), e a referência da escala mudaria. Implementado em `features/ano_2019/theta_inse.py` (`inse_theta`, `inse_theta_se` e `inse`, o θ em média 5 e DP 1 na amostra), sobre o `GradedResponseModel` de `src/utils/tri/`.
   - Níveis e corte de pobreza (vêm do θ): `features/ano_2019/pobreza_inse.py` (`nivel_inse` I a VIII e `is_pobre`, com corte padrão em `inse` < 4, níveis I e II).
   - Composição da escola: INSE médio e proporção de pobres (Mundlak), em `features/ano_2019/composicao_escola.py`. Vem depois do corte, porque a proporção depende dele. As duas saem; a escolha é da modelagem.
   - Ordem: razões por aluno (independente) → θ → pobreza → composição.
   - Razões que juntam tabelas de escola: desktops e profissionais de apoio pedagógico (`QT_PROF_PEDAGOGIA`) por aluno (`ESCOLAS` ÷ `n_alunos` da `MATRICULA`). Não dependem da amostra, mas só existem depois que as tabelas se juntam. Calcular no nível da escola, antes de repetir o valor em cada aluno. Implementado em `features/ano_2019/razoes_por_aluno.py` (`desktops_por_aluno`, `prof_pedagogia_por_aluno`); os absolutos saem da base, e o NA do 88888 vira razão NA, com o descarte decidido na modelagem.
6. **Modelos:** OLS, depois o multinível com slope aleatório para `Pobre`.

## Tamanho da escola

Vem do Censo: `n_alunos` da agregação da `MATRICULA`, total de alunos de escolarização da escola, em todas as etapas (decidido em 2026-12-17). Não sai da base final nem do SAEB: lá só ficam os alunos de 5º ano que fizeram a prova e responderam ao questionário, e a não resposta mudaria o "tamanho".
