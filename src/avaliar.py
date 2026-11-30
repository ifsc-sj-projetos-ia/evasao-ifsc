"""Funções de avaliação dos modelos.

Uso nos notebooks:

    from src.avaliar import criar_preprocessador, validar_por_turma
    X, y = separar_X_y(treino)
    modelo = Pipeline([("prep", criar_preprocessador(X.columns)), ("clf", ...)])
    resultado = validar_por_turma(modelo, X, y, treino["turma"], "Logística")

Todas as decisões usam validação cruzada por turma no treino. O teste só é
avaliado uma vez, com o modelo final já escolhido.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (
    RocCurveDisplay,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedGroupKFold, cross_validate
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import (
    COLUNAS_CATEGORICAS,
    COLUNAS_NUMERICAS,
    LIMIAR,
    N_FOLDS_CV,
    RANDOM_STATE,
)

NOMES_CLASSES = ["concluiu", "evadiu"]


# --- Pré-processamento e validação cruzada ------------------------------------


def criar_preprocessador(colunas) -> ColumnTransformer:
    """One-hot nas categóricas e padronização nas numéricas.

    Recebe as colunas de X, então funciona também com
    separar_X_y(df, sem_sensiveis=True).
    """
    colunas = list(colunas)
    categoricas = [c for c in COLUNAS_CATEGORICAS if c in colunas]
    numericas = [c for c in COLUNAS_NUMERICAS if c in colunas]
    return ColumnTransformer(
        [
            ("categoricas", OneHotEncoder(handle_unknown="ignore"), categoricas),
            ("numericas", StandardScaler(), numericas),
        ],
        sparse_threshold=0,
    )


def criar_cv_por_turma(semente: int = RANDOM_STATE) -> StratifiedGroupKFold:
    """Validação cruzada por turma, estratificada pelo alvo.

    A semente muda o sorteio das turmas em cada parte. A busca de
    hiperparâmetros usa uma semente diferente da tabela comparativa, para a
    nota do modelo ajustado não sair inflada.
    """
    return StratifiedGroupKFold(n_splits=N_FOLDS_CV, shuffle=True, random_state=semente)


def validar_por_turma(modelo, X, y, turmas, nome: str) -> dict:
    """Roda a validação cruzada por turma e resume ROC-AUC e F1-macro."""
    notas = cross_validate(
        modelo, X, y, groups=turmas, cv=criar_cv_por_turma(),
        scoring={"roc_auc": "roc_auc", "f1_macro": "f1_macro"},
    )
    return {
        "modelo": nome,
        "roc_auc": notas["test_roc_auc"].mean(),
        "roc_auc_desvio": notas["test_roc_auc"].std(),
        "f1_macro": notas["test_f1_macro"].mean(),
        "f1_macro_desvio": notas["test_f1_macro"].std(),
    }


def tabela_comparativa(resultados: list[dict]) -> pd.DataFrame:
    """Junta os resultados de validar_por_turma, do maior ROC-AUC para o menor."""
    tabela = pd.DataFrame(resultados).set_index("modelo")
    return tabela.sort_values("roc_auc", ascending=False).round(3)


# --- Métricas de um conjunto de previsões -------------------------------------


def calcular_metricas(y, probas, limiar: float = LIMIAR) -> dict:
    """Métricas de um conjunto de previsões (probabilidade de evadir)."""
    y = np.asarray(y)
    previsto = (np.asarray(probas) >= limiar).astype(int)
    precisao, recall, f1, _ = precision_recall_fscore_support(
        y, previsto, labels=[0, 1], zero_division=0
    )
    metricas = {
        "roc_auc": roc_auc_score(y, probas),
        "f1_macro": f1_score(y, previsto, average="macro", zero_division=0),
        "acuracia_balanceada": balanced_accuracy_score(y, previsto),
    }
    for i, classe in enumerate(NOMES_CLASSES):
        metricas[f"precisao_{classe}"] = precisao[i]
        metricas[f"recall_{classe}"] = recall[i]
        metricas[f"f1_{classe}"] = f1[i]
    return metricas


def matriz_confusao(y, probas, limiar: float = LIMIAR) -> pd.DataFrame:
    """Matriz de confusão com os nomes das classes nas linhas e colunas."""
    previsto = (np.asarray(probas) >= limiar).astype(int)
    matriz = confusion_matrix(y, previsto, labels=[0, 1])
    return pd.DataFrame(
        matriz,
        index=[f"real: {c}" for c in NOMES_CLASSES],
        columns=[f"previsto: {c}" for c in NOMES_CLASSES],
    )


def plotar_curva_roc(curvas: dict, titulo: str = "Curva ROC", arquivo=None):
    """Desenha a curva ROC de um ou mais modelos.

    curvas: {nome do modelo: (y, probas)}.
    """
    fig, ax = plt.subplots(figsize=(6, 5))
    for nome, (y, probas) in curvas.items():
        RocCurveDisplay.from_predictions(y, probas, name=nome, ax=ax)
    ax.plot([0, 1], [0, 1], "k--", linewidth=1, label="Chute (AUC = 0,5)")
    ax.set_title(titulo)
    ax.legend(loc="lower right")
    fig.tight_layout()
    if arquivo is not None:
        fig.savefig(arquivo, dpi=120)
    return fig


# --- Métricas por grupo (análise de justiça e de erros) -----------------------


def _metricas_do_grupo(y, previsto, probas) -> dict:
    verdadeiros_pos = ((previsto == 1) & (y == 1)).sum()
    falsos_pos = ((previsto == 1) & (y == 0)).sum()
    positivos, negativos = (y == 1).sum(), (y == 0).sum()
    duas_classes = positivos > 0 and negativos > 0
    return {
        "n": len(y),
        "taxa_evasao_real": y.mean(),
        "recall": verdadeiros_pos / positivos if positivos else np.nan,
        "precisao": verdadeiros_pos / previsto.sum() if previsto.sum() else np.nan,
        "taxa_falsos_positivos": falsos_pos / negativos if negativos else np.nan,
        "roc_auc": roc_auc_score(y, probas) if duas_classes else np.nan,
    }


def metricas_por_grupo(y, probas, grupos, limiar: float = LIMIAR) -> pd.DataFrame:
    """Recall, precisão, taxa de falsos positivos e ROC-AUC de cada grupo.

    grupos: coluna com o grupo de cada registro (ex.: Sexo, grupo_curso).
    O ROC-AUC fica vazio nos grupos que têm só uma classe.
    """
    dados = pd.DataFrame({
        "y": np.asarray(y),
        "proba": np.asarray(probas),
        "grupo": np.asarray(grupos),
    })
    dados["previsto"] = (dados["proba"] >= limiar).astype(int)
    linhas = {
        nome: _metricas_do_grupo(parte["y"], parte["previsto"], parte["proba"])
        for nome, parte in dados.groupby("grupo")
    }
    tabela = pd.DataFrame.from_dict(linhas, orient="index")
    tabela.index.name = getattr(grupos, "name", None) or "grupo"
    return tabela.sort_values("n", ascending=False).round(3)
