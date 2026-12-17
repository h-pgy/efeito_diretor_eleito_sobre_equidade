"""Base do tratamento de variáveis de uma tabela (recodificações)."""

import textwrap
from abc import ABC, abstractmethod
from collections.abc import Mapping

import pandas as pd

from src.pipeline.extracao.data_loader.filtros.exceptions import ColunaAusenteError
from src.pipeline.tratamento.variaveis.base.chaves import CHAVES_PADRAO
from src.pipeline.tratamento.variaveis.base.papel import Papel
from src.pipeline.tratamento.variaveis.exceptions import PapeisInvalidosError, TratamentoInvalidoError
from src.utils.formatacao import fmt_int
from src.utils.nomes_colunas import padronizar_colunas

LARGURA = 78


class BaseTratamento(ABC):
    """Tratamento das variáveis de uma tabela de uma fonte e ano.

    Roda depois dos filtros e antes do merge. Faz só recodificações que não
    dependem da amostra final (ex.: forma de acesso → eleito/concursado/
    indicado, raça, itens do INSE no padrão do INEP). O que depende da
    amostra final (θ do INSE, corte de pobreza, composição da escola) fica
    para depois do merge.

    A subclasse define `colunas` e implementa `tratar`, usando os nomes
    originais dos microdados (os do dicionário). O `__call__`:
        1. confere se `colunas` existem (`ColunaAusenteError`);
        2. chama `tratar` numa cópia da entrada;
        3. garante que as linhas são as mesmas, na mesma ordem
           (`TratamentoInvalidoError`): tratamento cria e altera colunas,
           não tira linha;
        4. padroniza os nomes de todas as colunas em snake_case minúsculo
           (`utils.nomes_colunas`). Da saída em diante, os nomes são
           minúsculos: `ID_ESCOLA` vira `id_escola`. As chaves que mudam de
           nome entre fontes ganham um nome só (`chaves.py`): `CO_ENTIDADE`
           do Censo também vira `id_escola`, e `CO_MUNICIPIO`, `id_municipio`;
        5. confere a saída contra `papeis` (`PapeisInvalidosError`): cada
           coluna tem exatamente um papel e todo papel aponta para colunas
           que saíram. Coluna sem papel não passa: ou ganha um, ou é
           descartada no `tratar`;
        6. imprime o mapa de papéis (chaves, Y, tratamento, controles, itens
           do INSE). `verbose=False` (no construtor ou no dispatch) cala;
           `resumo()` devolve o texto para imprimir de novo.

    Tratamentos devem ser sem estado (fora o último resumo). Se precisar de
    parâmetro, receba no `__init__`.

    Attributes:
        colunas: colunas que o tratamento lê (nomes originais).
        descricao: frase curta do que o tratamento faz.
        papeis: `{Papel: colunas da saída}`, com os nomes em snake_case.
            Fica em `<fonte>/ano_XXXX/mapeamento_colunas.py`, um dicionário por tabela,
            para ser recuperado depois sem rodar o tratamento.
        UNIDADE: o que cada linha é, para o print ("alunos", "gestores"...).

    Exemplo:
        class TratamentoGestorCenso2019(BaseTratamento):
            colunas = ("TP_TIPO_ACESSO_CARGO",)
            descricao = "Recodifica a forma de acesso ao cargo"
            papeis = GESTOR  # de censo/ano_2019/mapeamento_colunas.py
            UNIDADE = "gestores"

            def tratar(self, df):
                df["FORMA_ACESSO"] = df["TP_TIPO_ACESSO_CARGO"].map({...})
                return df

        CensoTratamentoDispatch(2019).gestor()(df_gestor)
    """

    colunas: tuple[str, ...] = ()
    descricao: str = ""
    papeis: Mapping[Papel, tuple[str, ...]] = {}
    UNIDADE: str = "linhas"

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self._resumo = ""

    @abstractmethod
    def tratar(self, df: pd.DataFrame) -> pd.DataFrame:
        """Recodifica as variáveis de `df` (já é uma cópia: pode alterar)."""

    def validar_colunas(self, df: pd.DataFrame) -> None:
        """Levanta `ColunaAusenteError` se faltar alguma coluna do tratamento."""
        faltando = [c for c in self.colunas if c not in df.columns]
        if faltando:
            raise ColunaAusenteError(faltando, df.columns)

    def validar_saida(self, entrada: pd.DataFrame, saida: object) -> None:
        """Levanta `TratamentoInvalidoError` se `saida` não tiver as mesmas linhas de `entrada`."""
        nome = type(self).__name__
        if not isinstance(saida, pd.DataFrame):
            raise TratamentoInvalidoError(f"{nome}.tratar deve devolver DataFrame, devolveu {type(saida)}")
        if not saida.index.equals(entrada.index):
            raise TratamentoInvalidoError(
                f"{nome} mexeu nas linhas; tratamento só cria e altera colunas (tirar linha é de filtro)"
            )

    def validar_papeis(self, saida: pd.DataFrame) -> None:
        """Levanta `PapeisInvalidosError` se as colunas de `saida` não baterem com `papeis`."""
        nome = type(self).__name__
        if not self.papeis:
            raise PapeisInvalidosError(f"{nome} não declara `papeis`")
        com_papel = [c for cols in self.papeis.values() for c in cols]
        repetidas = sorted({c for c in com_papel if com_papel.count(c) > 1})
        sem_papel = [c for c in saida.columns if c not in com_papel]
        ausentes = [c for c in com_papel if c not in saida.columns]
        problemas = []
        if repetidas:
            problemas.append(f"colunas com mais de um papel: {repetidas}")
        if sem_papel:
            problemas.append(f"colunas da saída sem papel: {sem_papel}")
        if ausentes:
            problemas.append(f"colunas com papel que não saíram: {ausentes}")
        if problemas:
            raise PapeisInvalidosError(f"{nome}: " + "; ".join(problemas))

    def _formatar_resumo(self, saida: pd.DataFrame) -> str:
        rotulo = max(len(f"{p} ({len(self.papeis.get(p, ()))})") for p in Papel) + 2
        linhas = [
            "═" * LARGURA,
            f"{type(self).__name__} · {fmt_int(len(saida))} {self.UNIDADE} · {len(saida.columns)} colunas",
            "─" * LARGURA,
        ]
        for papel in Papel:
            cols = self.papeis.get(papel, ())
            if not cols:
                continue
            texto = textwrap.fill(
                ", ".join(cols),
                width=LARGURA,
                initial_indent=f"{papel} ({len(cols)})".ljust(rotulo),
                subsequent_indent=" " * rotulo,
            )
            linhas.append(texto)
        linhas.append("═" * LARGURA)
        return "\n".join(linhas)

    def resumo(self) -> str:
        """O mapa de papéis impresso na última chamada (vazio se ainda não rodou)."""
        return self._resumo

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        self.validar_colunas(df)
        saida = self.tratar(df.copy())
        self.validar_saida(df, saida)
        saida = padronizar_colunas(saida, CHAVES_PADRAO)
        self.validar_papeis(saida)
        self._resumo = self._formatar_resumo(saida)
        if self.verbose:
            print(self._resumo)
        return saida

    def __repr__(self) -> str:
        return f"{type(self).__name__}(colunas={self.colunas})"
