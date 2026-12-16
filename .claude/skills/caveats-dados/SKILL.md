---
name: caveats-dados
description: Lê os caveats (armadilhas conhecidas) de uma tabela de microdados do SAEB ou do Censo Escolar antes de carregar, limpar, cruzar, filtrar ou modelar dados dela, e confere se o código trata cada um. Use SEMPRE antes de escrever ou rodar código que toque uma tabela (TS_ALUNO_5EF, TS_DIRETOR, GESTOR, ESCOLAS etc.), antes de um merge/join entre tabelas, e ao descobrir um problema novo nos dados (para registrá-lo).
---

# Caveats dos dados

Os caveats ficam em `notas/caveats/<fonte>/<ano>/<tabela>.md` (fonte: `saeb` ou
`censo_escolar`; tabela: nome do CSV em minúsculas, sem extensão). O índice e o
modelo de arquivo estão em `notas/caveats/README.md`.

## Antes de mexer com uma tabela

1. Identifique todas as tabelas envolvidas (fonte, ano, CSV). Num cruzamento, são
   todas as do join.
2. Leia `notas/caveats/README.md` e o arquivo de cada tabela. Se a tabela não tem
   arquivo, diga isso ao usuário: é uma tabela ainda não documentada.
3. Para cada caveat com status **aberto**, verifique se o código que você vai
   escrever ou rodar lida com ele. Os que mais pegam:
   - chave não única (merge que duplica linhas);
   - códigos mascarados que não cruzam com outra fonte;
   - faltantes e filtros que mudam a amostra;
   - nomes de colunas que diferem do dicionário.
4. Diga ao usuário, em poucas linhas, quais caveats se aplicam à tarefa e como
   estão sendo tratados (ou que ficam pendentes). Não resolva um caveat em aberto
   com uma decisão metodológica por conta própria: proponha e pergunte.

## Ao descobrir um problema novo

1. Verifique-o nos dados ou na documentação (use a skill `documentacao-microdados`).
   Não registre suspeita sem evidência.
2. Acrescente-o no arquivo da tabela seguindo o modelo do README (status, o que é,
   evidência com números, recorte SP municipal quando fizer sentido, impacto, como
   tratar). Crie o arquivo e a pasta `<fonte>/<ano>/` se não existirem.
3. Atualize o índice do README (linha da tabela e contagem de abertos).
4. Se o caveat afeta uma decisão de desenho, aponte a questão correspondente em
   `notas/metodologia/questoes_metodologicas.md`.

## Ao tratar um caveat no código

Atualize o **Status** para `tratado em <arquivo>:<classe ou função>` e ajuste a
contagem no índice.

## Atenção

- Os anos não são iguais: um caveat de 2019 não vale automaticamente para 2023.
  Ao carregar outro ano, confira cada caveat de novo e crie o arquivo daquele ano.
