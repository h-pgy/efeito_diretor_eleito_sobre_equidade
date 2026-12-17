# Questões metodológicas

Notas sobre o desenho do estudo: efeito do diretor eleito sobre o desempenho em matemática de alunos pobres (SAEB 5º ano, escolas municipais regulares de SP, 2019; 2023 depois).

## Status das decisões

| Questão | Status |
|---|---|
| Slope aleatório para `Pobre` no nível da escola | **Adotado** (entra quando passarmos ao multinível) |
| Etapa atual: regressão linear múltipla (OLS) antes do multinível | **Em andamento** |
| Sem pesos amostrais (5º ano público é censitário; pesos são ajuste de não resposta) | **Adotado** |
| Controles do diretor vêm do Censo (`GESTOR`), não do SAEB; raça e sexo do diretor ficam fora | **Adotado** |
| Raça do aluno: uma dummy preto/pardo/indígena (base: branco ou amarelo) e uma dummy de não declarada ("Não quero declarar", `*` ou NA) | **Adotado** |
| Itens do INSE recodificados exatamente como no Anexo da nota técnica do INEP (questão 4) | **Adotado** |
| `MATRICULA` do Censo entra agregada por escola: total de alunos de todas as etapas (tamanho da escola e denominador das razões por aluno) e média de alunos por turma de 5º ano (2026-12-17; antes ficava fora). Deficiência agregada continua só para robustez | **Adotado** |
| Tratamento: eleito = eleição + seleção e eleição; concursado = concurso; base indicado = indicação + seleção e indicação; "Outro" sai (questão 3) | **Adotado** |
| Controles do diretor (do `GESTOR`): `is_graduacao` e `is_pos_graduacao`, com base no diretor sem superior completo; vínculo (`TP_TIPO_CONTRATACAO`) fica fora por depender da forma de acesso | **Adotado** |
| INSE: θ do GRM (EAP) na amostra final, com `inse` = θ em média 5 e DP 1 na amostra; `nivel_inse` nas faixas do INEP (questões 4 e 5) | **Adotado** |
| Pobre = níveis I e II (`inse` < 4, 1 DP abaixo da média da amostra); `is_pobre` tem papel `tratamento`, porque entra na interação (questão 5) | **Adotado** (2026-12-17) |
| Composição da escola: calcular INSE médio e proporção de pobres; qual entra no modelo fica para a modelagem (questão 6) | **Calculadas**, escolha em aberto |
| Demais pontos abaixo | Em aberto, para revisitar |

## Modelo de referência

```
Nota_ij = γ00 + γ01·Eleito_j + γ02·Conc_j
        + γ10·Pobre_ij + γ11·Pobre_ij×Eleito_j + γ12·Pobre_ij×Conc_j
        + controles + u0j + u1j·Pobre_ij + e_ij
```

- Base do tratamento: diretor indicado. Base de raça: aluno branco ou amarelo.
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
- **Decidido (2026-12-17):** a etapa de seleção não muda o grupo, porque quem decide no fim é a gestão ou a comunidade. Eleito = 5 (eleição) + 6 (seleção + eleição); indicado, a base = 2 (indicação) + 3 (seleção + indicação); concursado = 4. O 7 ("Outro") sai da amostra (`FiltroAcessoClassificavel`): o formulário não pede descrição e a documentação não diz o que ele abrange. Código: `TratamentoGestorCenso2019` → `is_eleito`, `is_concursado`. Ver `notas/caveats/censo_escolar/2019/gestor.md`, caveat 4.
- Formas diferentes dentro da mesma rede municipal são esperadas: a regra de provimento muda com o tempo e os diretores que entraram por regras antigas continuam no cargo (190 dos 589 municípios da amostra têm mais de uma forma).
- **Poder:** nas escolas com alunos no SAEB, são só 94 eleitos, em cerca de 30 municípios, e um município tem 18 deles. Com erro clusterizado por município (questão 2), a precisão de γ11 vai ser baixa; reportar e checar a sensibilidade à retirada desse município.
- Checar se Censo e SAEB concordam. **Em 2019 não dá:** o questionário do diretor do SAEB 2019 não pergunta a forma de acesso ao cargo, então o tratamento vem só do Censo (`GESTOR.CSV`, `TP_TIPO_ACESSO_CARGO`). Ver `notas/caveats/saeb/2019/ts_diretor.md`, caveat 2.
- Definir a regra para escolas com mais de um gestor. No SAEB 2019, 53 escolas municipais de SP têm mais de um questionário de diretor (`notas/caveats/saeb/2019/ts_diretor.md`, caveat 1): **decidido descartá-las** do `TS_DIRETOR` (`FiltroEscolaDiretorUnico`). No `GESTOR` do Censo, a mesma regra: **decidido descartar** as 105 escolas municipais de SP com mais de um diretor (`FiltroEscolaUmDiretor`; `notas/caveats/censo_escolar/2019/gestor.md`, caveat 2).

## 4. INSE: replicar ou usar o do INEP

- Reestimar a TRI só na subamostra muda a referência da escala: θ passa a ter média 0 *dentro* da amostra, e "pobre" vira "relativamente pobre entre alunos de escolas municipais paulistas". Isso precisa ficar explícito.
- **Comparabilidade 2019 × 2023:** fixar os parâmetros dos itens (do INEP ou os de 2019) e só estimar θ em 2023. Checar se os itens do questionário mudaram.
- **O microdado de 2019 não traz o INSE do aluno.** Só há `NIVEL_SOCIO_ECONOMICO` (níveis I a VII) por escola, em `TS_ESCOLA`. Dá para validar o θ replicado só no agregado da escola.
- **Faltantes:** a não resposta no questionário do aluno é alta e provavelmente maior entre os mais pobres. Definir o tratamento e reportar quantos casos se perdem.

### Como o INEP construiu o INSE 2019

Fonte: `notas/referencias/indicador_nivel_socioeconomico_saeb_2019_nota_tecnica (1).pdf` (Quadro 1, p. 7; pesos, p. 8; resultados, p. 9; notas do Anexo).

- **Modelo:** TRI com modelo de resposta graduada (GRM, Samejima), `mirt()` do R; θ por EAP (`fscores`); escala transformada para média 5 e DP 1 no Brasil.
- **15 itens.** A nota usa a numeração do questionário unificado; no CSV do 5º ano (`TS_ALUNO_5EF`) eles são:

| Item | Nota técnica | CSV 5º ano | Recodificação do INEP |
|---|---|---|---|
| Escolaridade da mãe | Q008 | `TX_RESP_Q004` | 1 não completou o 5º ano … 5 superior completo; "Não sei" (`f`) vira faltante |
| Escolaridade do pai | Q009 | `TX_RESP_Q005` | idem |
| Geladeira | Q019 | `TX_RESP_Q009A` | nenhuma ou uma / duas ou mais |
| Computador | Q021 | `TX_RESP_Q009C` | nenhum / um / dois ou mais |
| Quartos | Q022 | `TX_RESP_Q009D` | nenhum ou um / dois / três ou mais |
| Televisão | Q023 | `TX_RESP_Q009E` | nenhuma ou uma / duas / três ou mais |
| Banheiro | Q024 | `TX_RESP_Q009F` | nenhum ou um / dois / três ou mais |
| Carro | Q025 | `TX_RESP_Q009G` | nenhum / um / dois ou mais |
| Wi-Fi | Q027 | `TX_RESP_Q010B` | não / sim |
| Mesa para estudar | Q029 | `TX_RESP_Q010D` | não / sim |
| Garagem | Q030 | `TX_RESP_Q010E` | não / sim |
| Micro-ondas | Q031 | `TX_RESP_Q010F` | não / sim |
| Aspirador de pó | Q032 | `TX_RESP_Q010G` | não / sim |
| Máquina de lavar | Q033 | `TX_RESP_Q010H` | não / sim |
| Freezer | Q034 | `TX_RESP_Q010I` | não / sim |

- **Ficaram fora do INSE** itens socioeconômicos do questionário: `Q007` (faxina), `Q008A`–`C` (rua pavimentada, água, iluminação), `Q009B` (tablet), `Q010A` (TV a cabo), `Q010C` (quarto só seu).
- **Aluno válido:** pelo menos 8 respostas válidas entre os 15 itens (critério do INEP para receber peso do INSE). É diferente de `IN_PREENCHIMENTO_QUESTIONARIO`; usar como critério para quem recebe θ.
- **Pesos:** o INEP usou pesos próprios do INSE, que não estão no microdado do aluno. Nas públicas, servem só para compensar perdas; os pesos de proficiência (`PESO_ALUNO_MT`) são outra coisa.
- **Recodificação (ADOTADO):** replicada exatamente como no Anexo da nota técnica (Tabela 1 e notas), com os mesmos códigos do INEP, inclusive o início em 0 ou 1 de cada item. Feita no tratamento de variáveis (`TratamentoAlunosSaeb2019`; mapa em `src/pipeline/tratamento/variaveis/saeb/ano_2019/recodificacao_inse.py`), que gera as colunas `inse_<item>` (Int8 nullable). `*`, NA e o "Não sei" dos pais viram NA, com a mesma regra de resposta válida do `FiltroItensInse`.

## 5. Ponto de corte de pobreza

- 2 DP abaixo da média ≈ 2–3% dos alunos, se θ for aproximadamente normal. Muitas escolas ficariam com 0 ou 1 aluno pobre: baixo poder para a interação, e o slope por escola fica inestimável.
- Alternativas: 1 DP, quartil ou tercil inferior, ou os níveis de INSE do INEP.
- **Níveis do INEP (nota técnica, Tabela 2):** oito níveis por faixas de DP em torno da média nacional; I (até −2 DP) tem 1,75% dos alunos, II (−2 a −1 DP) tem 14,74%. "Pobre" = níveis I e II equivale a 1 DP abaixo da média e pega ~16,5% dos alunos no Brasil. Com θ reestimado na amostra, o corte de 1 DP é análogo, mas relativo à amostra.
- Robustez: INSE contínuo na interação (INSE × Eleito).
- **Decidido (2026-12-17):** corte padrão em níveis I e II (`inse` < 4), parâmetro `corte` de `PobrezaInse2019`. Na amostra de 2019 (270.997 alunos, 3.878 escolas): 15,98% de pobres, mediana de 8 pobres por escola, 68 escolas (1,75%) sem nenhum e 151 (3,89%) com um só. Níveis: I 2,1%, II 13,8%, III 15,0%, IV 19,6%, V 19,0%, VI 14,3%, VII 13,4%, VIII 2,6%, perto da Tabela 2 do INEP, embora a escala seja relativa à amostra.

## 6. Controles

- **Composição da escola:** INSE médio ou proporção de pobres da escola. Separa o efeito individual de ser pobre do efeito de estar numa escola pobre (decomposição de Mundlak).
- **Raça (ADOTADO):** `is_preto_pardo_indigena` (preta, parda ou indígena) contra a base branca ou amarela. "Não quero declarar" (11,3% da amostra filtrada de 2019), `*` (1,1%) e NA (1,1%) viram `is_raca_nao_declarada`, uma categoria própria, para não saírem da amostra nem se misturarem à base (`TratamentoAlunosSaeb2019`).
- **Controles ruins:** defasagem idade-série, reprovação, experiência do diretor etc. podem ser consequência do tipo de gestão. Evitar ou justificar.
- Nível 2 (decidido em 2026-12-17): localização (urbana/rural), tamanho da escola (`n_alunos`, total de alunos do Censo), média de alunos por turma de 5º ano (entra com `n_alunos`; o número de turmas fica fora, porque é quase `n_alunos` ÷ alunos por turma e daria multicolinearidade), internet, desktops por aluno e profissionais de apoio pedagógico por aluno (`QT_PROF_PEDAGOGIA`, onde está o coordenador pedagógico). `QT_PROF_COORDENADOR` fica de fora: é coordenador de turno/disciplinar, não pedagógico (caveat 8 de `escolas.md`). Razões por aluno usam o total de alunos da escola, não só do 5º ano. Salas ficaram de fora, tanto alunos por sala quanto o número de salas. A sala é física e a rede tem mais de um turno, então alunos por sala mede ocupação do prédio, não tamanho de turma. Além disso, `QT_SALAS_UTILIZADAS` tem valores impossíveis (caveat 9 de `escolas.md`). Lista longa de infraestrutura (biblioteca, laboratórios etc.) descartada.
- **Diretor:** escolaridade e pós-graduação do `GESTOR` do Censo (o SAEB 2019 não pergunta). Raça e sexo do diretor ficam fora: não há razão para confundirem a relação, e só acrescentariam ruído causal.
- **Deficiência:** o SAEB 2019 não informa deficiência do aluno, e o Censo não cruza no nível do aluno. O possível é a proporção de alunos com deficiência (em especial intelectual) no 5º ano da escola, agregada da `MATRICULA`: controle de composição, fraco, que fica para **robustez**, não para o modelo principal.
- **Tamanho da escola (decidido em 2026-12-17):** total de alunos da escola no Censo (`n_alunos` da `MATRICULA`, todas as etapas). Substitui a contagem de alunos de 5º ano no SAEB.
- **Gestão democrática** (`IN_ORGAO_CONSELHO_ESCOLAR`, `IN_ORGAO_GREMIO_ESTUDANTIL`): fora dos controles, por serem prováveis mediadores (`notas/caveats/censo_escolar/2019/escolas.md`, caveat 3).

## 7. Detalhes do SAEB

- Proficiência em matemática na escala SAEB.
- Pesos: decidido não usar. No recorte SP municipal, `IN_AMOSTRA = 0` para todos, e `PESO_ALUNO_MT` tem média 1,09: é ajuste de não resposta, não peso amostral (`notas/caveats/saeb/2019/ts_aluno_5ef.md`, caveat 4). Robustez possível com o peso.
- Filtros: rede municipal, UF = SP, escolas regulares e ativas com anos iniciais em classe comum, sem escolas em localização diferenciada (assentamento, terra indígena, quilombo), indígenas ou em unidade prisional ou socioeducativa (`FiltrosEscolasCenso2019`; caveats 4 a 6 de `escolas.md`), alunos presentes na prova de matemática.

## 8. Análise posterior dos efeitos por escola

- Os efeitos por escola que o modelo devolve (BLUPs) são encolhidos em direção à média, mais ainda em escolas com poucos alunos pobres. A distribuição empírica parece menos dispersa do que é de fato. Considerar isso na interpretação.
