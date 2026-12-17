"""Base do merge: junta as tabelas de escola aos alunos, uma a uma, e registra as perdas."""

from collections.abc import Mapping

import pandas as pd

from src.pipeline.merge.base.passo_merge import PassoMerge
from src.pipeline.merge.base.tabela_escola import TabelaEscola
from src.pipeline.merge.exceptions import MergeInvalidoError
from src.pipeline.tratamento.variaveis.base import Papel
from src.utils.formatacao import fmt_int, fmt_pct

COLUNAS_RELATORIO = (
    "ordem",
    "tabela",
    "descricao",
    "alunos_antes",
    "alunos_depois",
    "alunos_removidos",
    "pct_alunos_removidos",
    "pct_acumulado",
    "escolas_antes",
    "escolas_depois",
    "escolas_removidas",
)

LARGURA = 78


class BaseMerge:
    """Junta as tabelas de escola aos alunos e guarda quem saiu em cada junção.

    A base é o aluno do SAEB (uma linha por `CHAVE_ALUNO`); cada tabela de
    escola (uma linha por `CHAVE_ESCOLA`) entra por left join, na ordem de
    `TABELAS`. Só a escola cruza entre SAEB e Censo (`notas/metodologia/merges.md`).

    As tabelas chegam já tratadas (`tratamento/variaveis/`), com os nomes em
    snake_case e as chaves padronizadas (`id_escola`). As colunas **não**
    ganham prefixo por fonte: os mapeamentos de papéis garantem nomes
    únicos, e o merge levanta erro se duas tabelas trouxerem a mesma coluna.
    Assim, os mapas de `mapeamento_colunas.py` continuam valendo depois do
    merge, e `papeis` dá a união deles.

    Em cada junção, o `__call__`:
        1. confere que a tabela tem exatamente as colunas do seu mapeamento
           de papéis, que a chave da escola é única e do mesmo tipo dos dois
           lados e que nenhuma coluna colide com as que já estão na base;
        2. faz o left join com `validate="m:1"` e `indicator=True`;
        3. registra os alunos e as escolas que ficaram sem par
           (`left_only`) e fica só com `both`;
        4. confere que o aluno continua único.

    Ao rodar, imprime um bloco com a entrada, cada junção (alunos antes →
    depois, removidos em número e em % da entrada da junção, escolas) e o
    total. `verbose=False` (no construtor ou no dispatch) cala o print.
    Depois, `relatorio` traz o mesmo fluxo num DataFrame, e `resumo()`
    devolve o texto do bloco.

    A subclasse (uma por ano) define:
        PAPEIS_ALUNOS: o mapeamento de papéis da tabela de alunos.
        TABELAS: as `TabelaEscola`, na ordem das junções.
    e um `__init__` com uma tabela por argumento, que chama
    `super().__init__({nome: df, ...}, verbose)`.

    Exemplo:
        merge = MergeDispatch(2019).base_estudo(escolas=esc, gestor=ges, matricula=mat)
        base = merge(alunos)
        merge.relatorio
        merge.papeis[Papel.INSE]
    """

    CHAVE_ALUNO: str = "id_aluno"
    CHAVE_ESCOLA: str = "id_escola"
    PAPEIS_ALUNOS: Mapping[Papel, tuple[str, ...]] = {}
    TABELAS: tuple[TabelaEscola, ...] = ()

    def __init__(self, tabelas: Mapping[str, pd.DataFrame], verbose: bool = True):
        nome = type(self).__name__
        esperadas = [t.nome for t in self.TABELAS]
        faltando = [n for n in esperadas if n not in tabelas]
        sobrando = [n for n in tabelas if n not in esperadas]
        if faltando or sobrando:
            raise MergeInvalidoError(f"{nome}: tabelas faltando {faltando}, tabelas não previstas {sobrando}")
        for tabela in self.TABELAS:
            df = tabelas[tabela.nome]
            if not isinstance(df, pd.DataFrame):
                raise MergeInvalidoError(f"{nome}: '{tabela.nome}' deve ser DataFrame, veio {type(df)}")
            self._validar_colunas(df, tabela.papeis, tabela.nome)
            self._validar_unica(df, self.CHAVE_ESCOLA, tabela.nome)
        self.tabelas = dict(tabelas)
        self.verbose = verbose
        self._passos: list[PassoMerge] = []
        self._n_colunas = 0

    # ── papéis ─────────────────────────────────────────────────────────

    @property
    def papeis(self) -> dict[Papel, tuple[str, ...]]:
        """`{Papel: colunas}` da saída: a união dos mapeamentos dos alunos e das tabelas de escola.

        A chave da escola, que aparece em todas as tabelas, entra uma vez só.
        """
        papeis: dict[Papel, tuple[str, ...]] = {}
        for mapa in (self.PAPEIS_ALUNOS, *(t.papeis for t in self.TABELAS)):
            for papel, colunas in mapa.items():
                atuais = papeis.get(papel, ())
                papeis[papel] = atuais + tuple(c for c in colunas if c not in atuais)
        return {p: papeis[p] for p in Papel if p in papeis}

    # ── validações ─────────────────────────────────────────────────────

    def _validar_colunas(self, df: pd.DataFrame, papeis: Mapping[Papel, tuple[str, ...]], tabela: str) -> None:
        """Levanta `MergeInvalidoError` se as colunas de `df` não forem as do mapeamento de papéis."""
        com_papel = {c for cols in papeis.values() for c in cols}
        if self.CHAVE_ESCOLA not in com_papel:
            raise MergeInvalidoError(f"{type(self).__name__}: '{tabela}' não tem a chave '{self.CHAVE_ESCOLA}' nos papéis")
        sem_papel = [c for c in df.columns if c not in com_papel]
        ausentes = sorted(com_papel - set(df.columns))
        if sem_papel or ausentes:
            raise MergeInvalidoError(
                f"{type(self).__name__}: '{tabela}' não bate com o mapeamento de papéis; "
                f"colunas sem papel {sem_papel}, colunas com papel ausentes {ausentes}. "
                "A tabela passou pelo tratamento de variáveis?"
            )

    def _validar_unica(self, df: pd.DataFrame, chave: str, tabela: str) -> None:
        """Levanta `MergeInvalidoError` se `chave` se repetir ou tiver NA em `df`."""
        nulas = int(df[chave].isna().sum())
        repetidas = int(df[chave].duplicated().sum())
        if nulas or repetidas:
            raise MergeInvalidoError(
                f"{type(self).__name__}: '{tabela}' tem {fmt_int(repetidas)} linhas com '{chave}' repetido "
                f"e {fmt_int(nulas)} com '{chave}' NA; esperado uma linha por '{chave}'"
            )

    def _validar_juncao(self, base: pd.DataFrame, df: pd.DataFrame, tabela: str) -> None:
        """Levanta `MergeInvalidoError` se o tipo da chave diferir ou se alguma coluna colidir."""
        nome = type(self).__name__
        tipo_base, tipo_tabela = base[self.CHAVE_ESCOLA].dtype, df[self.CHAVE_ESCOLA].dtype
        if tipo_base != tipo_tabela:
            raise MergeInvalidoError(
                f"{nome}: '{self.CHAVE_ESCOLA}' é {tipo_base} nos alunos e {tipo_tabela} em '{tabela}'"
            )
        colisoes = sorted((set(base.columns) & set(df.columns)) - {self.CHAVE_ESCOLA})
        if colisoes:
            raise MergeInvalidoError(f"{nome}: '{tabela}' traz colunas que já estão na base: {colisoes}")

    # ── junção ─────────────────────────────────────────────────────────

    def _juntar(self, base: pd.DataFrame, tabela: TabelaEscola) -> tuple[pd.DataFrame, PassoMerge]:
        df = self.tabelas[tabela.nome]
        self._validar_juncao(base, df, tabela.nome)
        juntado = base.merge(df, on=self.CHAVE_ESCOLA, how="left", validate="m:1", indicator=True)
        juntado = juntado.loc[juntado["_merge"] == "both"].drop(columns="_merge").reset_index(drop=True)
        self._validar_unica(juntado, self.CHAVE_ALUNO, f"saída da junção com {tabela.nome}")
        passo = PassoMerge(
            tabela=tabela.nome,
            descricao=tabela.descricao,
            alunos_antes=len(base),
            alunos_depois=len(juntado),
            escolas_antes=int(base[self.CHAVE_ESCOLA].nunique()),
            escolas_depois=int(juntado[self.CHAVE_ESCOLA].nunique()),
        )
        return juntado, passo

    # ── relatório e print ──────────────────────────────────────────────

    @property
    def relatorio(self) -> pd.DataFrame:
        """Alunos e escolas antes e depois de cada junção na última chamada.

        `pct_alunos_removidos` é sobre a entrada da junção; `pct_acumulado`
        é o total de alunos removidos até aquela junção, sobre os alunos de
        entrada.
        """
        if not self._passos:
            return pd.DataFrame(columns=list(COLUNAS_RELATORIO))
        inicial = self._passos[0].alunos_antes
        registros = [
            (
                ordem,
                p.tabela,
                p.descricao,
                p.alunos_antes,
                p.alunos_depois,
                p.alunos_removidos,
                round(p.pct_alunos_removidos, 2),
                round(100 * (inicial - p.alunos_depois) / inicial, 2) if inicial else 0.0,
                p.escolas_antes,
                p.escolas_depois,
                p.escolas_removidas,
            )
            for ordem, p in enumerate(self._passos, start=1)
        ]
        return pd.DataFrame(registros, columns=list(COLUNAS_RELATORIO))

    def _cabecalho(self, alunos: int, escolas: int) -> str:
        n = len(self.TABELAS)
        return "\n".join([
            "═" * LARGURA,
            f"{type(self).__name__} · {n} junç{'ões' if n != 1 else 'ão'} por '{self.CHAVE_ESCOLA}'",
            f"entrada: {fmt_int(alunos)} alunos · {fmt_int(escolas)} escolas",
            "─" * LARGURA,
        ])

    def _formatar_passo(self, ordem: int, passo: PassoMerge) -> str:
        largura_ordem = len(str(len(self.TABELAS)))
        largura_num = len(fmt_int(self._passos[0].alunos_antes))
        return passo.formatar(prefixo=f"{ordem:>{largura_ordem}}. ", largura=largura_num)

    def _rodape(self, n_colunas: int) -> str:
        inicio, fim = self._passos[0], self._passos[-1]
        alunos = inicio.alunos_antes - fim.alunos_depois
        escolas = inicio.escolas_antes - fim.escolas_depois
        return "\n".join([
            "─" * LARGURA,
            f"saída:   {fmt_int(fim.alunos_depois)} alunos · {fmt_int(fim.escolas_depois)} escolas · {n_colunas} colunas",
            (
                f"total:   −{fmt_int(alunos)} alunos ({fmt_pct(alunos, inicio.alunos_antes)})"
                f" · −{fmt_int(escolas)} escolas ({fmt_pct(escolas, inicio.escolas_antes)})"
            ),
            "═" * LARGURA,
        ])

    def resumo(self) -> str:
        """O bloco impresso na última chamada (vazio se ainda não rodou)."""
        if not self._passos:
            return ""
        primeiro = self._passos[0]
        partes = [self._cabecalho(primeiro.alunos_antes, primeiro.escolas_antes)]
        partes += [self._formatar_passo(i, p) for i, p in enumerate(self._passos, start=1)]
        partes.append(self._rodape(self._n_colunas))
        return "\n".join(partes)

    # ── execução ───────────────────────────────────────────────────────

    def __call__(self, alunos: pd.DataFrame) -> pd.DataFrame:
        self._validar_colunas(alunos, self.PAPEIS_ALUNOS, "alunos")
        self._validar_unica(alunos, self.CHAVE_ALUNO, "alunos")
        self._passos = []
        base = alunos.reset_index(drop=True)
        if self.verbose:
            print(self._cabecalho(len(base), int(base[self.CHAVE_ESCOLA].nunique())))
        for ordem, tabela in enumerate(self.TABELAS, start=1):
            base, passo = self._juntar(base, tabela)
            self._passos.append(passo)
            if self.verbose:
                print(self._formatar_passo(ordem, passo))
        self._n_colunas = len(base.columns)
        if self.verbose and self._passos:
            print(self._rodape(self._n_colunas))
        return base

    def __repr__(self) -> str:
        return f"{type(self).__name__}([{', '.join(t.nome for t in self.TABELAS)}])"
