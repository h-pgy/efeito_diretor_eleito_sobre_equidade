# Caveats dos dados

Armadilhas conhecidas de cada tabela de microdados: o que pode dar errado ao
carregar, limpar, cruzar ou modelar, e se o pipeline já trata isso.

**Antes de rodar qualquer coisa sobre uma tabela, leia o arquivo dela aqui.**
A skill `caveats-dados` faz isso.

## Organização

Um arquivo por tabela, em `<fonte>/<ano>/<tabela>.md`. O nome do arquivo é o
nome do CSV em minúsculas, sem extensão.

```
caveats/
  saeb/
    2019/
      ts_aluno_5ef.md
      ts_diretor.md
  censo_escolar/
    2019/
      ...
```

As pastas de fonte usam os mesmos nomes de `Fonte` em `src/utils/paths`
(`saeb`, `censo_escolar`).

## Índice

| Fonte | Ano | Tabela | Arquivo | Caveats em aberto |
|---|---|---|---|---|
| SAEB | 2019 | TS_ALUNO_5EF | [saeb/2019/ts_aluno_5ef.md](saeb/2019/ts_aluno_5ef.md) | 4 |
| SAEB | 2019 | TS_DIRETOR | [saeb/2019/ts_diretor.md](saeb/2019/ts_diretor.md) | 2 |
| Censo Escolar | 2019 | ESCOLAS | [censo_escolar/2019/escolas.md](censo_escolar/2019/escolas.md) | 2 |
| Censo Escolar | 2019 | GESTOR | [censo_escolar/2019/gestor.md](censo_escolar/2019/gestor.md) | 4 |
| Censo Escolar | 2019 | MATRICULA_SUDESTE | [censo_escolar/2019/matricula_sudeste.md](censo_escolar/2019/matricula_sudeste.md) | 2 |

## Modelo de arquivo

```markdown
# <FONTE> <ANO>: <TABELA>

- **Arquivo:** `DADOS/<ARQUIVO>.csv`
- **Loader:** `<Dispatch>(<ano>).<metodo>()` -> `<Classe>`
- **Dicionário:** `python -m src.utils.documentacao dicionario <fonte> <ano> <aba>`
- **Unidade (uma linha = ...):** ...
- **Tamanho:** N linhas x M colunas

## Caveats

### 1. <Título curto>

- **Status:** aberto | tratado em `<arquivo>:<função>` | decidido em `<nota>` | não se aplica ao recorte
- **O que é:** ...
- **Evidência:** números e como foram obtidos; fonte na documentação (arquivo, página).
- **Impacto no estudo:** ...
- **Como tratar:** opções, ou o que foi feito.
```

Regras:

- Só entra caveat verificado (nos dados ou na documentação). Registre a evidência.
- Ao tratar um caveat no código, atualize o **Status** com o local do tratamento.
- Números são do recorte do estudo quando fizer sentido (escolas municipais de SP),
  além do total da tabela.
- Atualize a contagem de caveats em aberto no índice.
