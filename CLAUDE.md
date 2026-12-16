# Efeito do diretor eleito sobre a equidade

Este projeto testa, com modelo multinível (aluno no nível 1, escola no nível 2), se o diretor escolar eleito reduz a desvantagem de alunos pobres na proficiência em matemática do SAEB (5º ano, escolas municipais regulares de SP, 2019; 2023 depois). O tratamento é a interação pobre × diretor eleito.

## O projeto

O SAEB (notas e questionários dos alunos) é cruzado com o Censo Escolar, que traz a forma de ingresso do diretor: eleito (tratamento), concursado (controle) ou indicado (base). O Y é a proficiência em matemática. A pobreza vem de um corte no θ de uma réplica do INSE, estimada por TRI (`mirt` via rpy2) sobre a amostra do estudo. Os controles incluem raça (preto/pardo, indígena; base: branco). A primeira etapa é a regressão linear múltipla; depois vem o multinível com slope aleatório para `Pobre`.

Questões metodológicas e decisões pendentes estão em `notas/metodologia/questoes_metodologicas.md`.

## Arquitetura

- **Notebooks Jupyter são o front-end.** Eles só orquestram e exibem resultados. A lógica fica em `src/`.
- **`src/`** tem três tipos de serviço:
  - `integrations/`: integrações externas (download dos microdados etc.), para tornar a obtenção dos dados replicável. Ainda não implementado.
  - `utils/`: utilitários de uso geral.
  - `domain/`: o pipeline de dados propriamente dito.
- **`domain/`** é organizado em módulos agrupadores por etapa (por exemplo, numa lógica de ETL: extratores, transformadores, modelos). Cada etapa concreta é um submódulo: limpeza do Censo, limpeza do SAEB, join, estimação do INSE etc. A estrutura dos agrupadores ainda está em discussão.
- **Contrato dos submódulos:** cada um implementa uma classe com `__call__` que recebe um `DataFrame` e retorna um `DataFrame`. A exceção é a etapa final de modelagem, mas os resultados do modelo também são guardados em `DataFrame` para manter o padrão. O objetivo é encadear tudo depois como um pipeline.

## Git

- **O Claude nunca faz commit (nem push).** Quem faz commit é o usuário. Deixe as mudanças no working tree e avise o que mudou.
