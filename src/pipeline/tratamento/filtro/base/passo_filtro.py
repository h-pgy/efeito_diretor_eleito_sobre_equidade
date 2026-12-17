"""Registro de um passo de filtro: quantas linhas (e escolas) entraram e saíram."""

from dataclasses import dataclass

from src.utils.formatacao import fmt_int, fmt_pct


@dataclass(frozen=True)
class PassoFiltro:
    """O resultado de aplicar um filtro, para o print e o relatório.

    Attributes:
        filtro: nome da classe do filtro.
        descricao: `descricao` do filtro.
        antes, depois: número de linhas na entrada e na saída.
        unidade: o que cada linha é, para o print ("alunos", "gestores"...).
        escolas_antes, escolas_depois: escolas distintas na entrada e na
            saída, quando o orquestrador define `CHAVE_ESCOLA`; senão `None`.
    """

    filtro: str
    descricao: str
    antes: int
    depois: int
    unidade: str = "linhas"
    escolas_antes: int | None = None
    escolas_depois: int | None = None

    @property
    def removidas(self) -> int:
        return self.antes - self.depois

    @property
    def pct_removidas(self) -> float:
        """Percentual removido em relação à entrada do filtro (0 a 100)."""
        return 100 * self.removidas / self.antes if self.antes else 0.0

    @property
    def escolas_removidas(self) -> int | None:
        if self.escolas_antes is None or self.escolas_depois is None:
            return None
        return self.escolas_antes - self.escolas_depois

    def formatar(self, prefixo: str = "[filtro] ", largura: int = 0) -> str:
        """Texto do passo em três linhas: nome, descrição e contagens.

        Args:
            prefixo: vai antes do nome; as linhas seguintes são recuadas
                pelo mesmo tamanho, para alinhar.
            largura: largura mínima dos números, para alinhar vários passos
                em coluna (o orquestrador passa a do maior número).
        """
        recuo = " " * len(prefixo)
        contagem = (
            f"{fmt_int(self.antes):>{largura}} → {fmt_int(self.depois):>{largura}} {self.unidade}"
            f"   −{fmt_int(self.removidas)} ({fmt_pct(self.removidas, self.antes)})"
        )
        if self.escolas_removidas is not None:
            contagem += (
                f"   escolas {fmt_int(self.escolas_antes)} → {fmt_int(self.escolas_depois)}"
                f" (−{fmt_int(self.escolas_removidas)})"
            )
        linhas = [f"{prefixo}{self.filtro}"]
        if self.descricao:
            linhas.append(f"{recuo}{self.descricao}")
        linhas.append(f"{recuo}{contagem}")
        return "\n".join(linhas)
