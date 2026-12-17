# Efeito do diretor eleito sobre a equidade

Este projeto testa, com modelo multinível (aluno no nível 1, escola no nível 2), se o diretor escolar eleito reduz a desvantagem de alunos pobres na proficiência em matemática do SAEB (5º ano, escolas municipais regulares de SP, 2019; 2023 depois). O tratamento é a interação pobre × diretor eleito.

## O projeto

O SAEB (notas e questionários dos alunos) é cruzado com o Censo Escolar, que traz a forma de ingresso do diretor: eleito (tratamento), concursado (controle) ou indicado (base). O Y é a proficiência em matemática. A pobreza vem de um corte no θ de uma réplica do INSE, estimada por TRI (`mirt` via rpy2) sobre a amostra do estudo. Os controles incluem raça (preto/pardo/indígena numa dummy só e não declarada noutra; base: branco ou amarelo). A primeira etapa é a regressão linear múltipla; depois vem o multinível com slope aleatório para `Pobre`.

Questões metodológicas e decisões pendentes estão em `notas/metodologia/questoes_metodologicas.md`. A ordem das etapas (filtros → tratamento de variáveis → merge → features da amostra final → modelos) e o porquê estão em `notas/metodologia/ordem_pipeline.md`.

## Dados: caveats e documentação

- **Caveats:** cada tabela de microdados tem suas armadilhas registradas em `notas/caveats/<fonte>/<ano>/<tabela>.md`. Antes de carregar, limpar, cruzar ou modelar uma tabela, leia o caveat dela (skill `caveats-dados`). Problema novo nos dados entra lá, com evidência.
- **Documentação oficial** (dicionários, Leia-me, notas técnicas): consulte com a skill `documentacao-microdados`, que usa `src/utils/documentacao` (`.venv/bin/python -m src.utils.documentacao --help`). A estrutura dos arquivos muda entre anos: não assuma caminhos.

## Arquitetura

- **Notebooks Jupyter são o front-end.** Eles só orquestram e exibem resultados. A lógica fica em `src/`.
- **`src/`** tem três tipos de serviço:
  - `integrations/`: integrações externas (download dos microdados etc.), para tornar a obtenção dos dados replicável. Ainda não implementado.
  - `utils/`: utilitários de uso geral.
  - `pipeline/`: o pipeline de dados propriamente dito.
- **`pipeline/`** é organizado em módulos agrupadores por etapa: `extracao/` (loaders), `tratamento/` (primeiro `filtro/`, depois tratamento das variáveis), depois feature engineering e modelos. Cada etapa concreta é um submódulo. `pipeline/base/` guarda o que é comum a todas as etapas (`BaseDispatch`).
- **Contrato dos submódulos:** cada um implementa uma classe com `__call__` que recebe um `DataFrame` e retorna um `DataFrame`. A exceção é a etapa final de modelagem, mas os resultados do modelo também são guardados em `DataFrame` para manter o padrão. O objetivo é encadear tudo depois como um pipeline.
- **Padrão dispatch por fonte e ano:** toda etapa que depende da fonte (SAEB, Censo) e do ano (2019, 2023) segue a estrutura do `data_loader`. Isso vale para loaders, limpeza e as próximas etapas.
  - Dentro de cada etapa há um pacote por fonte (`saeb/`, `censo/`) e, dentro dele, um subpacote por ano (`ano_2019/`, `ano_2023/`). Python não aceita módulo que começa com número, por isso o prefixo `ano_`. Os dois anos são sempre criados, mesmo vazios.
  - Cada classe concreta fica no seu ano (ex.: `saeb/ano_2019/alunos.py` → `AlunosSaeb2019`).
  - Cada fonte tem um `dispatch.py` com uma subclasse de `BaseDispatch[T]` (`src/pipeline/base/`, genérica no que devolve: loader, orquestrador de filtros...). Ela funciona como factory: é inicializada com o ano, define `FONTE`, `ETAPA` ("loader", "filtros"), `ANOS` e um registro `{ano: classe}` por tabela, e tem um método por tabela (ex.: `alunos()`) que chama `self._resolve` e devolve a classe certa do ano. Os nomes dos métodos são iguais entre os anos.
  - Uso: `SaebDispatch(2019).alunos()` devolve o loader de alunos de 2019. Ano não suportado dá `ValueError`; ano suportado sem implementação dá `NotImplementedError`.
  - Para suportar um ano novo numa tabela, cria-se a classe em `ano_XXXX/` e acrescenta-se uma linha no registro do dispatch.
  - Referência: `src/pipeline/base/base_dispatch.py` e `src/pipeline/extracao/data_loader/saeb/`.
- **Organização do `data_loader`:**
  - `base/`: só a classe base abstrata dos loaders (`base_loader.py` → `BaseLoader`).
  - `concrete_loader/`: loaders concretos por formato de arquivo, que herdam das bases (`csv_loader.py` → `CsvLoader`).
  - `filtros/`: o protocolo `Filtro`, a `BaseFiltro` e os filtros concretos, um por arquivo, mais o `exceptions.py`.
  - `saeb/`, `censo/`: os loaders de cada fonte e ano, que herdam de `concrete_loader/`.
  - Loaders de CSV herdam de `CsvLoader` e só declaram `FONTE`, `ANO`, `ARQUIVO`, `SEP`, `NA_VALUES` e `COLUNAS`.
  - `COLUNAS` são as colunas lidas por padrão (viram um `FiltroColunas`). A lista fica em `<fonte>/ano_XXXX/colunas.py`, fora do arquivo do loader, para que mudá-la não mude o hash do cache. Na chamada, `filtro_colunas=FiltroColunas([...])` troca a lista e `todas_colunas=True` lê tudo.
  - Todo loader aceita `filtro=`, um objeto que segue o protocolo `Filtro` (`filtros/filtro.py`). Com filtro, o `BaseLoader` lê em blocos (`chunksize`) e aplica o filtro em cada bloco.
  - Filtro novo: criar um arquivo em `filtros/` com uma subclasse de `BaseFiltro`, definir `colunas`, implementar `mascara(df)` e exportá-la no `__init__.py`. A validação de colunas e da máscara vem pronta. O caso comum é `FiltroValores({"CO_UF": [35], "TP_DEPENDENCIA": [3]})`.
- **Filtros do tratamento** (`src/pipeline/tratamento/filtro/`), padrão command:
  - `base/`: `BaseFiltroTratamento` (o comando) e `OrquestradorFiltros` (quem executa). Não confundir com os filtros de leitura do `data_loader/filtros/`.
  - Filtro novo: subclasse de `BaseFiltroTratamento` que define `colunas`, `descricao` e implementa `aplicar(df) -> df`. O `__call__` valida as colunas e garante que a saída é só um recorte de linhas (mesmas colunas, nenhuma linha nova); criar ou alterar variável é do tratamento de variáveis, não de filtro.
  - Cada tabela de cada fonte e ano tem um orquestrador em `<fonte>/ano_XXXX/<tabela>.py` (ex.: `FiltrosAlunosSaeb2019`) que registra os filtros em `FILTROS`, uma tupla: a ordem dela é a ordem de execução. Todo orquestrador começa pelo `FiltroSpMunicipal` da fonte (recorte SP, rede municipal), mesmo que a leitura já tenha filtrado: é redundante de propósito. Depois da chamada, `orquestrador.relatorio` dá as linhas antes/depois de cada filtro (fluxo da amostra).
  - **Print padronizado:** ao rodar, o orquestrador imprime um bloco com a entrada, cada filtro (nome, `descricao`, linhas antes → depois, removidas em número e em % da entrada do filtro) e o total. Um filtro chamado sozinho imprime o mesmo passo, com o prefixo `[filtro]`. Para calar, use `verbose=False` (no construtor do orquestrador, no dispatch ou na chamada do filtro). O orquestrador declara `UNIDADE` ("alunos", "gestores"...) e, quando a linha não é a escola, `CHAVE_ESCOLA` (`ID_ESCOLA`/`CO_ENTIDADE`), e aí conta também as escolas que saem. O registro de cada passo é o `PassoFiltro` (`filtro/base/passo_filtro.py`). `orquestrador.resumo()` devolve o texto do bloco para imprimir de novo.
  - Dispatch: `SaebFiltrosDispatch(2019).alunos()` devolve o orquestrador, como nos loaders.
- **Tratamento de variáveis** (`src/pipeline/tratamento/variaveis/`), depois dos filtros e antes do merge:
  - Só recodificações e agregações que não dependem da amostra final. O que depende dela (θ do INSE, corte de pobreza, composição da escola) vem depois do merge (`notas/metodologia/ordem_pipeline.md`).
  - Uma subclasse de `BaseTratamento` (`variaveis/base/`) por tabela, fonte e ano, em `<fonte>/ano_XXXX/<tabela>.py` (ex.: `TratamentoGestorCenso2019`). Ela define `colunas` e `descricao` e implementa `tratar(df) -> df` com os nomes originais dos microdados.
  - **Tipo do tratamento:** toda subclasse declara `TIPO` (`TipoTratamento`, `variaveis/base/tipo_tratamento.py`); sem ele, o construtor levanta `TratamentoInvalidoError`. `RECODIFICACAO` cria e altera colunas e tem que devolver as mesmas linhas (tirar linha é de filtro). `AGREGACAO` resume a tabela numa unidade maior (ex.: matrículas → escola, com o total de alunos): as linhas mudam, mas cada uma tem que ser única nas colunas de papel `chave`.
  - O `__call__` valida as colunas, chama `tratar` numa cópia, confere as linhas conforme o `TIPO` e **padroniza os nomes das colunas em snake_case minúsculo**. Da saída do tratamento em diante, os nomes são minúsculos (`ID_ESCOLA` → `id_escola`). As chaves que mudam de nome entre fontes ganham um nome só (`variaveis/base/chaves.py`, `CHAVES_PADRAO`): a escola é sempre `id_escola` (`ID_ESCOLA` do SAEB, `CO_ENTIDADE` do Censo) e o município, `id_municipio`. Antes do tratamento (loaders, filtros), valem os nomes dos microdados.
  - **Papéis das colunas:** cada coluna da saída tem um papel (`Papel`, `variaveis/base/papel.py`): `chave`, `y`, `tratamento`, `controle` ou `inse`. O mapeamento de colunas fica em `<fonte>/ano_XXXX/mapeamento_colunas.py`, um dicionário `{Papel: colunas}` por tabela, com os nomes já em snake_case (ex.: `saeb/ano_2019/mapeamento_colunas.py` → `ALUNOS`). É a mesma ideia do `colunas.py` dos loaders, e serve para recuperar as colunas depois (`ALUNOS[Papel.INSE]`). A subclasse aponta para ele em `papeis` e declara `UNIDADE`. O `__call__` levanta `PapeisInvalidosError` se a saída tiver coluna sem papel, coluna com dois papéis ou papel apontando para coluna que não saiu: o que não tem papel é descartado no `tratar`. Ao terminar, imprime o mapa (`verbose=False` cala; `resumo()` devolve o texto).
  - Dispatch: `CensoTratamentoDispatch(2019).gestor()`, como nos filtros.
- **Nomes de coluna:** `src/utils/nomes_colunas/` tem `snake_case(nome)` e `padronizar_colunas(df)`. A segunda levanta `ColunasDuplicadasError` se dois nomes virarem o mesmo.
- **Merge** (`src/pipeline/merge/`, roteiro em `notas/metodologia/merges.md`): junta fontes, então tem **dispatch só por ano**, não por fonte (`merge/ano_XXXX/`, sem pacote por fonte).
  - `MergeDispatch(2019).base_estudo(escolas=..., gestor=..., matricula=...)` devolve o `MergeBaseEstudo2019`, que recebe as tabelas de escola já tratadas no construtor e os alunos tratados no `__call__`. A base é o aluno; cada tabela de escola entra por left join em `id_escola`, na ordem de `TABELAS` (cada uma uma `TabelaEscola`: nome, mapeamento de papéis, descrição), e só fica `both`.
  - A lógica comum fica na `BaseMerge` (`merge/base/`): confere que cada tabela tem exatamente as colunas do seu mapeamento de papéis, que a chave da escola é única e do mesmo tipo dos dois lados, que nenhuma coluna colide entre tabelas e que `id_aluno` continua único; faz o merge com `validate="m:1"`. Erros são `MergeInvalidoError` (`merge/exceptions.py`).
  - **Sem prefixo por fonte** nas colunas: os mapas de `mapeamento_colunas.py` continuam valendo depois do merge, e `merge.papeis` dá a união deles (`merge.papeis[Papel.INSE]`).
  - Imprime um bloco próprio (não o dos filtros) com alunos e escolas antes → depois de cada junção; o registro de cada uma é o `PassoMerge`. `verbose=False` cala; `merge.relatorio` (DataFrame) e `merge.resumo()` guardam o fluxo.
- **Features** (`src/pipeline/features/`), depois do merge: o que só existe com as tabelas juntas (razões por aluno) ou depende da amostra final (θ do INSE, pobreza, composição da escola). Como o merge, tem **dispatch só por ano** (`features/ano_XXXX/`).
  - `FeaturesDispatch(2019).razoes_por_aluno()` devolve a `RazoesPorAluno2019`: `desktops_por_aluno` e `prof_pedagogia_por_aluno` (÷ `n_alunos`), calculadas no nível da escola. Os absolutos (`qt_desktop_aluno`, `qt_prof_pedagogia`) saem; `n_alunos` fica.
  - Cada feature é uma subclasse de `BaseFeature` (`features/base/`) que define `colunas` (lidas), `criadas` (`{Papel: colunas}`, em `ano_XXXX/mapeamento_colunas.py`), `descartadas` e `descricao`, e implementa `calcular(df) -> df`. O `__call__` confere que as linhas não mudam e que a saída tem exatamente as colunas da entrada, menos as descartadas, mais as criadas; imprime as colunas criadas e os NA de cada uma, em alunos e em escolas (`verbose=False` cala; `resumo()` devolve o texto).
  - INSE, nesta ordem (cada uma lê o que a anterior criou):
    - `FeaturesDispatch(2019).theta_inse()` (`ThetaInse2019`): GRM do `mirt` nos 15 itens `inse_*`, sobre a amostra final, e devolve `inse_theta` (EAP), `inse_theta_se` e `inse` (θ em média 5 e DP 1 na amostra, como o INEP divulga). O modelo ajustado fica em `.grm`.
    - `pobreza_inse(corte=4.0)` (`PobrezaInse2019`): `nivel_inse` (I a VIII, faixas da Tabela 2 da nota técnica) e `is_pobre` (`inse < corte`; o padrão é níveis I e II, 1 DP abaixo da média), com papel `tratamento`.
    - `composicao_escola()` (`ComposicaoEscola2019`): `inse_medio_escola` e `prop_pobres_escola` (Mundlak), entre os alunos da amostra.
  - `feature.papeis(merge.papeis)` devolve o mapa de papéis atualizado. Feature da escola usa `_por_escola`, que confere que as colunas são constantes dentro da escola. Linhas próprias no print vêm de `detalhes(saida)`. Erros: `FeatureInvalidaError` (contrato) e `ValorInvalidoError` (dados), em `features/exceptions.py`.
- **TRI** (`src/utils/tri/`): `GradedResponseModel`, o GRM do `mirt` via rpy2, no padrão do scikit-learn (`fit`, `thetas_`, `theta_se_`, `parametros_`). O `transform` estima o θ de novos respondentes com os itens já calibrados (2023 com os itens de 2019), recalculando a posteriori em Python; no `fit`, esse recálculo tem que bater com o EAP do `fscores`. Rejeita item com categoria vazia no meio (o mirt colapsaria a categoria) e θ invertido. O rpy2 só sobe o R quando o modelo é ajustado.
  - **Ambiente:** o rpy2 3.6 precisa de R ≥ 4.5 (do repositório do CRAN; o R do Ubuntu 22.04 é 4.1 e não serve). O `mirt` fica na biblioteca pessoal do R (`~/R/x86_64-pc-linux-gnu-library/<versão>`).
- **Cache dos loaders** (`src/utils/cache/`, usado pelo `BaseLoader`):
  - Na primeira leitura, a tabela inteira (sem filtro nem `usecols`) vira Parquet em `data/cache/<ano>/<fonte>/<tabela>__<hash>.parquet`. Toda leitura, inclusive a primeira, sai do Parquet; `filtro`, `usecols`, `nrows` e `dtype` são aplicados nessa leitura.
  - O `<hash>` é do arquivo `.py` da classe concreta do loader: mudou esse arquivo, o cache antigo é apagado e refeito sozinho. O cache não é versionado.
  - **Mudou um loader de um jeito que o hash não pega** (`BaseLoader`, `CsvLoader`, `iter_csv`, `escrever_parquet_em_blocos`...)? **Derrube o cache:** `from src.utils.cache import limpar_cache; limpar_cache()` (ou `limpar_cache(Fonte.SAEB, 2019)`). Na dúvida, derrube.
  - O utilitário genérico é `com_cache(path, criar, abrir)`: `criar(path)` grava o arquivo se ele não existir (de forma atômica, via `.tmp`), e `abrir(path)` lê e devolve o resultado.

## Estilo de código

- **Uma classe por arquivo `.py`** (ex.: `BaseLoader` em `base/base_loader.py`, `FiltroValores` em `filtros/filtro_valores.py`). Classes relacionadas viram um subpacote, com um arquivo por classe e as exportações no `__init__.py`. Exceções à regra só em casos muito bem definidos, e com justificativa.
- **Exceções (classes de erro) ficam em `exceptions.py`.** Essa é a exceção definida à regra acima: cada subpacote tem o seu `exceptions.py`, que pode ter várias classes de erro (ex.: `filtros/exceptions.py` → `ColunaAusenteError`). Nunca crie um arquivo para uma classe de erro só.

## Git

- **O Claude nunca faz commit (nem push).** Quem faz commit é o usuário. Deixe as mudanças no working tree e avise o que mudou.
