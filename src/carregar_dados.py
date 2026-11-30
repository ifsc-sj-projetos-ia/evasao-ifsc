"""Carga dos microdados da PNP e geração do recorte do IFSC.

Uso (a partir da raiz do repositório):

    python -m src.carregar_dados

Lê o arquivo bruto de Eficiência Acadêmica 2023 (ver data/README.md para o
download), filtra as matrículas do IFSC e salva o recorte em
data/ifsc/eficiencia_academica_2023_ifsc.csv.
"""

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
PASTA_RAW = RAIZ / "data" / "raw"
PASTA_IFSC = RAIZ / "data" / "ifsc"

ARQUIVO_RAW = PASTA_RAW / "microdados_eficiencia_academica_2023.csv"
ARQUIVO_IFSC = PASTA_IFSC / "eficiencia_academica_2023_ifsc.csv"

NOME_IFSC = "Instituto Federal de Santa Catarina"

# Colunas de código/identificador: lidas como texto para não perder zeros
# à esquerda nem virarem números usados por engano em cálculos.
COLUNAS_CODIGO = [
    "Co Inst",
    "Cod Unidade",
    "Código da Matricula",
    "Código da Unidade de Ensino - SISTEC",
    "Código do Ciclo Matricula",
    "Código do Município com DV",
]

COLUNAS_DATA = [
    "Data de Fim Previsto do Ciclo",
    "Data de Inicio do Ciclo",
    "Data de Ocorrencia da Matricula",
    "Mês De Ocorrência da Situação",
]


def ler_microdados_pnp(caminho: Path = ARQUIVO_RAW) -> pd.DataFrame:
    """Lê um arquivo de microdados da PNP (CSV com ';' e decimal ',')."""
    if not caminho.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {caminho}\n"
            "Baixe os microdados conforme as instruções em data/README.md."
        )
    df = pd.read_csv(
        caminho,
        sep=";",
        decimal=",",
        encoding="utf-8",
        dtype={coluna: "string" for coluna in COLUNAS_CODIGO},
        low_memory=False,
    )
    for coluna in COLUNAS_DATA:
        df[coluna] = pd.to_datetime(df[coluna], format="%d/%m/%Y", errors="coerce")
    return df


def filtrar_ifsc(df: pd.DataFrame) -> pd.DataFrame:
    """Mantém apenas as matrículas do IFSC."""
    return df[df["Instituição"] == NOME_IFSC].reset_index(drop=True)


def ler_recorte_ifsc(caminho: Path = ARQUIVO_IFSC) -> pd.DataFrame:
    """Lê o recorte do IFSC já gerado (arquivo versionado no repositório)."""
    return pd.read_csv(
        caminho,
        dtype={coluna: "string" for coluna in COLUNAS_CODIGO},
        parse_dates=COLUNAS_DATA,
    )


def main() -> None:
    print(f"Lendo {ARQUIVO_RAW.relative_to(RAIZ)} ...")
    df = ler_microdados_pnp()
    print(f"  {len(df):,} registros na Rede Federal".replace(",", "."))

    ifsc = filtrar_ifsc(df)
    print(f"  {len(ifsc):,} registros do IFSC".replace(",", "."))
    print("\nCategoria da Situação (IFSC):")
    print(ifsc["Categoria da Situação"].value_counts().to_string())

    PASTA_IFSC.mkdir(parents=True, exist_ok=True)
    ifsc.to_csv(ARQUIVO_IFSC, index=False, date_format="%Y-%m-%d")
    print(f"\nRecorte salvo em {ARQUIVO_IFSC.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
