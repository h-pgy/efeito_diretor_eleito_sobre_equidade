"""Registro de uma junção do merge: quantos alunos e escolas entraram e saíram."""

from dataclasses import dataclass

from src.utils.formatacao import fmt_int, fmt_pct


@dataclass(frozen=True)
class PassoMerge:
    """O resultado de juntar uma tabela de escola aos alunos, para o print e o relatório.

    Quem sai é o aluno cuja escola não está na tabela (`left_only` do
    `indicator`). Numa junção aluno × escola não há `right_only` no
    resultado: escolas da tabela sem aluno simplesmente não entram.

    Attributes:
        tabela: nome da tabela juntada.
        descricao: `descricao` da `TabelaEscola`.
        alunos_antes, alunos_depois: alunos antes e depois da junção.
        escolas_antes, escolas_depois: escolas distintas dos alunos antes e
            depois da junção.
    """

    tabela: str
    descricao: str
    alunos_antes: int
    alunos_depois: int
    escolas_antes: int
    escolas_depois: int

    @property
    def alunos_removidos(self) -> int:
        return self.alunos_antes - self.alunos_depois

    @property
    def pct_alunos_removidos(self) -> float:
        """Percentual de alunos removidos em relação à entrada da junção (0 a 100)."""
        return 100 * self.alunos_removidos / self.alunos_antes if self.alunos_antes else 0.0

    @property
    def escolas_removidas(self) -> int:
        return self.escolas_antes - self.escolas_depois

    def formatar(self, prefixo: str = "", largura: int = 0) -> str:
        """Texto da junção em três linhas: tabela, descrição e contagens.

        Args:
            prefixo: vai antes do nome; as linhas seguintes são recuadas
                pelo mesmo tamanho, para alinhar.
            largura: largura mínima dos números, para alinhar várias
                junções em coluna.
        """
        recuo = " " * len(prefixo)
        contagem = (
            f"{fmt_int(self.alunos_antes):>{largura}} → {fmt_int(self.alunos_depois):>{largura}} alunos"
            f"   −{fmt_int(self.alunos_removidos)} ({fmt_pct(self.alunos_removidos, self.alunos_antes)})"
            f"   escolas {fmt_int(self.escolas_antes)} → {fmt_int(self.escolas_depois)}"
            f" (−{fmt_int(self.escolas_removidas)})"
        )
        linhas = [f"{prefixo}+ {self.tabela}"]
        if self.descricao:
            linhas.append(f"{recuo}{self.descricao}")
        linhas.append(f"{recuo}{contagem}")
        return "\n".join(linhas)
