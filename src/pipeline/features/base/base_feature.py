"""Base das features da base do estudo (depois do merge)."""

import textwrap
from abc import ABC, abstractmethod
from collections.abc import Mapping

import pandas as pd

from src.pipeline.extracao.data_loader.filtros.exceptions import ColunaAusenteError
from src.pipeline.features.exceptions import FeatureInvalidaError, ValorInvalidoError
from src.pipeline.tratamento.variaveis.base import Papel
from src.utils.formatacao import fmt_int, fmt_pct

LARGURA = 78


class BaseFeature(ABC):
    """Uma feature calculada sobre a base do estudo (um aluno por linha, já com o merge).

    Roda depois do merge: aqui entra o que só existe com as tabelas juntas
    (razões por aluno) ou o que depende da amostra final (θ do INSE, corte
    de pobreza, composição da escola). Roteiro em
    `notas/metodologia/ordem_pipeline.md`.

    A subclasse define `colunas`, `criadas`, `descartadas` e `descricao` e
    implementa `calcular`. O `__call__`:
        1. confere que `colunas` e `descartadas` existem (`ColunaAusenteError`)
           e que nenhuma coluna de `criadas` já está na base
           (`FeatureInvalidaError`);
        2. chama `calcular` numa cópia da entrada;
        3. confere a saída (`FeatureInvalidaError`): DataFrame, as mesmas
           linhas na mesma ordem (tirar linha é de filtro), e as colunas
           exatamente as da entrada, menos `descartadas`, mais `criadas`;
        4. imprime um bloco com as colunas criadas (por papel), as
           descartadas e os NA de cada coluna criada, em alunos e em
           escolas, e as linhas de `detalhes(saida)`, se a subclasse as
           definir. `verbose=False` (no construtor ou no dispatch) cala;
           `resumo()` devolve o texto.

    `papeis(entrada)` devolve o mapa de papéis da saída a partir do da
    entrada (ex.: `merge.papeis`): tira as descartadas e põe as criadas.

    Feature da escola (constante dentro dela) se calcula no nível da escola
    e depois volta para os alunos: `_por_escola` dá uma linha por escola e
    confere que as colunas são mesmo constantes dentro de cada uma.

    Attributes:
        colunas: colunas que a feature lê.
        criadas: `{Papel: colunas criadas}`. Fica em
            `ano_XXXX/mapeamento_colunas.py`, um dicionário por feature.
        descartadas: colunas que saem da base (ex.: os absolutos que viraram
            razão). Podem estar também em `colunas`.
        descricao: frase curta do que a feature faz.
        CHAVE_ESCOLA: a chave da escola na base.

    Exemplo:
        razoes = FeaturesDispatch(2019).razoes_por_aluno()
        base = razoes(base)
        papeis = razoes.papeis(merge.papeis)
    """

    colunas: tuple[str, ...] = ()
    criadas: Mapping[Papel, tuple[str, ...]] = {}
    descartadas: tuple[str, ...] = ()
    descricao: str = ""
    CHAVE_ESCOLA: str = "id_escola"

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self._resumo = ""

    @abstractmethod
    def calcular(self, df: pd.DataFrame) -> pd.DataFrame:
        """Cria as colunas de `criadas` e tira as de `descartadas` (`df` já é uma cópia)."""

    # ── papéis ─────────────────────────────────────────────────────────

    @property
    def nomes_criadas(self) -> tuple[str, ...]:
        """As colunas criadas, na ordem dos papéis."""
        return tuple(c for p in Papel for c in self.criadas.get(p, ()))

    def papeis(self, entrada: Mapping[Papel, tuple[str, ...]]) -> dict[Papel, tuple[str, ...]]:
        """O mapa de papéis da saída: o de `entrada` sem as descartadas e com as criadas."""
        papeis: dict[Papel, tuple[str, ...]] = {}
        for papel in Papel:
            atuais = tuple(c for c in entrada.get(papel, ()) if c not in self.descartadas)
            novas = tuple(c for c in self.criadas.get(papel, ()) if c not in atuais)
            if atuais or novas:
                papeis[papel] = atuais + novas
        return papeis

    # ── validações ─────────────────────────────────────────────────────

    def validar_entrada(self, df: pd.DataFrame) -> None:
        """Levanta erro se faltar coluna lida ou descartada, ou se uma criada já existir."""
        necessarias = (self.CHAVE_ESCOLA, *self.colunas, *self.descartadas)
        faltando = [c for c in dict.fromkeys(necessarias) if c not in df.columns]
        if faltando:
            raise ColunaAusenteError(faltando, df.columns)
        existentes = [c for c in self.nomes_criadas if c in df.columns]
        if existentes:
            raise FeatureInvalidaError(f"{type(self).__name__}: colunas a criar já estão na base: {existentes}")

    def validar_saida(self, entrada: pd.DataFrame, saida: object) -> None:
        """Levanta `FeatureInvalidaError` se a saída mexer nas linhas ou não tiver as colunas esperadas."""
        nome = type(self).__name__
        if not isinstance(saida, pd.DataFrame):
            raise FeatureInvalidaError(f"{nome}.calcular deve devolver DataFrame, devolveu {type(saida)}")
        if not saida.index.equals(entrada.index):
            raise FeatureInvalidaError(f"{nome} mexeu nas linhas; feature só cria e descarta colunas")
        esperadas = [c for c in entrada.columns if c not in self.descartadas] + list(self.nomes_criadas)
        sobrando = [c for c in saida.columns if c not in esperadas]
        faltando = [c for c in esperadas if c not in saida.columns]
        if sobrando or faltando:
            raise FeatureInvalidaError(
                f"{nome}: colunas da saída não batem; inesperadas {sobrando}, faltando {faltando}"
            )

    # ── apoio ──────────────────────────────────────────────────────────

    def _por_escola(self, df: pd.DataFrame, colunas: tuple[str, ...]) -> pd.DataFrame:
        """Uma linha por escola com `colunas`, indexada pela chave da escola.

        Levanta `ValorInvalidoError` se alguma coluna variar dentro da escola
        (NA conta como valor: escola com NA num aluno e número noutro varia).
        """
        sub = df[[self.CHAVE_ESCOLA, *colunas]]
        variam = [
            c
            for c in colunas
            if int((sub.groupby(self.CHAVE_ESCOLA)[c].nunique(dropna=False) > 1).sum())
        ]
        if variam:
            raise ValorInvalidoError(
                f"{type(self).__name__}: colunas que deviam ser da escola variam dentro dela: {variam}"
            )
        return sub.drop_duplicates(subset=self.CHAVE_ESCOLA).set_index(self.CHAVE_ESCOLA)

    # ── print ──────────────────────────────────────────────────────────

    def _formatar_resumo(self, saida: pd.DataFrame) -> str:
        alunos = len(saida)
        escolas = int(saida[self.CHAVE_ESCOLA].nunique())
        rotulo = max(
            [len(f"{p} ({len(c)})") for p, c in self.criadas.items()] + [len("descartadas (00)")]
        ) + 2
        linhas = [
            "═" * LARGURA,
            f"{type(self).__name__} · {fmt_int(alunos)} alunos · {fmt_int(escolas)} escolas · {len(saida.columns)} colunas",
        ]
        if self.descricao:
            linhas.append(textwrap.fill(self.descricao, width=LARGURA))
        linhas.append("─" * LARGURA)

        def bloco(titulo: str, cols: tuple[str, ...]) -> None:
            linhas.append(textwrap.fill(
                ", ".join(cols),
                width=LARGURA,
                initial_indent=f"{titulo} ({len(cols)})".ljust(rotulo),
                subsequent_indent=" " * rotulo,
            ))

        for papel in Papel:
            if self.criadas.get(papel):
                bloco(str(papel), self.criadas[papel])
        if self.descartadas:
            bloco("descartadas", self.descartadas)

        linhas.append("─" * LARGURA)
        largura_nome = max(len(c) for c in self.nomes_criadas) if self.nomes_criadas else 0
        for coluna in self.nomes_criadas:
            na = saida[coluna].isna()
            na_alunos = int(na.sum())
            na_escolas = int(saida.loc[na, self.CHAVE_ESCOLA].nunique())
            linhas.append(
                f"NA {coluna:<{largura_nome}}  {fmt_int(na_alunos)} alunos ({fmt_pct(na_alunos, alunos)})"
                f" · {fmt_int(na_escolas)} escolas ({fmt_pct(na_escolas, escolas)})"
            )
        extras = self.detalhes(saida)
        if extras:
            linhas.append("─" * LARGURA)
            linhas.extend(extras)
        linhas.append("═" * LARGURA)
        return "\n".join(linhas)

    def detalhes(self, saida: pd.DataFrame) -> list[str]:
        """Linhas extras do print, próprias da feature (ex.: convergência da TRI). Padrão: nenhuma."""
        return []

    def resumo(self) -> str:
        """O bloco impresso na última chamada (vazio se ainda não rodou)."""
        return self._resumo

    # ── execução ───────────────────────────────────────────────────────

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validar_entrada(df)
        saida = self.calcular(df.copy())
        self.validar_saida(df, saida)
        self._resumo = self._formatar_resumo(saida)
        if self.verbose:
            print(self._resumo)
        return saida

    def __repr__(self) -> str:
        return f"{type(self).__name__}(criadas={self.nomes_criadas}, descartadas={self.descartadas})"
