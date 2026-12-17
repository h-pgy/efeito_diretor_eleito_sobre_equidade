"""Filtro de colunas: restringe quais colunas o loader lê."""

from collections.abc import Iterable

from src.pipeline.extracao.data_loader.filtros.exceptions import ColunaAusenteError


class FiltroColunas:
    """Lista das colunas que o loader deve ler; as demais nem são carregadas.

    Diferente dos filtros de linhas (`Filtro`/`BaseFiltro`), este não recebe
    nem devolve DataFrame: só diz ao loader quais colunas ler do cache. As
    colunas de um filtro de linhas são lidas mesmo fora desta lista (para o
    filtro funcionar) e descartadas no fim. `usecols`, se passado junto,
    escolhe dentro destas colunas.

    Args:
        colunas: nomes das colunas a ler, ex.: `["ID_ESCOLA", "PROFICIENCIA_MT"]`.

    Exemplo:
        SaebDispatch(2019).alunos()(filtro_colunas=FiltroColunas(["ID_ALUNO", "ID_ESCOLA"]))
    """

    def __init__(self, colunas: Iterable[str]):
        if isinstance(colunas, (str, bytes)):
            raise TypeError(f"colunas deve ser uma coleção de nomes, veio {colunas!r}")
        lista = list(colunas)
        if not lista:
            raise ValueError("FiltroColunas precisa de pelo menos uma coluna.")
        invalidas = [c for c in lista if not isinstance(c, str)]
        if invalidas:
            raise TypeError(f"Nomes de coluna devem ser str, vieram {invalidas!r}")
        duplicadas = sorted({c for c in lista if lista.count(c) > 1})
        if duplicadas:
            raise ValueError(f"Colunas repetidas no FiltroColunas: {duplicadas}")
        self.colunas: tuple[str, ...] = tuple(lista)

    def selecionar(self, disponiveis: Iterable[str]) -> list[str]:
        """Colunas do filtro, na ordem do arquivo.

        Levanta `ColunaAusenteError` se alguma não existir nos dados.
        """
        disponiveis = list(disponiveis)
        faltando = [c for c in self.colunas if c not in disponiveis]
        if faltando:
            raise ColunaAusenteError(faltando, disponiveis)
        pedidas = set(self.colunas)
        return [c for c in disponiveis if c in pedidas]

    def __repr__(self) -> str:
        return f"FiltroColunas({list(self.colunas)})"
