from functools import singledispatchmethod
from typing import Optional, Union

import numpy as np
import pandas as pd
import rpy2.robjects as ro
from rpy2.robjects import numpy2ri, pandas2ri
from rpy2.robjects.conversion import Converter, localconverter
from rpy2.robjects.packages import importr
from scipy.special import expit, logsumexp


class GradedResponseModel:
    """
    Estimador do Modelo de Resposta Gradual (GRM) de Samejima no padrão Scikit-learn,
    utilizando o pacote mirt do R via rpy2, com exposição da distribuição a posteriori
    completa por registro e cálculo da esperança do traço latente (theta).
    """

    def __init__(
        self,
        n_quad: int = 21,
        se: bool = True,
        score_method: str = "EAP",
        verbose: bool = False,
    ) -> None:
        self.n_quad = n_quad
        self.se = se
        self.score_method = score_method
        self.verbose = verbose

        self._model: Optional[ro.methods.RS4] = None
        self._items_matrix: Optional[np.ndarray] = None
        self._scores_matrix: Optional[np.ndarray] = None
        self._quad_points: Optional[np.ndarray] = None
        self._prior_weights: Optional[np.ndarray] = None
        self._item_prob_trace: Optional[np.ndarray] = None
        self._k_per_item: Optional[np.ndarray] = None
        self._mins: Optional[np.ndarray] = None
        self._posterior_probs: Optional[np.ndarray] = None
        self._expected_thetas: Optional[np.ndarray] = None
        self._feature_names_in: Optional[np.ndarray] = None
        self._n_items: Optional[int] = None

    def gerar_conversor(self) -> Converter:
        """Compõe o conversor local entre Python (Pandas/NumPy) e R."""
        return ro.default_converter + pandas2ri.converter + numpy2ri.converter

    @singledispatchmethod
    def _converter_para_dataframe(
        self, X: Union[np.ndarray, pd.DataFrame]
    ) -> pd.DataFrame:
        """Método de dispatch para normalizar a entrada X em um DataFrame."""
        return self._normalizar_ndarray(np.asarray(X))

    def _normalizar_dataframe(self, X: pd.DataFrame) -> pd.DataFrame:
        """Valida e copia a entrada quando já é um DataFrame do Pandas."""
        if X.ndim != 2:
            raise ValueError("O DataFrame X deve ser bidimensional (N, I).")
        return X.copy()

    def _normalizar_ndarray(self, X: np.ndarray) -> pd.DataFrame:
        """Valida e converte um array NumPy bidimensional em DataFrame."""
        if X.ndim != 2:
            raise ValueError("O array X deve ser bidimensional (N, I).")
        col_names = [f"item_{i + 1}" for i in range(X.shape[1])]
        return pd.DataFrame(X, columns=col_names)

    _converter_para_dataframe.register(pd.DataFrame)(_normalizar_dataframe)
    _converter_para_dataframe.register(np.ndarray)(_normalizar_ndarray)

    def gerar_dataframe(self, X: Union[np.ndarray, pd.DataFrame]) -> ro.DataFrame:
        """Padroniza a matriz de respostas e a converte para um data.frame do R."""
        df = self._converter_para_dataframe(X)

        with localconverter(self.gerar_conversor()):
            r_df = ro.conversion.py2rpy(df)

        return r_df

    def rodar_modelo(self, r_df: ro.DataFrame) -> ro.methods.RS4:
        """Executa a calibração do modelo GRM no pacote mirt do R."""
        mirt = importr("mirt")

        with localconverter(self.gerar_conversor()):
            model = mirt.mirt(
                r_df,
                1,
                itemtype="graded",
                quadpts=self.n_quad,
                SE=self.se,
                verbose=self.verbose,
            )

        return model

    def extrair_parametros(self, model: ro.methods.RS4) -> None:
        """Extrai parâmetros, grade de quadratura, priori e curvas de probabilidade dos itens."""
        mirt = importr("mirt")

        with localconverter(self.gerar_conversor()):
            coef_list = mirt.coef(model, IRTpars=True, simplify=True)
            self._items_matrix = np.asarray(
                ro.conversion.rpy2py(coef_list.rx2("items")), dtype=float
            )

            scores_raw = mirt.fscores(
                model,
                method=self.score_method,
                full_scores_SE=self.se,
            )
            self._scores_matrix = np.asarray(
                ro.conversion.rpy2py(scores_raw), dtype=float
            )

            theta_r = mirt.extract_mirt(model, "Theta")
            self._quad_points = np.asarray(
                ro.conversion.rpy2py(theta_r), dtype=float
            ).ravel()

            prior_list = mirt.extract_mirt(model, "Prior")
            self._prior_weights = np.asarray(
                ro.conversion.rpy2py(prior_list.rx2(1)), dtype=float
            ).ravel()

            self._k_per_item = np.asarray(
                ro.conversion.rpy2py(mirt.extract_mirt(model, "K")), dtype=int
            ).ravel()

            self._mins = np.asarray(
                ro.conversion.rpy2py(mirt.extract_mirt(model, "mins")), dtype=float
            ).ravel()

            self._item_prob_trace = np.asarray(
                ro.conversion.rpy2py(mirt.probtrace(model, theta_r)), dtype=float
            )

    def _calcular_distribuicao_posteriori(self, df: pd.DataFrame) -> np.ndarray:
        """Calcula a matriz (N, Q) com a distribuição a posteriori completa P(theta_q | u_n)."""
        assert self._quad_points is not None
        assert self._prior_weights is not None
        assert self._item_prob_trace is not None
        assert self._k_per_item is not None
        assert self._mins is not None
        assert self._n_items is not None

        responses = df.to_numpy(dtype=float) - self._mins[None, :]
        n_samples, n_items = responses.shape
        n_quad = len(self._quad_points)

        if n_items != self._n_items:
            raise ValueError(
                f"Esperados {self._n_items} itens, mas foram recebidos {n_items}."
            )

        log_lik = np.zeros((n_samples, n_quad), dtype=float)
        offsets = np.concatenate([[0], np.cumsum(self._k_per_item[:-1])])

        for i in range(n_items):
            n_cat = int(self._k_per_item[i])
            item_probs = np.clip(
                self._item_prob_trace[:, offsets[i] : offsets[i] + n_cat],
                1e-300,
                1.0,
            )
            log_item_probs = np.log(item_probs)

            col = responses[:, i]
            valid_mask = ~np.isnan(col)
            if np.any(valid_mask):
                cats = col[valid_mask].astype(int)
                if np.any((cats < 0) | (cats >= n_cat)):
                    raise ValueError(
                        f"Categoria fora do intervalo calibrado [0, {n_cat - 1}] no item {i + 1}."
                    )
                log_lik[valid_mask, :] += log_item_probs[:, cats].T

        log_prior = np.log(np.clip(self._prior_weights, 1e-300, 1.0))
        log_joint = log_lik + log_prior[None, :]
        log_norm = logsumexp(log_joint, axis=1, keepdims=True)
        return np.exp(log_joint - log_norm)

    def _calcular_esperanca_thetas(self, posterior_probs: np.ndarray) -> np.ndarray:
        """Calcula E[theta | u_n] = sum_q theta_q * P(theta_q | u_n) para cada registro."""
        assert self._quad_points is not None
        return posterior_probs @ self._quad_points

    def _verificar_modelo_treinado(self) -> None:
        """Garante que o modelo já foi ajustado e possui matrizes extraídas."""
        if (
            self._model is None
            or self._items_matrix is None
            or self._scores_matrix is None
            or self._quad_points is None
            or self._prior_weights is None
            or self._item_prob_trace is None
            or self._k_per_item is None
            or self._mins is None
            or self._posterior_probs is None
            or self._expected_thetas is None
            or self._feature_names_in is None
            or self._n_items is None
        ):
            raise RuntimeError(
                "O modelo ainda não foi rodado. Execute fit() antes de acessar os parâmetros."
            )

    @property
    def model_(self) -> ro.methods.RS4:
        """Getter do objeto ajustado retornado pelo pacote mirt."""
        self._verificar_modelo_treinado()
        assert self._model is not None
        return self._model

    @property
    def feature_names_in_(self) -> np.ndarray:
        """Getter dos nomes dos itens utilizados no ajuste."""
        self._verificar_modelo_treinado()
        assert self._feature_names_in is not None
        return self._feature_names_in

    @property
    def n_items_(self) -> int:
        """Getter da quantidade de itens calibrados."""
        self._verificar_modelo_treinado()
        assert self._n_items is not None
        return self._n_items

    @property
    def alphas_(self) -> np.ndarray:
        """Getter dos parâmetros de discriminação (alpha) de cada item."""
        self._verificar_modelo_treinado()
        assert self._items_matrix is not None
        return self._items_matrix[:, 0]

    @property
    def betas_(self) -> np.ndarray:
        """Getter da matriz de limiares de dificuldade (betas) de cada item."""
        self._verificar_modelo_treinado()
        assert self._items_matrix is not None
        return self._items_matrix[:, 1:]

    @property
    def quad_points_(self) -> np.ndarray:
        """Getter dos pontos da grade de quadratura de theta de dimensão (Q,)."""
        self._verificar_modelo_treinado()
        assert self._quad_points is not None
        return self._quad_points

    @property
    def posterior_probs_(self) -> np.ndarray:
        """Getter da distribuição a posteriori completa P(theta_q | u_n) de dimensão (N, Q)."""
        self._verificar_modelo_treinado()
        assert self._posterior_probs is not None
        return self._posterior_probs

    @property
    def expected_thetas_(self) -> np.ndarray:
        """Getter da esperança matemática E[theta | u_n] para cada registro de dimensão (N,)."""
        self._verificar_modelo_treinado()
        assert self._expected_thetas is not None
        return self._expected_thetas

    @property
    def thetas_(self) -> np.ndarray:
        """Getter dos traços latentes (theta) estimados para cada respondente."""
        self._verificar_modelo_treinado()
        assert self._scores_matrix is not None
        return self._scores_matrix[:, 0]

    @property
    def theta_se_(self) -> np.ndarray:
        """Getter dos erros-padrão das estimativas de theta."""
        self._verificar_modelo_treinado()
        assert self._scores_matrix is not None
        if self._scores_matrix.shape[1] < 2:
            raise ValueError(
                "Os erros-padrão não foram calculados. Instancie o modelo com se=True."
            )
        return self._scores_matrix[:, 1]

    def fit(
        self,
        X: Union[np.ndarray, pd.DataFrame],
        y: Optional[np.ndarray] = None,
    ) -> "GradedResponseModel":
        """Calibra os parâmetros dos itens, calcula a posteriori completa e a esperança dos thetas."""
        df = self._converter_para_dataframe(X)
        r_df = self.gerar_dataframe(df)

        self._feature_names_in = np.asarray(r_df.colnames)
        self._n_items = int(r_df.ncol)

        self._model = self.rodar_modelo(r_df)
        self.extrair_parametros(self._model)

        self._posterior_probs = self._calcular_distribuicao_posteriori(df)
        self._expected_thetas = self._calcular_esperanca_thetas(self._posterior_probs)
        return self

    def transform_posterior(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Retorna a distribuição a posteriori completa (N, Q) para novos respondentes."""
        self._verificar_modelo_treinado()
        df = self._converter_para_dataframe(X)
        return self._calcular_distribuicao_posteriori(df)

    def transform(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Retorna a esperança dos thetas E[theta | u_n] para novos respondentes."""
        posterior_probs = self.transform_posterior(X)
        return self._calcular_esperanca_thetas(posterior_probs)

    def fit_transform(
        self,
        X: Union[np.ndarray, pd.DataFrame],
        y: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Calibra o modelo e retorna diretamente o vetor de esperanças dos thetas."""
        return self.fit(X, y).expected_thetas_


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    n_students = 1000
    n_items = 5
    n_categories = 4

    true_theta = rng.normal(0.0, 1.0, size=n_students)
    true_alpha = np.array([1.2, 1.5, 0.9, 1.8, 1.1])
    true_betas = np.array([
        [-1.5, 0.0, 1.5],
        [-1.0, 0.2, 1.4],
        [-1.8, -0.3, 1.0],
        [-0.8, 0.4, 1.7],
        [-1.2, 0.1, 1.3],
    ])

    diff = true_theta[None, None, :] - true_betas[:, :, None]
    p_star = expit(true_alpha[:, None, None] * diff)
    p_star_full = np.concatenate(
        [
            np.ones((n_items, 1, n_students)),
            p_star,
            np.zeros((n_items, 1, n_students)),
        ],
        axis=1,
    )
    probs = p_star_full[:, :-1, :] - p_star_full[:, 1:, :]

    responses = np.zeros((n_students, n_items), dtype=int)
    for n in range(n_students):
        for i in range(n_items):
            responses[n, i] = rng.choice(n_categories, p=probs[i, :, n])

    grm = GradedResponseModel(n_quad=21, se=True)
    esperanca_thetas = grm.fit_transform(responses)

    print("Shape da distribuição a posteriori (N, Q):", grm.posterior_probs_.shape)
    print("Soma das probabilidades dos 3 primeiros registros:", np.sum(grm.posterior_probs_[:3], axis=1))
    print("Grade de quadratura (quad_points_):\n", np.round(grm.quad_points_, 3))
    print("Esperança dos thetas (5 primeiros):\n", np.round(esperanca_thetas[:5], 4))
    print("EAP direto do mirt (5 primeiros):\n", np.round(grm.thetas_[:5], 4))
    print(
        "Diferença máxima absoluta entre esperança manual e EAP do mirt:",
        np.max(np.abs(esperanca_thetas - grm.thetas_)),
    )

    novas_posteriori = grm.transform_posterior(responses[:5])
    novos_thetas = grm.transform(responses[:5])
    print("Shape posteriori novos respondentes:", novas_posteriori.shape)
    print("Esperança novos respondentes:\n", np.round(novos_thetas, 4))
