# Previsão de Risco de Evasão Escolar no IFSC

Modelo de Machine Learning para estimar o risco de evasão escolar no Instituto Federal de Santa Catarina (IFSC) a partir do perfil de ingresso do estudante, usando os microdados públicos da Plataforma Nilo Peçanha (PNP).

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ifsc-sj-projetos-ia/evasao-ifsc/blob/main/notebooks/colab_completo.ipynb)

<img src="docs/img/app_previsao_alto.png" width="80%" alt="Tela de previsão do app">

## Problema e Motivação

A evasão é um dos maiores problemas dos Institutos Federais. Cada estudante que sai antes de concluir é uma vaga pública que não forma ninguém e, muitas vezes, alguém que desiste de uma qualificação de que precisava.

No IFSC o problema é grande: no recorte usado aqui, **61,7% das 17.839 matrículas com desfecho conhecido terminaram em evasão**. A taxa muda bastante conforme o tipo de oferta, o turno, a renda e outros fatores do perfil de ingresso.

A proposta é um **sistema de alerta precoce**: a partir do perfil de ingresso, o modelo estima a probabilidade de evasão, para que o campus ofereça apoio (assistência estudantil, tutoria, acompanhamento) antes que o estudante desista.

O modelo é uma **ferramenta de apoio**. Ele não deve ser usado para selecionar, excluir ou punir estudantes. A análise ética e as limitações estão no [relatório](docs/relatorio.md). Os slides da apresentação estão em [`docs/apresentacao.pdf`](docs/apresentacao.pdf).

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

Classificação binária supervisionada: o modelo recebe o perfil de ingresso e devolve a probabilidade de evasão. Todos os modelos foram comparados com **validação cruzada por turma** (5 partes) no treino, com o **ROC-AUC** como métrica principal e o **F1-macro** como secundária. A acurácia não serve aqui: um modelo que diz "todo mundo evade" já acerta 61,7%.

| Modelo | ROC-AUC | F1-macro |
|---|---|---|
| **Random Forest** | **0,723** | **0,640** |
| XGBoost | 0,714 | 0,636 |
| Random Forest (sem variáveis sensíveis) | 0,705 | 0,628 |
| XGBoost (sem variáveis sensíveis) | 0,694 | 0,627 |
| Regressão Logística (baseline) | 0,679 | 0,620 |
| Dummy ("todo mundo evade") | 0,500 | 0,382 |

**Modelo final: Random Forest com as variáveis sensíveis**, escolhido por uma regra definida antes dos resultados: maior ROC-AUC, desempate pelo modelo mais simples quando a diferença é menor que 0,01, e sem sexo, cor/raça e renda se tirá-las custar menos de 0,01. Tirá-las custou 0,018.

**Resultado no teste** (20% dos registros, em turmas que o modelo nunca viu, usado uma única vez):

| Métrica | Validação cruzada | Teste |
|---|---|---|
| ROC-AUC | 0,720 | **0,718** |
| F1-macro | 0,641 | **0,642** |
| Recall (evadiu) | 0,658 | 0,617 |
| Precisão (evadiu) | 0,746 | 0,767 |

Na coluna da validação cruzada, as métricas são calculadas sobre todas as previsões juntas (cada aluno previsto pelo modelo que não viu a turma dele). Por isso o ROC-AUC sai 0,720, e não 0,723 como na média das 5 partes da tabela anterior.

<p>
  <img src="docs/img/final_curva_roc_teste.png" width="45%" alt="Curva ROC do modelo final">
  <img src="docs/img/final_shap_importancia.png" width="45%" alt="Variáveis que mais pesam na previsão">
</p>

- O que mais pesa na previsão são as características do **curso** (duração prevista, carga horária e campus), seguidas da renda familiar e da idade de ingresso.
- O alerta é mais útil nos cursos técnicos. O ponto fraco são os cursos FIC, onde a evasão (muitas vezes reprovação por falta) depende do que acontece durante o curso, e a pós-graduação, com o pior ROC-AUC.
- O modelo **não erra igual para todos os grupos**: concluintes pretos, pardos, homens e de baixa renda são marcados "de risco" sem precisar com mais frequência. A análise completa está no [relatório](docs/relatorio.md).
- Um ROC-AUC de cerca de 0,72 é o limite do que o perfil de ingresso consegue dizer. Dados de notas e frequência do primeiro semestre seriam o próximo passo.

Detalhes em [`03_modelagem.ipynb`](notebooks/03_modelagem.ipynb) (comparação) e [`04_modelo_final.ipynb`](notebooks/04_modelo_final.ipynb) (escolha, análise por grupos e teste).

## Como executar

**Sem instalar nada:** abra o [notebook do Colab](https://colab.research.google.com/github/ifsc-sj-projetos-ia/evasao-ifsc/blob/main/notebooks/colab_completo.ipynb) e use *Ambiente de execução → Executar tudo*. Ele clona o repositório, instala as dependências, prepara os dados, treina e avalia o modelo final em poucos minutos.

**Na sua máquina:** requer **Python 3.11** e Git.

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

Treina a Random Forest e salva o modelo em `models/modelo_final.joblib`, em cerca de 15 segundos.

### 4. Abrir a demo

```bash
streamlit run app/app.py
```

O navegador abre em `http://localhost:8501`. Na aba **Previsão**, escolha campus, curso, turno e o perfil do estudante para ver a probabilidade estimada de evasão, o nível de risco e os fatores que mais pesaram. As abas **Exploração** e **Sobre o modelo** mostram os dados e as limitações.

<p>
  <img src="docs/img/app_previsao_baixo.png" width="45%" alt="Perfil de risco baixo">
  <img src="docs/img/app_previsao_alto.png" width="45%" alt="Perfil de risco alto">
</p>

Mesmo curso (Técnico em Eletrônica, Campus Florianópolis), dois perfis: integrado vespertino aos 16 anos (11%, risco baixo) e subsequente noturno aos 32 anos com renda de até 0,5 salário mínimo (75%, risco alto).

### 5. Notebooks

Os notebooks já estão no repositório com os resultados, para leitura direta no GitHub:

| Notebook | Conteúdo | Tempo para rodar |
|---|---|---|
| [`01_exploracao.ipynb`](notebooks/01_exploracao.ipynb) | Análise exploratória | ~15 s |
| [`02_preparacao.ipynb`](notebooks/02_preparacao.ipynb) | Preparação dos dados, etapa por etapa | ~10 s |
| [`03_modelagem.ipynb`](notebooks/03_modelagem.ipynb) | Modelos, comparação, limiar, SHAP, justiça e erros | ~40 min (buscas de hiperparâmetros) |
| [`04_modelo_final.ipynb`](notebooks/04_modelo_final.ipynb) | Escolha do modelo final, análise por grupos, SHAP e teste | ~5 min |
| [`colab_completo.ipynb`](notebooks/colab_completo.ipynb) | Projeto de ponta a ponta no Colab: dados, treino e avaliação no teste | alguns minutos no Colab (com a instalação), ~1 min local |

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
│   ├── apresentacao.pdf        ← slides da apresentação
│   └── img/                    ← gráficos dos notebooks
├── models/                     ← modelo treinado (gerado por src/treinar.py)
├── notebooks/
│   ├── 01_exploracao.ipynb
│   ├── 02_preparacao.ipynb
│   ├── 03_modelagem.ipynb
│   ├── 04_modelo_final.ipynb
│   └── colab_completo.ipynb    ← tudo de ponta a ponta no Colab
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
