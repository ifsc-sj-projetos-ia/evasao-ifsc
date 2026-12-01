"""Demo do alerta de risco de evasão no IFSC.

Uso (a partir da raiz do repositório):

    streamlit run app/app.py

Precisa do modelo treinado em models/modelo_final.joblib
(gerado por `python -m src.treinar`).
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import joblib  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import shap  # noqa: E402
import streamlit as st  # noqa: E402

from src.carregar_dados import ler_recorte_ifsc  # noqa: E402
from src.preparar_dados import (  # noqa: E402
    FEATURES,
    criar_variaveis,
    preparar_dados,
)

ARQUIVO_MODELO = RAIZ / "models" / "modelo_final.joblib"
PASTA_IMG = RAIZ / "docs" / "img"

# Faixas de risco (seção 0.2 do plano): baixo < 40% ≤ médio < 70% ≤ alto
LIMITE_MEDIO, LIMITE_ALTO = 0.40, 0.70

# Atributos de uma oferta de curso: são iguais para todos os alunos da turma.
COLUNAS_OFERTA = [
    "Tipo de Curso",
    "Tipo de Oferta",
    "Modalidade de Ensino",
    "Turno",
    "Eixo Tecnológico",
    "Subeixo Tecnológico",
    "Unidade de Ensino",
    "Fonte de Financiamento",
    "Carga Horaria",
    "Carga Horaria Mínima",
    "Fator Esforço Curso",
    "duracao_prevista_meses",
    "total_vagas",
]

OPCOES_SEXO = {"Feminino": "F", "Masculino": "M"}
OPCOES_COR_RACA = ["Branca", "Parda", "Preta", "Amarela", "Indígena", "Não declarada"]
OPCOES_RENDA = {
    "Até 0,5 salário mínimo": "0<RFP<=0,5",
    "De 0,5 a 1 salário mínimo": "0,5<RFP<=1",
    "De 1 a 1,5 salário mínimo": "1<RFP<=1,5",
    "De 1,5 a 2,5 salários mínimos": "1,5<RFP<=2,5",
    "De 2,5 a 3,5 salários mínimos": "2,5<RFP<=3,5",
    "Acima de 3,5 salários mínimos": "RFP>3,5",
    "Não declarada": "Não declarada",
}

AVISO = (
    "**Ferramenta de apoio.** O resultado é uma estimativa feita a partir do perfil de "
    "ingresso e erra com frequência. Ele **não deve ser usado para selecionar, excluir ou "
    "punir estudantes**, nem mostrado como rótulo ao estudante ou aos professores. "
    "Serve para priorizar a oferta de apoio."
)


# --- Dados e modelo -----------------------------------------------------------


@st.cache_resource
def carregar_modelo():
    return joblib.load(ARQUIVO_MODELO)


@st.cache_data
def carregar_ofertas() -> pd.DataFrame:
    """Uma linha por oferta de curso (campus + curso + turno + tipo de oferta).

    Os atributos vêm da turma mais recente de cada oferta. Os subeixos raros
    viram "Outros", como no treino do modelo.
    """
    df = criar_variaveis(ler_recorte_ifsc())
    treino, _ = preparar_dados()
    subeixos_do_modelo = set(treino["Subeixo Tecnológico"])
    df["Subeixo Tecnológico"] = df["Subeixo Tecnológico"].where(
        df["Subeixo Tecnológico"].isin(subeixos_do_modelo), "Outros"
    )
    chave = ["Unidade de Ensino", "Nome de Curso", "Turno", "Tipo de Oferta"]
    ofertas = (
        df.sort_values("Data de Inicio do Ciclo")
        .groupby(chave, as_index=False)
        .last()
    )
    return ofertas[["Nome de Curso", *COLUNAS_OFERTA]].reset_index(drop=True)


@st.cache_resource
def criar_explicador(_modelo):
    return shap.TreeExplainer(_modelo.named_steps["clf"])


def variavel_de_cada_coluna(modelo) -> list[str]:
    """Nome da variável original de cada coluna gerada pelo pré-processamento."""
    prep = modelo.named_steps["prep"]
    codificador = prep.named_transformers_["categoricas"]
    nomes = [
        coluna
        for coluna, categorias in zip(codificador.feature_names_in_, codificador.categories_)
        for _ in categorias
    ]
    return nomes + list(prep.named_transformers_["numericas"].feature_names_in_)


def contribuicoes(modelo, aluno: pd.DataFrame) -> pd.Series:
    """SHAP do aluno para a classe "evadiu", somado por variável original."""
    valores = criar_explicador(modelo)(modelo.named_steps["prep"].transform(aluno)).values
    if valores.ndim == 3:  # (alunos, colunas, classes)
        valores = valores[:, :, 1]
    por_coluna = pd.Series(valores[0], index=variavel_de_cada_coluna(modelo))
    return por_coluna.groupby(level=0).sum()


def nivel_de_risco(probabilidade: float) -> tuple[str, str]:
    if probabilidade >= LIMITE_ALTO:
        return "Alto", "🔴"
    if probabilidade >= LIMITE_MEDIO:
        return "Médio", "🟡"
    return "Baixo", "🟢"


# --- Telas --------------------------------------------------------------------


def tela_previsao(modelo, ofertas: pd.DataFrame) -> None:
    st.subheader("Perfil de ingresso")
    coluna_curso, coluna_aluno = st.columns(2)

    with coluna_curso:
        st.markdown("**Curso**")
        campus = st.selectbox("Campus", sorted(ofertas["Unidade de Ensino"].unique()))
        do_campus = ofertas[ofertas["Unidade de Ensino"] == campus]
        curso = st.selectbox("Curso", sorted(do_campus["Nome de Curso"].unique()))
        do_curso = do_campus[do_campus["Nome de Curso"] == curso]
        opcoes = (do_curso["Turno"] + " | " + do_curso["Tipo de Oferta"]).tolist()
        escolhida = st.selectbox("Turno e tipo de oferta", opcoes)
        oferta = do_curso.iloc[opcoes.index(escolhida)]
        st.caption(
            f"{oferta['Tipo de Curso']} · {oferta['Modalidade de Ensino']} · "
            f"{oferta['Carga Horaria']:.0f} h · duração prevista de "
            f"{oferta['duracao_prevista_meses']:.0f} meses"
        )

    with coluna_aluno:
        st.markdown("**Estudante**")
        idade = st.number_input("Idade no ingresso", min_value=14, max_value=80, value=25)
        sexo = st.radio("Sexo", list(OPCOES_SEXO), horizontal=True)
        cor_raca = st.selectbox("Cor / raça", OPCOES_COR_RACA)
        renda = st.selectbox("Renda familiar per capita", list(OPCOES_RENDA))

    aluno = oferta[COLUNAS_OFERTA].to_frame().T
    aluno["Sexo"] = OPCOES_SEXO[sexo]
    aluno["Cor / Raça"] = cor_raca
    aluno["Renda Familiar"] = OPCOES_RENDA[renda]
    aluno["idade_ingresso"] = idade
    aluno = aluno[FEATURES].infer_objects()

    probabilidade = modelo.predict_proba(aluno)[0, 1]
    nivel, icone = nivel_de_risco(probabilidade)

    st.divider()
    st.subheader("Resultado")
    col_prob, col_nivel = st.columns(2)
    col_prob.metric("Probabilidade estimada de evasão", f"{probabilidade:.0%}")
    col_nivel.metric("Nível de risco", f"{icone} {nivel}")
    st.caption(
        f"Faixas: baixo abaixo de {LIMITE_MEDIO:.0%}, médio de {LIMITE_MEDIO:.0%} a "
        f"{LIMITE_ALTO:.0%}, alto a partir de {LIMITE_ALTO:.0%}."
    )

    st.markdown("**O que mais pesou nesta estimativa**")
    contrib = contribuicoes(modelo, aluno)
    principais = contrib.reindex(contrib.abs().sort_values().index[-8:])
    rotulos = [f"{v} = {aluno.iloc[0][v]}" for v in principais.index]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.barh(rotulos, principais.values,
            color=["crimson" if v > 0 else "steelblue" for v in principais])
    ax.axvline(0, color="gray", linewidth=1)
    ax.set_xlabel("← diminui o risco          aumenta o risco →")
    fig.tight_layout()
    st.pyplot(fig)
    st.caption(
        "Contribuição de cada variável (SHAP) para a estimativa deste perfil. "
        "Vermelho aumenta o risco; azul diminui."
    )


def tela_exploracao() -> None:
    st.subheader("Evasão no IFSC: dados usados no modelo")
    st.markdown(
        "Microdados de Eficiência Acadêmica 2023 da Plataforma Nilo Peçanha (MEC/SETEC): "
        "17.839 matrículas do IFSC com desfecho conhecido, **61,7% de evasão**."
    )
    graficos = [
        ("eda_evasao_tipo_curso.png", "Por tipo de curso"),
        ("eda_evasao_tipo_oferta.png", "Por tipo de oferta"),
        ("eda_evasao_turno.png", "Por turno"),
        ("eda_evasao_renda.png", "Por renda familiar"),
        ("eda_evasao_cor_raca.png", "Por cor / raça"),
        ("eda_evasao_idade_ingresso.png", "Por idade no ingresso"),
        ("eda_evasao_campus.png", "Por campus"),
    ]
    for arquivo, titulo in graficos:
        caminho = PASTA_IMG / arquivo
        if caminho.exists():
            st.markdown(f"**{titulo}**")
            st.image(str(caminho))


def tela_sobre() -> None:
    st.subheader("Sobre o modelo")
    st.markdown(
        """
- **Modelo:** Random Forest treinado com o perfil de ingresso (17 variáveis do curso e do estudante).
- **Desempenho:** ROC-AUC de cerca de 0,72 na validação cruzada por turma. O modelo ordena razoavelmente os alunos por risco, mas **erra bastante** em casos individuais.
- **Onde ele erra mais:** em cursos FIC (encontra só metade dos alunos que evadem) e nos cursos superiores (marca quase todos como risco).
- **Justiça:** o modelo marca como risco, sem necessidade, mais alunos pretos, pardos e de menor renda do que brancos e de maior renda.
- **O que ele não sabe:** notas, frequência, saúde, trabalho e motivação, que pesam muito na evasão.

Detalhes no [relatório](https://github.com/ifsc-sj-projetos-ia/evasao-ifsc/blob/main/docs/relatorio.md) e no [notebook de modelagem](https://github.com/ifsc-sj-projetos-ia/evasao-ifsc/blob/main/notebooks/03_modelagem.ipynb).
"""
    )


def main() -> None:
    st.set_page_config(page_title="Alerta de evasão IFSC", page_icon="🎓", layout="wide")
    st.title("🎓 Alerta de risco de evasão no IFSC")
    st.warning(AVISO)

    if not ARQUIVO_MODELO.exists():
        st.error(
            "Modelo não encontrado em `models/modelo_final.joblib`. "
            "Treine o modelo com `python -m src.treinar` e recarregue a página."
        )
        st.stop()

    modelo = carregar_modelo()
    ofertas = carregar_ofertas()

    aba_previsao, aba_exploracao, aba_sobre = st.tabs(["Previsão", "Exploração", "Sobre o modelo"])
    with aba_previsao:
        tela_previsao(modelo, ofertas)
    with aba_exploracao:
        tela_exploracao()
    with aba_sobre:
        tela_sobre()


main()
