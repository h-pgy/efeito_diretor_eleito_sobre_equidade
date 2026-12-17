"""θ do INSE de 2019 por TRI (GRM no mirt), estimado na amostra do estudo."""

import numpy as np
import pandas as pd

from src.pipeline.features.ano_2019.mapeamento_colunas import THETA_INSE
from src.pipeline.features.base import BaseFeature
from src.pipeline.features.exceptions import ValorInvalidoError
from src.pipeline.tratamento.variaveis.base import Papel
from src.pipeline.tratamento.variaveis.saeb.ano_2019.mapeamento_colunas import ALUNOS
from src.utils.formatacao import fmt_int
from src.utils.tri import GradedResponseModel

_THETA, _SE, _INSE = THETA_INSE[Papel.INSE]

# Escala de divulgação do INEP: média 5 e DP 1.
MEDIA_ESCALA = 5.0
DP_ESCALA = 1.0

# Critério do INEP para o aluno receber o INSE: ao menos 8 itens válidos.
MINIMO_ITENS_VALIDOS = 8


class ThetaInse2019(BaseFeature):
    """θ do INSE por TRI, como na nota técnica do INEP, sobre a amostra do estudo (2019).

    Espera a base do estudo depois do merge, com os 15 itens `inse_*` já
    recodificados no padrão do INEP (`TratamentoAlunosSaeb2019`; lista em
    `ALUNOS[Papel.INSE]`). Roda aqui, e não antes do merge, porque o θ
    depende de quem está na amostra (`ordem_pipeline.md`, etapa 5).

    - Modelo: GRM unidimensional no `mirt`, θ por EAP
      (`GradedResponseModel`, em `src/utils/tri/`). Sem pesos: os do INEP
      não estão no microdado (`questoes_metodologicas.md`, §4).
    - `inse_theta`: o EAP. A priori é N(0, 1) na amostra, então a referência
      é "alunos do 5º ano das escolas municipais de SP da amostra", não o
      Brasil.
    - `inse_theta_se`: erro-padrão do θ (DP da posteriori), na escala do θ.
    - `inse`: transformação linear do θ para média 5 e DP 1, como o INEP
      divulga. A média e o DP são os da amostra, e não os do Brasil: a
      escala fica legível e os níveis do INEP (`PobrezaInse2019`) viram
      cortes em DP da amostra. Não muda coeficiente padronizado nenhum.
    - Todo aluno tem que ter ao menos 8 itens válidos (critério do INEP,
      garantido antes pelo `FiltroItensInse`); se não tiver,
      `ValorInvalidoError`.
    - Os itens `inse_*` ficam na base, para diagnóstico.

    Depois da chamada, `grm` guarda o modelo ajustado (`grm.parametros_`,
    `grm.alphas_`, `grm.transform(...)` para estimar 2023 com os itens de
    2019).

    Args:
        quadpts: pontos da quadratura do mirt (padrão 61, o do mirt).
        verbose: imprime o bloco da feature.

    Exemplo:
        theta = FeaturesDispatch(2019).theta_inse()
        base = theta(base)
        theta.grm.parametros_
    """

    colunas = ALUNOS[Papel.INSE]
    criadas = THETA_INSE
    descricao = (
        "θ do INSE por TRI (GRM do mirt, EAP) nos 15 itens do INEP, estimado na "
        "amostra do estudo; inse = θ em média 5 e DP 1"
    )

    def __init__(self, quadpts: int = 61, verbose: bool = True):
        super().__init__(verbose=verbose)
        self.quadpts = quadpts
        self.grm: GradedResponseModel | None = None

    def calcular(self, df: pd.DataFrame) -> pd.DataFrame:
        itens = df[list(self.colunas)]
        self._validar_itens_validos(itens)
        self.grm = GradedResponseModel(quadpts=self.quadpts).fit(itens)
        theta = self.grm.thetas_
        df[_THETA] = theta
        df[_SE] = self.grm.theta_se_
        df[_INSE] = MEDIA_ESCALA + DP_ESCALA * (theta - theta.mean()) / theta.std()
        return df

    def _validar_itens_validos(self, itens: pd.DataFrame) -> None:
        validos = itens.notna().sum(axis=1)
        poucos = int((validos < MINIMO_ITENS_VALIDOS).sum())
        if poucos:
            raise ValorInvalidoError(
                f"{type(self).__name__}: {fmt_int(poucos)} alunos com menos de "
                f"{MINIMO_ITENS_VALIDOS} itens do INSE válidos; o FiltroItensInse rodou?"
            )

    def detalhes(self, saida: pd.DataFrame) -> list[str]:
        grm = self.grm
        assert grm is not None
        theta = saida[_THETA]
        alphas = grm.alphas_
        return [
            f"GRM: {grm.n_itens_} itens · {len(grm.quad_points_)} pontos de quadratura · convergiu",
            f"discriminação (a): {np.min(alphas):.2f} a {np.max(alphas):.2f}"
            f" · correlação θ × escore bruto: {grm.correlacao_escore_bruto_:.3f}",
            f"{_THETA}: média {theta.mean():.3f} · DP {theta.std():.3f}"
            f" · mín {theta.min():.2f} · máx {theta.max():.2f}",
            f"{_SE}: média {saida[_SE].mean():.3f} · máx {saida[_SE].max():.3f}",
        ]
