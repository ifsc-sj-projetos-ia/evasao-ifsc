"""Preparação dos dados para a modelagem.

Uso (a partir da raiz do repositório):

    python -m src.preparar_dados

Lê o recorte do IFSC (data/ifsc/), aplica as decisões de tratamento descritas
em data/README.md e salva os conjuntos de treino e teste em data/processed/.

Para usar nos notebooks sem passar por arquivos:

    from src.preparar_dados import preparar_dados, separar_X_y
    treino, teste = preparar_dados()
    X_treino, y_treino = separar_X_y(treino)
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.carregar_dados import RAIZ, ler_recorte_ifsc

PASTA_PROCESSED = RAIZ / "data" / "processed"
ARQUIVO_TREINO = PASTA_PROCESSED / "treino.csv"
ARQUIVO_TESTE = PASTA_PROCESSED / "teste.csv"

RANDOM_STATE = 42
N_FOLDS_DIVISAO = 5  # 1 fold de teste em 5 → ~20% para teste
ANO_BASE = 2023
IDADE_MINIMA, IDADE_MAXIMA = 14, 80
MINIMO_REGISTROS_CATEGORIA = 50
DIAS_POR_MES = 30.44

ALVO = "evadiu"

# --- Variáveis do modelo -----------------------------------------------------

COLUNAS_SENSIVEIS = ["Sexo", "Cor / Raça", "Renda Familiar"]

COLUNAS_CATEGORICAS = [
    "Tipo de Curso",
    "Tipo de Oferta",
    "Modalidade de Ensino",
    "Turno",
    "Eixo Tecnológico",
    "Subeixo Tecnológico",
    "Unidade de Ensino",
    "Fonte de Financiamento",
    *COLUNAS_SENSIVEIS,
]

COLUNAS_NUMERICAS = [
    "Carga Horaria",
    "Carga Horaria Mínima",
    "Fator Esforço Curso",
    "idade_ingresso",
    "duracao_prevista_meses",
    "total_vagas",
]

FEATURES = COLUNAS_CATEGORICAS + COLUNAS_NUMERICAS

# Colunas auxiliares: ficam nos arquivos para análise, mas NUNCA entram no
# modelo (usar sempre separar_X_y para montar X).
#   turma              → grupos da validação cruzada (StratifiedGroupKFold)
#   grupo_curso        → métricas por grupo (FIC, Técnico, Superior, Pós)
#   situacao_matricula → experimento sem "Reprovado" (é o desfecho: vazamento!)
COLUNAS_AUXILIARES = ["turma", "grupo_curso", "situacao_matricula"]

GRUPO_POR_TIPO_DE_CURSO = {
    "Qualificação Profissional (FIC)": "FIC",
    "Técnico": "Técnico",
    "Tecnologia": "Superior",
    "Bacharelado": "Superior",
    "Licenciatura": "Superior",
    "Especialização (Lato Sensu)": "Pós",
    "Mestrado Profissional": "Pós",
}


# --- Etapas --------------------------------------------------------------------


def criar_alvo(df: pd.DataFrame) -> pd.DataFrame:
    """Remove os ciclos em curso e cria o alvo binário (1 = evadiu)."""
    df = df[df["Categoria da Situação"] != "Em Curso"].copy()
    df[ALVO] = (df["Categoria da Situação"] == "Evadidos").astype(int)
    return df


def criar_variaveis(df: pd.DataFrame) -> pd.DataFrame:
    """Cria as variáveis derivadas e as colunas auxiliares."""
    df = df.copy()
    inicio = df["Data de Inicio do Ciclo"]
    fim = df["Data de Fim Previsto do Ciclo"]

    # A coluna Idade é a idade no ano-base, não no ingresso.
    df["idade_ingresso"] = df["Idade"] - (ANO_BASE - inicio.dt.year)
    df["duracao_prevista_meses"] = ((fim - inicio).dt.days / DIAS_POR_MES).round(1)
    colunas_vagas = [c for c in df.columns if c.startswith("Vagas ")]
    df["total_vagas"] = df[colunas_vagas].sum(axis=1)

    df["turma"] = df["Código do Ciclo Matricula"]
    df["grupo_curso"] = df["Tipo de Curso"].map(GRUPO_POR_TIPO_DE_CURSO)
    df["situacao_matricula"] = df["Situação de Matrícula"]
    return df


def remover_idades_invalidas(df: pd.DataFrame) -> pd.DataFrame:
    """Remove registros com idade de ingresso impossível (erros de cadastro)."""
    valida = df["idade_ingresso"].between(IDADE_MINIMA, IDADE_MAXIMA)
    return df[valida].copy()


def selecionar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    """Mantém só as variáveis do modelo, o alvo e as colunas auxiliares."""
    return df[FEATURES + [ALVO] + COLUNAS_AUXILIARES].reset_index(drop=True)


def dividir_treino_teste(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Divide em treino (~80%) e teste (~20%) por turma, estratificando pelo alvo.

    Alunos da mesma turma ficam sempre do mesmo lado da divisão. Assim o teste
    simula o uso real (prever alunos de turmas novas) e o modelo não é
    avaliado em colegas de turma de alunos que viu no treino.
    """
    divisor = StratifiedGroupKFold(
        n_splits=N_FOLDS_DIVISAO, shuffle=True, random_state=RANDOM_STATE
    )
    indices_treino, indices_teste = next(
        divisor.split(df, df[ALVO], groups=df["turma"])
    )
    return (
        df.iloc[indices_treino].reset_index(drop=True),
        df.iloc[indices_teste].reset_index(drop=True),
    )


def agrupar_categorias_raras(
    treino: pd.DataFrame,
    teste: pd.DataFrame,
    coluna: str = "Subeixo Tecnológico",
    minimo: int = MINIMO_REGISTROS_CATEGORIA,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Troca por "Outros" as categorias com menos de `minimo` registros.

    As contagens vêm só do treino, para não usar informação do teste.
    """
    contagem = treino[coluna].value_counts()
    frequentes = set(contagem[contagem >= minimo].index)
    treino, teste = treino.copy(), teste.copy()
    for parte in (treino, teste):
        parte[coluna] = parte[coluna].where(parte[coluna].isin(frequentes), "Outros")
    return treino, teste


def separar_X_y(df: pd.DataFrame, sem_sensiveis: bool = False):
    """Retorna (X, y) só com as variáveis do modelo.

    sem_sensiveis=True remove Sexo, Cor / Raça e Renda Familiar (experimento
    de justiça).
    """
    colunas = [c for c in FEATURES if not (sem_sensiveis and c in COLUNAS_SENSIVEIS)]
    return df[colunas], df[ALVO]


# --- Pipeline completo --------------------------------------------------------


def preparar_dados() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Executa todas as etapas e retorna (treino, teste)."""
    df = ler_recorte_ifsc()
    df = criar_alvo(df)
    df = criar_variaveis(df)
    df = remover_idades_invalidas(df)
    df = selecionar_colunas(df)
    treino, teste = dividir_treino_teste(df)
    treino, teste = agrupar_categorias_raras(treino, teste)
    return treino, teste


def _resumo(nome: str, df: pd.DataFrame) -> str:
    return (
        f"  {nome}: {len(df):>6,} registros | {df['turma'].nunique():>3} turmas | "
        f"evasão {df[ALVO].mean():.1%}".replace(",", ".")
    )


def main() -> None:
    treino, teste = preparar_dados()
    PASTA_PROCESSED.mkdir(parents=True, exist_ok=True)
    treino.to_csv(ARQUIVO_TREINO, index=False)
    teste.to_csv(ARQUIVO_TESTE, index=False)

    print("Dados preparados:")
    print(_resumo("treino", treino))
    print(_resumo("teste ", teste))
    turmas_em_comum = set(treino["turma"]) & set(teste["turma"])
    print(f"  turmas em comum entre treino e teste: {len(turmas_em_comum)}")
    print(f"  variáveis do modelo: {len(FEATURES)} "
          f"({len(COLUNAS_CATEGORICAS)} categóricas, {len(COLUNAS_NUMERICAS)} numéricas)")
    print(f"\nArquivos salvos em {PASTA_PROCESSED.relative_to(RAIZ)}/")


if __name__ == "__main__":
    main()
