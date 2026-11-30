# Previsão de Risco de Evasão Escolar no IFSC

Modelo de Machine Learning para estimar o risco de evasão escolar no Instituto Federal de Santa Catarina (IFSC) a partir do perfil de ingresso do estudante, usando os microdados públicos da Plataforma Nilo Peçanha (PNP).

> 🚧 Projeto em desenvolvimento: as seções abaixo serão completadas ao longo do projeto.

## Problema e Motivação

A evasão é um dos maiores problemas dos Institutos Federais. Cada estudante que sai antes de concluir é uma vaga pública que não forma ninguém e, muitas vezes, alguém que desiste de uma qualificação de que precisava.

No IFSC o problema é grande: no recorte usado aqui, **61,7% das 17.839 matrículas com desfecho conhecido terminaram em evasão**. A taxa muda bastante conforme o tipo de oferta, o turno, a renda e outros fatores do perfil de ingresso.

A proposta é um **sistema de alerta precoce**: a partir do perfil de ingresso, o modelo estima a probabilidade de evasão, para que o campus ofereça apoio (assistência estudantil, tutoria, acompanhamento) antes que o estudante desista.

O modelo é uma **ferramenta de apoio**. Ele não deve ser usado para selecionar, excluir ou punir estudantes. A análise ética e as limitações estão no [relatório](docs/relatorio.md).

## Dados

Microdados de **Eficiência Acadêmica 2023** da Plataforma Nilo Peçanha (MEC/SETEC). Fonte, download, recorte do IFSC e descrição das variáveis: ver [`data/README.md`](data/README.md).

## Modelo e Resultados

_Em construção._

## Como executar

_Em construção._

## Estrutura do repositório

```
evasao-ifsc/
├── app/          ← demo em Streamlit
├── data/         ← instruções de download e recorte do IFSC
├── docs/         ← relatório e imagens
├── models/       ← modelo treinado (gerado pelos scripts)
├── notebooks/    ← exploração, preparação e modelagem
└── src/          ← código-fonte (carga, preparação, treino, avaliação)
```

## Licença

Distribuído sob a licença MIT. Ver [`LICENSE`](LICENSE).

Os dados da PNP são publicados pelo MEC sob a licença Open Data Commons Open Database License (ODbL).
