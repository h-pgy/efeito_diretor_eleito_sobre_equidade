# Como fazer os merges

Guia para montar a base do estudo (aluno no nível 1, escola no nível 2). Baseado no notebook antigo `notas/referencias/05_merge_data.ipynb` (versão nacional, com LP) e nos caveats de cada tabela.

## Chaves

O merge recebe as tabelas já tratadas, com colunas em snake_case minúsculo: a escola chega como `id_escola` dos dois lados (o `CO_ENTIDADE` do Censo é renomeado no tratamento, `variaveis/base/chaves.py`), e o município, como `id_municipio`. Os nomes abaixo são os dos microdados.

| Ligação | SAEB | Censo | Observação |
|---|---|---|---|
| Escola | `ID_ESCOLA` | `CO_ENTIDADE` | Código INEP de 8 dígitos. **Única chave entre SAEB e Censo.** |
| Município | `ID_MUNICIPIO` | `CO_MUNICIPIO` | Código IBGE de 7 dígitos. Para cluster ou 3º nível, não para juntar tabelas. |
| Aluno | `ID_ALUNO` | `ID_ALUNO` | **Não cruzam.** No SAEB é um código próprio, numérico de 8 dígitos (ex.: `34861425`). No Censo é um hash hexadecimal de 32 caracteres (ex.: `2CD712F0670B8A5F7CD524895C8D6C09`). O `ID_ALUNO` do SAEB só serve para checar duplicação dentro do SAEB. |
| Turma | `ID_TURMA` | `ID_TURMA` | Códigos próprios de cada base: não cruzar. |

Consequência: tudo o que vem do Censo entra **no nível da escola**. Informação de aluno do Censo (ex.: deficiência na `MATRICULA`) só entra agregada por escola antes do merge.

## Ordem

A base é o aluno do SAEB; tudo o mais é tabela de escola (uma linha por `CO_ENTIDADE`) juntada a ela.

1. **SAEB alunos** (`TS_ALUNO_5EF`), já limpo: SP, municipal, com `IN_PROFICIENCIA_MT == 1`. Uma linha por `ID_ALUNO`.
2. **+ Censo escolas** (`ESCOLAS`), filtrado por `CensoFiltrosDispatch(2019).escolas()`: municipal de SP, ativa, regular, oferece anos iniciais em classe comum, vinculada só à Secretaria de Educação, fora de localização diferenciada (assentamento, terra indígena, quilombo), não indígena e fora de unidade prisional ou socioeducativa. São 5.416 escolas. Funciona como filtro de elegibilidade: aluno de escola fora dessa lista sai.
3. **+ Censo gestor** (`GESTOR`), reduzido a **uma linha por escola**: sai de `CensoFiltrosDispatch(2019).gestor()`: só `TP_CARGO_GESTOR == 1`, com forma de acesso informada, e as escolas com dois diretores descartadas (caveat 2 de `gestor.md`). Traz o tratamento (`TP_TIPO_ACESSO_CARGO`) e a escolaridade do diretor.
4. **Tamanho da escola** sai do Censo: `n_alunos` da agregação da `MATRICULA` (todas as etapas; decidido em 2026-12-17, antes vinha do SAEB).

A `MATRICULA` do Censo **entra agregada por escola** (decidido em 2026-12-17; em 2026-12-16 tinha ficado fora). `FiltrosMatriculaCenso2019` deixa só as matrículas de escolarização e `AgregacaoMatriculaCenso2019` devolve uma linha por `id_escola`, com `n_alunos` (todas as etapas) e `media_alunos_turma_5ano` (só turmas com 5º ano). Ela junta como as demais tabelas de escola. As razões por aluno (desktops, profissionais) são calculadas depois do merge, porque misturam `ESCOLAS` e `MATRICULA`. A proporção de alunos com deficiência continua só para robustez.

O `TS_DIRETOR` do SAEB **fica fora do pipeline** (decidido em 2026-12-17): não tem forma de acesso nem escolaridade em 2019, que vêm do `GESTOR`, e juntá-lo só tiraria escolas. Loader e filtros continuam no código, fora do notebook, para análises de mecanismo (práticas de gestão) ou controles de diretor. Cuidado com o tempo no cargo, que pode ser consequência da forma de ingresso (controle ruim). Se voltar a entrar, já sai uma linha por escola de `SaebFiltrosDispatch(2019).diretor()`: as 53 escolas de SP com mais de um questionário são descartadas (caveat 1 de `ts_diretor.md`). Isso também tira os alunos delas, se o merge com o diretor for interno.

## Padrão de cada merge (do notebook antigo, com ajustes)

- **Tipo da chave igual dos dois lados.** No notebook as chaves viravam `str` e era conferido `str.len() == 8`. Com os loaders atuais, `ID_ESCOLA` e `CO_ENTIDADE` saem do Parquet como inteiros: basta garantir o mesmo dtype dos dois lados.
- **Lado direito único na chave** antes do merge, e o merge com `validate="m:1"` (aluno × escola), para o pandas falhar se uma escola vier duplicada, em vez de duplicar alunos sem avisar.
- **`indicator=True`** e reportar a contagem de `_merge` (`both`, `left_only`, `right_only`) antes de filtrar. Toda perda entra no relatório de amostra.
- Depois de cada merge, checar que `ID_ALUNO` continua único.
- **Prefixo por fonte** nas colunas que não são chave: `al_` (aluno SAEB), `esc_` (escola Censo), `dir_` (diretor Censo) e, se a matrícula voltar, `mat_`. Evita colisão de nomes como `possui_computador`, que existia em aluno e em escola.
- Filtrar `both` só depois de registrar as perdas.

## Perdas esperadas (registrar cada uma)

| Etapa | Motivo | Onde está documentado |
|---|---|---|
| Aluno sem proficiência | `IN_PROFICIENCIA_MT == 0` | `ts_aluno_5ef.md`, caveat 2 |
| Aluno → escola | Escola mascarada (código começa com 6), que não existe no Censo: 14.779 alunos em 268 escolas no recorte SP municipal | `ts_aluno_5ef.md`, caveat 3 |
| Aluno → escola | Escola fora dos critérios de elegibilidade: 12 escolas e 272 alunos em 2019, todas em localização diferenciada | `escolas.md`, caveat 4 |
| Escola → diretor | Escola ativa sem diretor declarado no Censo | `gestor.md`, caveat 3 |
| Escola → diretor | Escola com dois diretores (105 no recorte, descartadas) | `gestor.md`, caveat 2 |

No notebook antigo (nacional), 12,9% dos diretores do SAEB não acharam escola no Censo. É o mesmo efeito do mascaramento.

## Diferenças em relação ao notebook antigo

- Era nacional e usava proficiência em LP; agora é SP municipal e MT.
- Juntava `TS_DIRETOR` com o `GESTOR` em outer join e só mantinha `both`. Isso tirava escolas sem questionário de diretor do SAEB, embora o tratamento venha só do Censo. Agora o `TS_DIRETOR` não entra.
- Não deixava explícita a regra para escolas com dois diretores no Censo. Agora ela é aplicada antes do merge.
- Usava como controle variáveis que hoje ficam de fora: raça e sexo do diretor, `escola_possui_conselho` (provável mediador; caveat 3 de `escolas.md`) e reprovação do aluno (controle ruim; questão 6 de `questoes_metodologicas.md`).

## 2023

Conferir se as chaves mantêm nome e formato (dicionário de 2023) antes de reaproveitar este roteiro.
