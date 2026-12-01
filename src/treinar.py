"""Treino do modelo final e gravação em models/modelo_final.joblib.

Modelo final: Random Forest com as variáveis sensíveis, escolhido pela regra
de escolha aplicada à tabela comparativa do notebook 03 (ver o notebook 04).
Os hiperparâmetros são os da melhor combinação da busca do notebook 03.

Uso (na raiz do repositório):

    python -m src.treinar
"""

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from src.avaliar import criar_preprocessador
from src.carregar_dados import RAIZ
from src.config import RANDOM_STATE
from src.preparar_dados import preparar_dados, separar_X_y

PASTA_MODELOS = RAIZ / "models"
ARQUIVO_MODELO = PASTA_MODELOS / "modelo_final.joblib"

# Melhor combinação da busca do notebook 03 (seção 4), com as variáveis sensíveis.
HIPERPARAMETROS_FINAIS = {
    "n_estimators": 306,
    "max_depth": 20,
    "min_samples_leaf": 5,
    "max_features": "sqrt",
}

# Melhor combinação sem as variáveis sensíveis (seção 6), usada só na comparação.
HIPERPARAMETROS_SEM_SENSIVEIS = {
    "n_estimators": 328,
    "max_depth": 20,
    "min_samples_leaf": 10,
    "max_features": "sqrt",
}


def criar_modelo(colunas, hiperparametros: dict = HIPERPARAMETROS_FINAIS) -> Pipeline:
    """Pipeline do Random Forest com o pré-processamento dentro.

    Os nomes dos passos ("prep" e "clf") são usados pelo app e pelo SHAP.
    """
    floresta = RandomForestClassifier(
        **hiperparametros, class_weight="balanced", n_jobs=1, random_state=RANDOM_STATE
    )
    return Pipeline([("prep", criar_preprocessador(colunas)), ("clf", floresta)])


def treinar_modelo_final(treino) -> Pipeline:
    """Treina o modelo final no conjunto de treino inteiro."""
    X, y = separar_X_y(treino)
    return criar_modelo(X.columns).fit(X, y)


def main() -> None:
    treino, _ = preparar_dados()
    modelo = treinar_modelo_final(treino)
    PASTA_MODELOS.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, ARQUIVO_MODELO, compress=3)
    tamanho = ARQUIVO_MODELO.stat().st_size / 1e6
    print(f"Modelo salvo em {ARQUIVO_MODELO.relative_to(RAIZ)} ({tamanho:.1f} MB)")


if __name__ == "__main__":
    main()
