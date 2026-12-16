---
name: documentacao-microdados
description: Consulta a documentação oficial dos microdados do INEP (SAEB e Censo Escolar) - dicionários de dados, Leia-me, notas técnicas, relatórios de amostragem e questionários - para saber o que uma variável significa, suas categorias, como foi coletada, mascaramentos, pesos e mudanças entre anos. Use antes de escolher, recodificar ou interpretar variáveis, ao montar um loader ou uma limpeza de tabela nova, e quando um dado parecer estranho.
---

# Documentação dos microdados

A documentação fica dentro de cada pasta de microdados, fora de `DADOS/`:
`data/original_data/<ano>/<fonte>/microdados_*/`. **A estrutura muda entre fontes
e anos** (nomes de pastas, arquivos, abas e colunas do dicionário). Nunca assuma
caminhos: descubra com o utilitário.

O utilitário é `src/utils/documentacao` (funções Python e CLI). Rode com o Python
do projeto, a partir da raiz:

```bash
.venv/bin/python -m src.utils.documentacao <comando> ...
```

Fontes: `saeb` ou `censo_escolar`.

## Passo a passo

1. **Liste os documentos** da fonte/ano:
   `docs <fonte> <ano>` (filtre com `--categoria dicionario|metodologia|questionario|...`).
2. **Leia a metodologia sempre.** Antes de concluir algo sobre uma tabela, abra o
   Leia-me da fonte/ano e procure a tabela e as variáveis em questão:
   `pdf "<caminho>" --buscar "<termo>"` (regex, sem acento/caixa) e depois
   `pdf "<caminho>" --paginas 10-12` para ler a seção inteira. Para assuntos de
   amostra e pesos, leia também o relatório de amostragem; para mudanças de
   questionário entre anos, o registro de alterações ou as notas informativas.
3. **Consulte o dicionário:**
   - `abas <fonte> <ano>`: tabelas do dicionário principal;
   - `dicionario <fonte> <ano> <aba> --resumo`: todas as variáveis da aba;
   - `dicionario <fonte> <ano> <aba> --var X Y`: detalhe com categorias;
   - `buscar <fonte> <ano> "<regex>" [--tabela <aba>]`: procura em nome, descrição e categorias.
   A aba aceita nome aproximado (`gestor` acha "Tabela de Gestor").
4. **Leia as notas de rodapé** que o comando `dicionario` imprime no fim: elas
   trazem armadilhas (códigos mascarados, "Não" que inclui branco etc.).
5. Se achar um problema nos dados, registre-o com a skill `caveats-dados`.

## O que o utilitário faz por você

- `variavel` traz o nome **como está no CSV**. O dicionário às vezes diverge
  (chamada de rodapé colada, como `ID_ESCOLA2`; caixa, como `Q003a` x `Q003A`;
  grafia, como `BLOCO_1` x `BLOCO1`). A grafia original aparece em
  `nome_dicionario`. Use sempre `variavel` no código (`usecols` etc.).
- `no_arquivo=False`: a variável está no dicionário mas não no CSV (no Censo, em
  geral é variável descontinuada; veja `coleta_anos` e `notas`).
- Censo: `coleta_anos` diz em que anos a variável foi coletada; `notas` traz as
  diferenças entre anos.

Em Python:

```python
from src.utils.documentacao import (
    listar_documentos, abas_dicionario, ler_dicionario, buscar_variavel, ler_pdf, buscar_pdf,
)
d = ler_dicionario("censo_escolar", 2019, "gestor")
d.attrs["rodape"]  # notas de rodapé da aba
```

## Limites conhecidos

- O parser acha o cabeçalho pelo nome das colunas ("Variável" ou "Nome da
  Variável"). Se um ano novo usar outro rótulo e o comando falhar, abra a planilha
  com `pd.read_excel(..., header=None)`, veja o layout e ajuste
  `_achar_cabecalho` em `src/utils/documentacao/dicionario.py`.
- Em algumas abas (ex.: alunos do SAEB 2019) o texto da pergunta cai junto das
  categorias; leia o bloco inteiro.
- A legenda de cores do dicionário do Censo (variável nova, descontinuada etc.)
  não é lida; use `coleta_anos` e `notas`.
- `.ods` sem `.xlsx` correspondente precisa do pacote `odfpy`, que não está
  instalado.
- PDFs usam o binário `pdftotext` (poppler-utils).
