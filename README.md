# Previsão de Risco de Evasão Escolar no IFSC

Modelo de Machine Learning para estimar o risco de evasão escolar no Instituto Federal de Santa Catarina (IFSC) a partir do perfil de ingresso do estudante, usando os microdados públicos da Plataforma Nilo Peçanha (PNP).

> 🚧 Projeto em desenvolvimento: as seções abaixo serão completadas ao longo do projeto.

## Problema e Motivação

A evasão é um dos maiores problemas dos Institutos Federais. Cada estudante que sai antes de concluir é uma vaga pública que não forma ninguém e, muitas vezes, alguém que desiste de uma qualificação de que precisava.

No IFSC o problema é grande: no recorte usado aqui, **61,7% das 17.839 matrículas com desfecho conhecido terminaram em evasão**. A taxa muda bastante conforme o tipo de oferta, o turno, a renda e outros fatores do perfil de ingresso.

A proposta é um **sistema de alerta precoce**: a partir do perfil de ingresso, o modelo estima a probabilidade de evasão, para que o campus ofereça apoio (assistência estudantil, tutoria, acompanhamento) antes que o estudante desista.

O modelo é uma **ferramenta de apoio**. Ele não deve ser usado para selecionar, excluir ou punir estudantes. A análise ética e as limitações estão no [relatório](docs/relatorio.md).

## Dados

**Fonte:** microdados de **Eficiência Acadêmica 2023** da [Plataforma Nilo Peçanha](https://dadosabertos.mec.gov.br/pnp) (MEC/SETEC), licença ODbL. Cada linha é um ciclo de matrícula com término previsto em 2022 e a sua situação final (concluído, evadido ou em curso).

**Recorte:** só o IFSC, com 19.724 matrículas em 23 campi. O recorte já está no repositório ([`data/ifsc/`](data/ifsc/)), então não é preciso baixar o arquivo completo da Rede Federal (~400 MB).

**Alvo:** `evadiu = 1` para os evadidos (desligamento, reprovação, abandono, transferência, cancelamento) e `evadiu = 0` para os concluintes. As matrículas ainda em curso são removidas. Resultado: **17.839 registros, 61,7% de evasão**.

**Variáveis (17), todas conhecidas no ingresso:**

| Tipo | Variáveis |
|---|---|
| Curso | tipo de curso, tipo de oferta, modalidade, turno, eixo e subeixo tecnológico, campus, fonte de financiamento, carga horária, carga horária mínima, fator de esforço, duração prevista, total de vagas |
| Estudante | idade no ingresso, sexo, cor/raça, renda familiar per capita |

**Tratamento:**
- Criação da **idade no ingresso**. A coluna original traz a idade no ano-base, o que vazaria informação.
- Remoção das colunas que revelam o desfecho (vazamento) e de identificadores.
- Remoção de 7 registros com idade impossível (erros de cadastro).
- "Não declarada" mantida como categoria própria em renda e cor/raça.
- **Divisão treino/teste por turma** (80/20). Alunos da mesma turma tendem a ter o mesmo desfecho, então nenhuma turma aparece nos dois conjuntos. Assim o teste simula o uso real: prever alunos de turmas novas.

Detalhes e justificativas de cada decisão: [`data/README.md`](data/README.md). Passo a passo com o antes e o depois: [`notebooks/02_preparacao.ipynb`](notebooks/02_preparacao.ipynb).

## Modelo e Resultados

_Em construção._

## Como executar

Requer **Python 3.11** e Git.

### 1. Instalação

```bash
git clone https://github.com/ifsc-sj-projetos-ia/evasao-ifsc.git
cd evasao-ifsc

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Todos os comandos abaixo são rodados **na raiz do repositório**, com o ambiente ativado.

### 2. Preparar os dados

```bash
python -m src.preparar_dados
```

Gera `data/processed/treino.csv` e `data/processed/teste.csv` a partir do recorte do IFSC, em poucos segundos.

### 3. Treinar o modelo final

```bash
python -m src.treinar
```

Treina a Random Forest e salva o modelo em `models/modelo_final.joblib`.

> O script `src/treinar.py` ainda está sendo finalizado.

### 4. Abrir a demo

```bash
streamlit run app/app.py
```

O navegador abre em `http://localhost:8501`. Na aba **Previsão**, escolha campus, curso, turno e o perfil do estudante para ver a probabilidade estimada de evasão, o nível de risco e os fatores que mais pesaram. As abas **Exploração** e **Sobre o modelo** mostram os dados e as limitações.

### 5. Notebooks

Os notebooks já estão no repositório com os resultados, para leitura direta no GitHub:

| Notebook | Conteúdo | Tempo para rodar |
|---|---|---|
| [`01_exploracao.ipynb`](notebooks/01_exploracao.ipynb) | Análise exploratória | ~15 s |
| [`02_preparacao.ipynb`](notebooks/02_preparacao.ipynb) | Preparação dos dados, etapa por etapa | ~10 s |
| [`03_modelagem.ipynb`](notebooks/03_modelagem.ipynb) | Modelos, comparação, limiar, SHAP, justiça e erros | ~40 min (buscas de hiperparâmetros) |

Para executar de novo, abra no VS Code ou no Jupyter, ou rode:

```bash
python -m nbconvert --to notebook --execute --inplace notebooks/02_preparacao.ipynb
```

### Opcional: reproduzir o recorte do IFSC a partir dos dados originais

Baixe os microdados da PNP conforme [`data/README.md`](data/README.md) e rode `python -m src.carregar_dados`.

## Estrutura do repositório

```
evasao-ifsc/
├── app/
│   └── app.py                  ← demo em Streamlit
├── data/
│   ├── README.md               ← fonte, decisões de tratamento e dicionário de dados
│   └── ifsc/                   ← recorte do IFSC (versionado)
├── docs/
│   ├── relatorio.md            ← escopo, requisitos e análise ética
│   └── img/                    ← gráficos dos notebooks
├── models/                     ← modelo treinado (gerado por src/treinar.py)
├── notebooks/
│   ├── 01_exploracao.ipynb
│   ├── 02_preparacao.ipynb
│   └── 03_modelagem.ipynb
├── src/
│   ├── carregar_dados.py       ← leitura dos microdados e recorte do IFSC
│   ├── preparar_dados.py       ← alvo, variáveis, limpeza e divisão por turma
│   ├── config.py               ← configurações da modelagem
│   ├── avaliar.py              ← métricas, validação cruzada por turma, métricas por grupo
│   └── treinar.py              ← treino e gravação do modelo final
└── requirements.txt
```

## Licença

Distribuído sob a licença MIT. Ver [`LICENSE`](LICENSE).

Os dados da PNP são publicados pelo MEC sob a licença Open Data Commons Open Database License (ODbL).
