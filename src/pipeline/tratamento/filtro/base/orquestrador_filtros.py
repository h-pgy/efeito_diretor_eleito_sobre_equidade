"""Orquestrador que aplica uma sequência ordenada de filtros (padrão command)."""

from collections.abc import Sequence

import pandas as pd

from src.pipeline.tratamento.filtro.base.base_filtro_tratamento import BaseFiltroTratamento
from src.pipeline.tratamento.filtro.base.passo_filtro import PassoFiltro
from src.pipeline.tratamento.filtro.exceptions import FiltroInvalidoError
from src.utils.formatacao import fmt_int, fmt_pct

COLUNAS_RELATORIO = (
    "ordem",
    "filtro",
    "descricao",
    "linhas_antes",
    "linhas_depois",
    "removidas",
    "pct_removidas",
    "pct_acumulado",
    "escolas_antes",
    "escolas_depois",
    "escolas_removidas",
)

LARGURA = 78


class OrquestradorFiltros:
    """Aplica os filtros registrados, na ordem em que foram registrados.

    Cada tabela de cada fonte e ano tem uma subclasse que registra os seus
    filtros em `FILTROS`. A ordem da tupla é a ordem de execução: cada
    filtro recebe a saída do anterior. Também dá para passar a lista no
    construtor, para testar uma sequência sem criar subclasse.

    A subclasse também pode definir:
        UNIDADE: o que cada linha é, para o print ("alunos", "gestores"...).
        CHAVE_ESCOLA: coluna do código da escola (`ID_ESCOLA`, `CO_ENTIDADE`).
            Com ela, o print e o relatório contam também as escolas
            distintas que saem em cada passo. Deixe `None` quando cada
            linha já é uma escola.

    Ao rodar, imprime um bloco com a entrada, cada filtro (o que faz,
    linhas antes → depois, removidas em número e em % da entrada do
    filtro) e o total. `verbose=False` (no construtor ou no dispatch:
    `SaebFiltrosDispatch(2019).alunos(verbose=False)`) cala o print.

    Depois de chamado, `relatorio` traz o mesmo fluxo num DataFrame, e
    `resumo()` devolve o texto do bloco para imprimir de novo.

    Exemplo:
        class FiltrosAlunosSaeb2019(OrquestradorFiltros):
            UNIDADE = "alunos"
            CHAVE_ESCOLA = "ID_ESCOLA"
            FILTROS = (
                FiltroPresentes(),
                FiltroComProficiencia(),
            )

        orq = FiltrosAlunosSaeb2019()
        df_filtrado = orq(df_alunos)
        orq.relatorio
    """

    FILTROS: tuple[BaseFiltroTratamento, ...] = ()
    UNIDADE: str = "linhas"
    CHAVE_ESCOLA: str | None = None

    def __init__(
        self,
        filtros: Sequence[BaseFiltroTratamento] | None = None,
        verbose: bool = True,
    ):
        self.filtros = tuple(self.FILTROS if filtros is None else filtros)
        for f in self.filtros:
            if not isinstance(f, BaseFiltroTratamento):
                raise FiltroInvalidoError(
                    f"{type(self).__name__}: {f!r} não é BaseFiltroTratamento"
                )
        self.verbose = verbose
        self._passos: list[PassoFiltro] = []

    @property
    def relatorio(self) -> pd.DataFrame:
        """Linhas (e escolas) antes e depois de cada filtro na última chamada.

        `pct_removidas` é sobre a entrada do filtro; `pct_acumulado` é o
        total removido até aquele filtro, sobre a entrada do orquestrador.
        """
        if not self._passos:
            return pd.DataFrame(columns=list(COLUNAS_RELATORIO))
        inicial = self._passos[0].antes
        registros = [
            (
                ordem,
                p.filtro,
                p.descricao,
                p.antes,
                p.depois,
                p.removidas,
                round(p.pct_removidas, 2),
                round(100 * (inicial - p.depois) / inicial, 2) if inicial else 0.0,
                p.escolas_antes,
                p.escolas_depois,
                p.escolas_removidas,
            )
            for ordem, p in enumerate(self._passos, start=1)
        ]
        relatorio = pd.DataFrame(registros, columns=list(COLUNAS_RELATORIO))
        if self.CHAVE_ESCOLA is None:
            relatorio = relatorio.drop(columns=["escolas_antes", "escolas_depois", "escolas_removidas"])
        return relatorio

    def _n_escolas(self, df: pd.DataFrame) -> int | None:
        if self.CHAVE_ESCOLA is None:
            return None
        if self.CHAVE_ESCOLA not in df.columns:
            raise FiltroInvalidoError(
                f"{type(self).__name__}: CHAVE_ESCOLA '{self.CHAVE_ESCOLA}' não está no DataFrame"
            )
        return int(df[self.CHAVE_ESCOLA].nunique())

    def _contagem(self, linhas: int, escolas: int | None) -> str:
        texto = f"{fmt_int(linhas)} {self.UNIDADE}"
        if escolas is not None:
            texto += f" · {fmt_int(escolas)} escolas"
        return texto

    def _cabecalho(self, linhas: int, escolas: int | None) -> str:
        n = len(self.filtros)
        return "\n".join([
            "═" * LARGURA,
            f"{type(self).__name__} · {n} filtro{'s' if n != 1 else ''}",
            f"entrada: {self._contagem(linhas, escolas)}",
            "─" * LARGURA,
        ])

    def _rodape(self) -> str:
        inicio, fim = self._passos[0], self._passos[-1]
        removidas = inicio.antes - fim.depois
        total = f"total:   −{fmt_int(removidas)} {self.UNIDADE} ({fmt_pct(removidas, inicio.antes)})"
        if self.CHAVE_ESCOLA is not None:
            escolas = inicio.escolas_antes - fim.escolas_depois
            total += f" · −{fmt_int(escolas)} escolas ({fmt_pct(escolas, inicio.escolas_antes)})"
        return "\n".join([
            "─" * LARGURA,
            f"saída:   {self._contagem(fim.depois, fim.escolas_depois)}",
            total,
            "═" * LARGURA,
        ])

    def _formatar_passo(self, ordem: int, passo: PassoFiltro) -> str:
        largura_ordem = len(str(len(self.filtros)))
        largura_num = len(fmt_int(self._passos[0].antes))
        return passo.formatar(prefixo=f"{ordem:>{largura_ordem}}. ", largura=largura_num)

    def resumo(self) -> str:
        """O bloco impresso na última chamada (vazio se ainda não rodou)."""
        if not self._passos:
            return ""
        primeiro = self._passos[0]
        partes = [self._cabecalho(primeiro.antes, primeiro.escolas_antes)]
        partes += [self._formatar_passo(i, p) for i, p in enumerate(self._passos, start=1)]
        partes.append(self._rodape())
        return "\n".join(partes)

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        self._passos = []
        escolas = self._n_escolas(df)
        if self.verbose:
            print(self._cabecalho(len(df), escolas))
        for ordem, filtro in enumerate(self.filtros, start=1):
            antes, escolas_antes = len(df), escolas
            df = filtro.executar(df)
            escolas = self._n_escolas(df)
            passo = PassoFiltro(
                filtro=type(filtro).__name__,
                descricao=filtro.descricao,
                antes=antes,
                depois=len(df),
                unidade=self.UNIDADE,
                escolas_antes=escolas_antes,
                escolas_depois=escolas,
            )
            self._passos.append(passo)
            if self.verbose:
                print(self._formatar_passo(ordem, passo))
        if self.verbose and self._passos:
            print(self._rodape())
        return df

    def __repr__(self) -> str:
        nomes = ", ".join(type(f).__name__ for f in self.filtros)
        return f"{type(self).__name__}([{nomes}])"
