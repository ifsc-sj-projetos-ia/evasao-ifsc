"""Configurações da modelagem e da avaliação.

Os caminhos dos dados, a semente e as listas de colunas ficam em
src/carregar_dados.py e src/preparar_dados.py e são importados daqui,
para cada valor existir em um lugar só.
"""

from src.carregar_dados import RAIZ
from src.preparar_dados import (
    ALVO,
    COLUNAS_CATEGORICAS,
    COLUNAS_NUMERICAS,
    COLUNAS_SENSIVEIS,
    FEATURES,
    RANDOM_STATE,
)

PASTA_IMG = RAIZ / "docs" / "img"

# Validação cruzada no treino, sempre por turma (StratifiedGroupKFold).
N_FOLDS_CV = 5
N_ITER_BUSCA = 30

# Limiar oficial de decisão e limiares da análise exploratória.
LIMIAR = 0.5
LIMIARES_ANALISE = [0.3, 0.5, 0.7]

__all__ = [
    "ALVO",
    "COLUNAS_CATEGORICAS",
    "COLUNAS_NUMERICAS",
    "COLUNAS_SENSIVEIS",
    "FEATURES",
    "LIMIAR",
    "LIMIARES_ANALISE",
    "N_FOLDS_CV",
    "N_ITER_BUSCA",
    "PASTA_IMG",
    "RAIZ",
    "RANDOM_STATE",
]
