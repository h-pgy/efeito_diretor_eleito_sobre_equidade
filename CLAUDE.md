# Efeito do diretor eleito sobre a equidade

Este projeto testa, com modelo multinível (aluno no nível 1, escola no nível 2), se o diretor escolar eleito reduz a desvantagem de alunos pobres na proficiência em matemática do SAEB (5º ano, escolas municipais regulares de SP, 2019; 2023 depois). O tratamento é a interação pobre × diretor eleito.

## O projeto

O SAEB (notas e questionários dos alunos) é cruzado com o Censo Escolar, que traz a forma de ingresso do diretor: eleito (tratamento), concursado (controle) ou indicado (base). O Y é a proficiência em matemática. A pobreza vem de um corte no θ de uma réplica do INSE, estimada por TRI (`mirt` via rpy2) sobre a amostra do estudo. Os controles incluem raça (preto/pardo, indígena; base: branco). A primeira etapa é a regressão linear múltipla; depois vem o multinível com slope aleatório para `Pobre`.

Questões metodológicas e decisões pendentes estão em `notas/metodologia/questoes_metodologicas.md`.

## Dados: caveats e documentação

- **Caveats:** cada tabela de microdados tem suas armadilhas registradas em `notas/caveats/<fonte>/<ano>/<tabela>.md`. Antes de carregar, limpar, cruzar ou modelar uma tabela, leia o caveat dela (skill `caveats-dados`). Problema novo nos dados entra lá, com evidência.
- **Documentação oficial** (dicionários, Leia-me, notas técnicas): consulte com a skill `documentacao-microdados`, que usa `src/utils/documentacao` (`.venv/bin/python -m src.utils.documentacao --help`). A estrutura dos arquivos muda entre anos: não assuma caminhos.

## Arquitetura

- **Notebooks Jupyter são o front-end.** Eles só orquestram e exibem resultados. A lógica fica em `src/`.
- **`src/`** tem três tipos de serviço:
  - `integrations/`: integrações externas (download dos microdados etc.), para tornar a obtenção dos dados replicável. Ainda não implementado.
  - `utils/`: utilitários de uso geral.
  - `domain/`: o pipeline de dados propriamente dito.
- **`domain/`** é organizado em módulos agrupadores por etapa (por exemplo, numa lógica de ETL: extratores, transformadores, modelos). Cada etapa concreta é um submódulo: limpeza do Censo, limpeza do SAEB, join, estimação do INSE etc. A estrutura dos agrupadores ainda está em discussão.
- **Contrato dos submódulos:** cada um implementa uma classe com `__call__` que recebe um `DataFrame` e retorna um `DataFrame`. A exceção é a etapa final de modelagem, mas os resultados do modelo também são guardados em `DataFrame` para manter o padrão. O objetivo é encadear tudo depois como um pipeline.
- **Padrão dispatch por fonte e ano:** toda etapa que depende da fonte (SAEB, Censo) e do ano (2019, 2023) segue a estrutura do `data_loader`. Isso vale para loaders, limpeza e as próximas etapas.
  - Dentro de cada etapa há um pacote por fonte (`saeb/`, `censo/`) e, dentro dele, um subpacote por ano (`ano_2019/`, `ano_2023/`). Python não aceita módulo que começa com número, por isso o prefixo `ano_`. Os dois anos são sempre criados, mesmo vazios.
  - Cada classe concreta fica no seu ano (ex.: `saeb/ano_2019/alunos.py` → `AlunosSaeb2019`).
  - Cada fonte tem um `dispatch.py` com uma subclasse de `BaseDispatch`. Ela funciona como factory: é inicializada com o ano, define `FONTE`, `ANOS` e um registro `{ano: classe}` por tabela, e tem um método por tabela (ex.: `alunos()`) que chama `self._resolve` e devolve a classe certa do ano. Os nomes dos métodos são iguais entre os anos.
  - Uso: `SaebDispatch(2019).alunos()` devolve o loader de alunos de 2019. Ano não suportado dá `ValueError`; ano suportado sem implementação dá `NotImplementedError`.
  - Para suportar um ano novo numa tabela, cria-se a classe em `ano_XXXX/` e acrescenta-se uma linha no registro do dispatch.
  - Referência: `src/domain/extracao/data_loader/` (`base/base_dispatch.py` e `saeb/`).
- **Organização do `data_loader`:**
  - `base/`: só as classes base abstratas (`base_loader.py` → `BaseLoader`, `base_dispatch.py` → `BaseDispatch`).
  - `concrete_loader/`: loaders concretos por formato de arquivo, que herdam das bases (`csv_loader.py` → `CsvLoader`).
  - `filtros/`: o protocolo `Filtro`, a `BaseFiltro` e os filtros concretos, um por arquivo, mais o `exceptions.py`.
  - `saeb/`, `censo/`: os loaders de cada fonte e ano, que herdam de `concrete_loader/`.
  - Loaders de CSV herdam de `CsvLoader` e só declaram `FONTE`, `ANO`, `ARQUIVO`, `SEP`, `NA_VALUES` e `COLUNAS`.
  - `COLUNAS` são as colunas lidas por padrão (viram um `FiltroColunas`). A lista fica em `<fonte>/ano_XXXX/colunas.py`, fora do arquivo do loader, para que mudá-la não mude o hash do cache. Na chamada, `filtro_colunas=FiltroColunas([...])` troca a lista e `todas_colunas=True` lê tudo.
  - Todo loader aceita `filtro=`, um objeto que segue o protocolo `Filtro` (`filtros/filtro.py`). Com filtro, o `BaseLoader` lê em blocos (`chunksize`) e aplica o filtro em cada bloco.
  - Filtro novo: criar um arquivo em `filtros/` com uma subclasse de `BaseFiltro`, definir `colunas`, implementar `mascara(df)` e exportá-la no `__init__.py`. A validação de colunas e da máscara vem pronta. O caso comum é `FiltroValores({"CO_UF": [35], "TP_DEPENDENCIA": [3]})`.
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
