# Censo Escolar 2019: MATRICULA_SUDESTE

- **Arquivo:** `DADOS/MATRICULA_SUDESTE.CSV` (delimitado por `|`; ~4,9 GB)
- **Loader:** `CensoDispatch(2019).matricula(regiao="SUDESTE", filtro=...)` -> `MatriculaCenso2019`
- **Dicionário:** `python -m src.utils.documentacao dicionario censo_escolar 2019 matricula`
- **Unidade (uma linha = ...):** matrícula (`ID_MATRICULA` é único no recorte SP municipal: verificado)
- **Tamanho:** 103 colunas. Municipais de SP (`CO_UF == 35`, `TP_DEPENDENCIA == 3`): 4.301.433 matrículas de 3.943.741 alunos (~3,7 GB em memória).

## Caveats

### 1. Arquivo grande: leitura inteira tem pico de ~44 GB de RAM

- **Status:** tratado em `src/pipeline/extracao/data_loader/base/base_loader.py:BaseLoader` (argumento `filtro`, leitura em blocos)
- **O que é:** o arquivo do Sudeste tem ~4,9 GB em disco e 19.785.845 linhas.
- **Evidência:** a leitura inteira, sem filtro, levou 90 s. O DataFrame ocupa 16,9 GB, e o processo chegou a 43,9 GB de RSS (`/usr/bin/time -v`, máquina de 64 GB). Com `FiltroValores({"CO_UF": [35], "TP_DEPENDENCIA": [3]})`, a leitura leva ~35 s e o resultado ocupa 3,7 GB.
- **Impacto no estudo:** cabe numa máquina de 64 GB, mas deixa pouca folga para o resto do notebook.
- **Como tratar:** passar um `filtro` (e, se possível, `usecols`).

### 2. Um aluno pode ter mais de uma matrícula

- **Status:** tratado em `src/pipeline/tratamento/filtro/censo/ano_2019/filtros/filtro_matricula_escolarizacao.py:FiltroMatriculaEscolarizacao` e `src/pipeline/tratamento/variaveis/censo/ano_2019/matricula.py:AgregacaoMatriculaCenso2019`
- **O que é:** `ID_ALUNO` se repete (por exemplo, escolarização mais atividade complementar ou AEE).
- **Evidência:** no recorte SP municipal, 4.301.433 matrículas para 3.943.741 `ID_ALUNO` distintos.
- **Impacto no estudo:** contar alunos por escola com `len()` superestima. Um join por aluno duplica linhas.
- **Como tratar:** só valem as matrículas de escolarização (`TP_TIPO_ATENDIMENTO_TURMA` 1 ou 2), o que tira 362.311 matrículas de atividade complementar e AEE no recorte. Mesmo assim, 159 pares escola-aluno das escolas elegíveis têm duas matrículas de escolarização, então a agregação conta `ID_ALUNO` distintos (por escola e por turma), não linhas.

### 3. `ID_ALUNO` do Censo não cruza com o SAEB

- **Status:** aberto
- **O que é:** o `ID_ALUNO` do Censo é um hash do código INEP do aluno, e o SAEB tem um `ID_ALUNO` próprio. Os dois não cruzam.
- **Evidência:** dicionário do Censo: `ID_ALUNO` é "Código do aluno (ID_INEP)", CHAR de 32 posições. No arquivo, é hexadecimal (ex.: `2CD712F0670B8A5F7CD524895C8D6C09`). No SAEB 2019, é inteiro sequencial (ex.: `34861425`).
- **Impacto no estudo:** a matrícula só deve cruzar com o SAEB no nível da escola (`CO_ENTIDADE` = `ID_ESCOLA`).
- **Como tratar:** usar a matrícula só para agregados de escola. Inclui o controle de deficiência: o SAEB 2019 não tem essa informação (`notas/caveats/saeb/2019/ts_aluno_5ef.md`, caveat 6), então ela só poderia entrar como proporção de alunos com deficiência no 5º ano da escola. Decidido em 2026-12-17: a matrícula entra agregada por escola (total de alunos e média de alunos por turma). A deficiência continua só para robustez.
