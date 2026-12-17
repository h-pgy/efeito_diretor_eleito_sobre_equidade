"""Base dos dispatches por fonte: escolhem o loader certo de acordo com o ano."""

from typing import Any

from src.domain.extracao.data_loader.base.base_loader import BaseLoader


class BaseDispatch:
    """Factory de loaders de uma fonte, inicializada com o ano.

    Cada fonte (SAEB, Censo) cria uma subclasse com um método por tabela
    (ex.: `alunos()`), que devolve o loader daquela tabela no ano escolhido.

    Os kwargs dos métodos vão para o loader (ex.: `filtro`, `usecols`).

    Exemplo:
        SaebDispatch(2019).alunos()   # -> AlunosSaeb2019
        CensoDispatch(2019).escolas(filtro=FiltroValores({"CO_UF": [35]}))
    """

    FONTE: str = ""
    ANOS: tuple[int, ...] = ()

    def __init__(self, ano: int):
        if ano not in self.ANOS:
            raise ValueError(f"{self.FONTE}: ano {ano} não suportado. Anos válidos: {self.ANOS}")
        self.ano = ano

    def _resolve(
        self, registro: dict[int, type[BaseLoader]], tabela: str, **kwargs: Any
    ) -> BaseLoader:
        """Instancia o loader de `tabela` registrado para `self.ano`."""
        loader = registro.get(self.ano)
        if loader is None:
            raise NotImplementedError(
                f"{self.FONTE} {self.ano}: loader da tabela '{tabela}' ainda não implementado."
            )
        return loader(**kwargs)
