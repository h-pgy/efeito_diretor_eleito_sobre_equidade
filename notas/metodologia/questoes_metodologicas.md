# Questões metodológicas

Notas sobre o desenho do estudo: efeito do diretor eleito sobre o desempenho em matemática de alunos pobres (SAEB 5º ano, escolas municipais regulares de SP, 2019; 2023 depois).

## Status das decisões

| Questão | Status |
|---|---|
| Slope aleatório para `Pobre` no nível da escola | **Adotado** (entra quando passarmos ao multinível) |
| Etapa atual: regressão linear múltipla (OLS) antes do multinível | **Em andamento** |
| Demais pontos abaixo | Em aberto, para revisitar |

## Modelo de referência

```
Nota_ij = γ00 + γ01·Eleito_j + γ02·Conc_j
        + γ10·Pobre_ij + γ11·Pobre_ij×Eleito_j + γ12·Pobre_ij×Conc_j
        + controles + u0j + u1j·Pobre_ij + e_ij
```

- Base do tratamento: diretor indicado. Base de raça: aluno branco.
- Parâmetro de interesse: γ11 (pobre × eleito).
- A interação de interesse é **pobre × eleito**. Se concursado entra como controle, também entra **pobre × concursado**, para que as duas interações sejam comparadas com a mesma base.

## 1. A interação é entre níveis: slope aleatório para `Pobre` (ADOTADO)

- Eleito é variável da escola (nível 2), e Pobre é do aluno (nível 1). A interação é entre níveis.
- Sem o slope aleatório `u1j`, o erro padrão de γ11 fica subestimado (Heisig & Schaeffer, 2019, *European Sociological Review*).
- O slope aleatório também é a base da análise posterior: a distribuição do gap entre pobres e não pobres em cada escola.
- Os efeitos principais de Eleito e Concursado têm que estar no modelo.

## 2. A forma de escolha é decidida pelo município

- Nas redes municipais, a forma de provimento do diretor costuma ser política da rede, e não decisão da escola. O tratamento é, na prática, de nível 3.
- Opções: município como 3º nível, ou erros clusterizados por município.
- **Peso da capital:** a rede municipal de São Paulo usa concurso e reúne uma fração grande das escolas, então "concursado" tende a significar "capital". Rodar robustez sem a capital.
- **Seleção:** municípios que adotam eleição provavelmente diferem em perfil político, porte e capacidade administrativa. Controles de município a considerar: PIB per capita, população, IDHM, gasto por aluno. Usar linguagem de associação, não de causalidade.
- **Oportunidade em 2023:** o novo Fundeb (Lei 14.113/2020) condicionou a complementação VAAR a critérios de provimento do diretor. Muitos municípios mudaram a forma de escolha entre 2019 e 2023. Com um painel de escolas, isso permite um desenho de diferenças em diferenças com variação dentro da escola.

## 3. Codificação do tratamento

- A forma de acesso ao cargo (módulo de gestor do Censo 2019 / questionário do diretor do SAEB) tem categorias mistas: processo seletivo seguido de eleição, processo seletivo seguido de indicação, "outra".
- Definir e justificar em qual grupo cai cada categoria mista. Exemplo: "seleção + eleição" conta como eleito?
- Checar se Censo e SAEB concordam. **Em 2019 não dá:** o questionário do diretor do SAEB 2019 não pergunta a forma de acesso ao cargo, então o tratamento vem só do Censo (`GESTOR.CSV`, `TP_TIPO_ACESSO_CARGO`). Ver `notas/caveats/saeb/2019/ts_diretor.md`, caveat 2.
- Definir a regra para escolas com mais de um gestor. No SAEB 2019, 53 escolas municipais de SP têm mais de um questionário de diretor (`notas/caveats/saeb/2019/ts_diretor.md`, caveat 1).

## 4. INSE: replicar ou usar o do INEP

- Reestimar a TRI só na subamostra muda a referência da escala: θ passa a ter média 0 *dentro* da amostra, e "pobre" vira "relativamente pobre entre alunos de escolas municipais paulistas". Isso precisa ficar explícito.
- **Comparabilidade 2019 × 2023:** fixar os parâmetros dos itens (do INEP ou os de 2019) e só estimar θ em 2023. Checar se os itens do questionário mudaram.
- Se o microdado de 2019 trouxer o INSE do aluno, comparar com o θ replicado como validação.
- **Faltantes:** a não resposta no questionário do aluno é alta e provavelmente maior entre os mais pobres. Definir o tratamento e reportar quantos casos se perdem.

## 5. Ponto de corte de pobreza

- 2 DP abaixo da média ≈ 2–3% dos alunos, se θ for aproximadamente normal. Muitas escolas ficariam com 0 ou 1 aluno pobre: baixo poder para a interação, e o slope por escola fica inestimável.
- Alternativas: 1 DP, quartil ou tercil inferior, ou os níveis de INSE do INEP.
- Robustez: INSE contínuo na interação (INSE × Eleito).

## 6. Controles

- **Composição da escola:** INSE médio ou proporção de pobres da escola. Separa o efeito individual de ser pobre do efeito de estar numa escola pobre (decomposição de Mundlak).
- **Raça:** decidir o que fazer com amarelo e "não declarado" (sugestão: manter "não declarado" como categoria própria).
- **Controles ruins:** defasagem idade-série, reprovação, experiência do diretor etc. podem ser consequência do tipo de gestão. Evitar ou justificar.
- Nível 2: infraestrutura, tamanho da escola, localização (urbana/rural).

## 7. Detalhes do SAEB

- Proficiência em matemática na escala SAEB.
- Verificar como os pesos amostrais funcionam para o 5º ano público em 2019 (quase censitário, mas há pesos e critérios de participação mínima).
- Filtros: rede municipal, UF = SP, escolas regulares (excluir unidades prisionais e socioeducativas), alunos presentes na prova de matemática.

## 8. Análise posterior dos efeitos por escola

- Os efeitos por escola que o modelo devolve (BLUPs) são encolhidos em direção à média, mais ainda em escolas com poucos alunos pobres. A distribuição empírica parece menos dispersa do que é de fato. Considerar isso na interpretação.
