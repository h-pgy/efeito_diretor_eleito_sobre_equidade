"""Base dos dispatches por fonte e ano, comum a todas as etapas do pipeline."""

from typing import Any, Generic, TypeVar

T = TypeVar("T")


class BaseDispatch(Generic[T]):
    """Factory de objetos de uma etapa (loaders, filtros...) de uma fonte, por ano.

    Cada fonte (SAEB, Censo) de cada etapa cria uma subclasse com um método por
    tabela (ex.: `alunos()`), que devolve o objeto daquela tabela no ano
    escolhido. Os kwargs dos métodos vão para o construtor do objeto.

    A subclasse define:
        FONTE: nome da fonte, para as mensagens de erro.
        ETAPA: o que o dispatch devolve (ex.: "loader", "filtros").
        ANOS: anos suportados pela fonte.

    Exemplo:
        SaebDispatch(2019).alunos()   # -> AlunosSaeb2019
        CensoDispatch(2019).escolas(filtro=FiltroValores({"CO_UF": [35]}))
    """

    FONTE: str = ""
    ETAPA: str = ""
    ANOS: tuple[int, ...] = ()

    def __init__(self, ano: int):
        if ano not in self.ANOS:
            raise ValueError(f"{self.FONTE}: ano {ano} não suportado. Anos válidos: {self.ANOS}")
        self.ano = ano

    def _resolve(self, registro: dict[int, type[T]], tabela: str, **kwargs: Any) -> T:
        """Instancia a classe de `tabela` registrada para `self.ano`."""
        classe = registro.get(self.ano)
        if classe is None:
            raise NotImplementedError(
                f"{self.FONTE} {self.ano}: {self.ETAPA} da tabela '{tabela}' "
                "ainda não implementado."
            )
        return classe(**kwargs)
