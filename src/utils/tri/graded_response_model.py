"""Modelo de resposta gradual (GRM, Samejima) ajustado pelo `mirt` do R, via rpy2."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import numpy as np
import pandas as pd
from scipy.special import logsumexp

from src.utils.tri.exceptions import (
    AjusteInvalidoError,
    ModeloNaoAjustadoError,
    RespostasInvalidasError,
)

if TYPE_CHECKING:
    from rpy2.robjects.conversion import Converter

# Tolerância entre o EAP do `fscores` e o recalculado aqui (mesma grade e
# mesma priori: a diferença esperada é de arredondamento, ~1e-15).
_TOLERANCIA_EAP = 1e-6


def _r() -> tuple[Any, Converter, Any]:
    """Carrega o rpy2 e o mirt só quando preciso (importar o pacote não sobe o R)."""
    import rpy2.robjects as ro
    from rpy2.robjects import numpy2ri, pandas2ri
    from rpy2.robjects.packages import importr

    conversor = ro.default_converter + pandas2ri.converter + numpy2ri.converter
    return ro, conversor, importr("mirt")


class GradedResponseModel:
    """GRM unidimensional no `mirt`, com o θ por EAP, no padrão do scikit-learn.

    É o modelo do INSE do INEP: `mirt(dados, 1, itemtype = "graded")` e θ por
    EAP (`fscores`). A classe não sabe nada do SAEB: recebe uma matriz de
    respostas (um respondente por linha, um item por coluna, categorias
    inteiras e ordenadas, NA para faltante) e devolve o θ.

    - `fit(X)` calibra os itens e guarda o θ (EAP) e o erro-padrão de cada
      respondente (`thetas_`, `theta_se_`), que saem do `fscores`.
    - A posteriori de cada respondente também é recalculada aqui, com a
      grade de quadratura, a priori e as curvas dos itens do modelo. Ela
      serve para o `transform`: estimar o θ de novos respondentes com os
      itens já calibrados (ex.: 2023 com os parâmetros de 2019). No `fit`,
      o EAP recalculado tem que bater com o do `fscores`
      (`AjusteInvalidoError` se não bater): é a garantia de que o
      `transform` reproduz o mirt.

    Checagens:
        - entrada (`RespostasInvalidasError`): matriz 2D, valores inteiros,
          toda linha com ao menos uma resposta, todo item com ao menos duas
          categorias e sem categoria vazia entre a menor e a maior. O mirt
          colapsa a categoria vazia (um item 0, 1, 3 vira três categorias),
          e aí a posteriori recalculada ficaria desalinhada em silêncio;
        - ajuste (`AjusteInvalidoError`): o EM convergiu, e o θ cresce com
          as respostas (correlação positiva com o escore bruto).

    NA: entra como faltante (o mirt usa só os itens respondidos). Colunas
    nullable do pandas (`Int8` com `pd.NA`) viram `float` com `NaN` antes de
    ir para o R, porque o conversor do rpy2 não lida com `pd.NA`.

    Args:
        quadpts: pontos da grade de quadratura do θ, no ajuste e no
            `fscores` (61 é o padrão do mirt para uma dimensão).
        tol: critério de parada do EM (`TOL` do mirt). O padrão do mirt,
            1e-4, para cedo demais em amostras grandes: com os 271 mil
            alunos de 2019 ele avisa que a log-verossimilhança ainda sobe.
            Com 1e-5 o aviso some.
        se_parametros: calcula os erros-padrão dos parâmetros dos itens
            (`SE = TRUE` do `mirt`; caro). O erro-padrão do θ sai sempre.
        verbose: mostra o progresso do EM.

    Exemplo:
        grm = GradedResponseModel().fit(itens)
        grm.thetas_, grm.theta_se_, grm.parametros_
        grm.transform(itens_2023)
    """

    def __init__(
        self,
        quadpts: int = 61,
        tol: float = 1e-5,
        se_parametros: bool = False,
        verbose: bool = False,
    ):
        self.quadpts = quadpts
        self.tol = tol
        self.se_parametros = se_parametros
        self.verbose = verbose
        self._ajustado = False

    # ── entrada ────────────────────────────────────────────────────────

    def _matriz(self, X: pd.DataFrame | np.ndarray) -> pd.DataFrame:
        """A entrada como DataFrame `float64` (NA → NaN), já validada."""
        if isinstance(X, pd.DataFrame):
            if X.ndim != 2:
                raise RespostasInvalidasError("X deve ser bidimensional (respondentes × itens)")
            df = pd.DataFrame(
                X.to_numpy(dtype="float64", na_value=np.nan),
                columns=[str(c) for c in X.columns],
            )
        else:
            arr = np.asarray(X, dtype="float64")
            if arr.ndim != 2:
                raise RespostasInvalidasError("X deve ser bidimensional (respondentes × itens)")
            df = pd.DataFrame(arr, columns=[f"item_{i + 1}" for i in range(arr.shape[1])])

        valores = df.to_numpy()
        observados = valores[~np.isnan(valores)]
        if not np.all(np.isfinite(observados)) or not np.all(observados == np.round(observados)):
            raise RespostasInvalidasError("as respostas devem ser inteiras (ou NA)")
        vazias = int(df.isna().all(axis=1).sum())
        if vazias:
            raise RespostasInvalidasError(f"{vazias} respondentes sem nenhuma resposta")
        return df

    @staticmethod
    def _validar_categorias(df: pd.DataFrame) -> None:
        """Cada item com ≥ 2 categorias e sem categoria vazia entre a menor e a maior."""
        problemas = []
        for item in df.columns:
            cats = np.unique(df[item].dropna().to_numpy())
            esperadas = np.arange(cats.min(), cats.max() + 1) if len(cats) else cats
            if len(cats) < 2:
                problemas.append(f"{item}: só a categoria {cats.tolist()}")
            elif len(cats) != len(esperadas):
                faltam = sorted(set(esperadas.tolist()) - set(cats.tolist()))
                problemas.append(f"{item}: categorias vazias {faltam}")
        if problemas:
            raise RespostasInvalidasError("itens inválidos para o GRM: " + "; ".join(problemas))

    # ── ajuste ─────────────────────────────────────────────────────────

    def fit(self, X: pd.DataFrame | np.ndarray, y: None = None) -> GradedResponseModel:
        """Calibra os itens no mirt e guarda o θ (EAP) e o erro-padrão de cada respondente."""
        df = self._matriz(X)
        self._validar_categorias(df)
        ro, conversor, mirt = _r()
        from rpy2.robjects.conversion import localconverter

        with localconverter(conversor):
            dados_r = ro.conversion.py2rpy(df)
        modelo = mirt.mirt(
            dados_r,
            1,
            itemtype="graded",
            quadpts=self.quadpts,
            TOL=self.tol,
            SE=self.se_parametros,
            verbose=self.verbose,
        )

        def extrair(codigo: str) -> np.ndarray:
            with localconverter(conversor):
                return np.asarray(ro.conversion.rpy2py(ro.r(codigo)(modelo)))

        if not bool(extrair("function(m) extract.mirt(m, 'converged')")[0]):
            raise AjusteInvalidoError("o EM do mirt não convergiu")

        self.modelo_ = modelo
        self.itens_ = np.asarray(df.columns)
        self.n_itens_ = len(self.itens_)
        self.n_categorias_ = extrair("function(m) extract.mirt(m, 'K')").astype(int).ravel()
        self.minimos_ = extrair("function(m) extract.mirt(m, 'mins')").astype(float).ravel()
        self.quad_points_ = extrair("function(m) m@Model$Theta").astype(float).ravel()
        self.prior_ = extrair("function(m) m@Internals$Prior[[1]]").astype(float).ravel()
        self._curvas = extrair("function(m) probtrace(m, m@Model$Theta)").astype(float)
        if self._curvas.shape != (len(self.quad_points_), int(self.n_categorias_.sum())):
            raise AjusteInvalidoError(
                f"probtrace com forma {self._curvas.shape}; esperada "
                f"({len(self.quad_points_)}, {int(self.n_categorias_.sum())})"
            )

        itens = extrair("function(m) coef(m, IRTpars = TRUE, simplify = TRUE)$items").astype(float)
        nomes = ["a"] + [f"b{k}" for k in range(1, itens.shape[1])]
        self.parametros_ = pd.DataFrame(itens, index=self.itens_, columns=nomes)

        escores = extrair(
            f"function(m) fscores(m, method = 'EAP', full.scores.SE = TRUE, "
            f"quadpts = {int(self.quadpts)}, verbose = FALSE)"
        ).astype(float)
        self.thetas_ = escores[:, 0]
        self.theta_se_ = escores[:, 1]
        self._ajustado = True

        recalculado = self.transform(df)
        self.diferenca_eap_ = float(np.max(np.abs(recalculado - self.thetas_)))
        if self.diferenca_eap_ > _TOLERANCIA_EAP:
            raise AjusteInvalidoError(
                f"EAP recalculado difere do fscores em {self.diferenca_eap_:.2e}; "
                "a posteriori daqui não reproduz a do mirt"
            )
        self._verificar_sentido(df)
        return self

    def _verificar_sentido(self, df: pd.DataFrame) -> None:
        """O θ tem que crescer com as respostas: correlação positiva com o escore bruto."""
        k = np.maximum(self.n_categorias_ - 1, 1)
        escore = ((df.to_numpy() - self.minimos_) / k).astype(float)
        bruto = np.nanmean(escore, axis=1)
        self.correlacao_escore_bruto_ = float(np.corrcoef(bruto, self.thetas_)[0, 1])
        if not self.correlacao_escore_bruto_ > 0:
            raise AjusteInvalidoError(
                f"θ invertido: correlação com o escore bruto = {self.correlacao_escore_bruto_:.3f}"
            )

    # ── posteriori ─────────────────────────────────────────────────────

    def _verificar_ajustado(self) -> None:
        if not self._ajustado:
            raise ModeloNaoAjustadoError("rode fit() antes")

    def transform_posteriori(self, X: pd.DataFrame | np.ndarray) -> np.ndarray:
        """A posteriori P(θ_q | respostas) de cada respondente na grade (N × Q), com os itens calibrados."""
        self._verificar_ajustado()
        df = self._matriz(X)
        if isinstance(X, pd.DataFrame) and list(df.columns) != list(self.itens_):
            raise RespostasInvalidasError(
                f"itens diferentes dos calibrados: {list(df.columns)} ≠ {list(self.itens_)}"
            )
        if df.shape[1] != self.n_itens_:
            raise RespostasInvalidasError(f"esperados {self.n_itens_} itens, vieram {df.shape[1]}")

        respostas = df.to_numpy() - self.minimos_[None, :]
        log_lik = np.zeros((len(df), len(self.quad_points_)))
        inicio = np.concatenate([[0], np.cumsum(self.n_categorias_[:-1])])
        for i, item in enumerate(self.itens_):
            k = int(self.n_categorias_[i])
            log_curvas = np.log(np.clip(self._curvas[:, inicio[i] : inicio[i] + k], 1e-300, 1.0))
            coluna = respostas[:, i]
            validas = ~np.isnan(coluna)
            cats = coluna[validas].astype(int)
            if np.any((cats < 0) | (cats >= k)):
                raise RespostasInvalidasError(
                    f"{item}: categoria fora das calibradas "
                    f"[{self.minimos_[i]:g}, {self.minimos_[i] + k - 1:g}]"
                )
            log_lik[validas] += log_curvas[:, cats].T

        log_conjunta = log_lik + np.log(np.clip(self.prior_, 1e-300, 1.0))[None, :]
        return np.exp(log_conjunta - logsumexp(log_conjunta, axis=1, keepdims=True))

    def transform(self, X: pd.DataFrame | np.ndarray) -> np.ndarray:
        """θ por EAP, E[θ | respostas], de cada respondente, com os itens calibrados."""
        return self.transform_posteriori(X) @ self.quad_points_

    def transform_se(self, X: pd.DataFrame | np.ndarray) -> np.ndarray:
        """Erro-padrão do θ (desvio-padrão da posteriori) de cada respondente."""
        post = self.transform_posteriori(X)
        media = post @ self.quad_points_
        return np.sqrt(np.maximum(post @ self.quad_points_**2 - media**2, 0.0))

    def fit_transform(self, X: pd.DataFrame | np.ndarray, y: None = None) -> np.ndarray:
        """Calibra e devolve o θ (EAP) dos respondentes usados no ajuste."""
        return self.fit(X).thetas_

    # ── atalhos ────────────────────────────────────────────────────────

    @property
    def alphas_(self) -> np.ndarray:
        """Discriminação de cada item."""
        self._verificar_ajustado()
        return self.parametros_["a"].to_numpy()

    @property
    def betas_(self) -> np.ndarray:
        """Limiares de dificuldade (item × limiar; NaN onde o item tem menos categorias)."""
        self._verificar_ajustado()
        return self.parametros_.drop(columns="a").to_numpy()

    def __repr__(self) -> str:
        estado = f"{self.n_itens_} itens ajustados" if self._ajustado else "não ajustado"
        return f"GradedResponseModel(quadpts={self.quadpts}, {estado})"
