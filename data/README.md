# Dados

## Fonte

**Plataforma Nilo Peçanha (PNP)**: estatísticas oficiais da Rede Federal de Educação Profissional, Científica e Tecnológica, publicadas pelo MEC/SETEC.

- **Conjunto usado:** Microdados de **Eficiência Acadêmica**, PNP 2024 (ano-base 2023)
- **Página de download:** <https://dadosabertos.mec.gov.br/pnp/item/261-2023-microdados-eficiencia-academica>
- **Portal da PNP no MEC:** <https://dadosabertos.mec.gov.br/pnp>
- **Licença dos dados:** Open Data Commons Open Database License (ODbL)

O arquivo traz **uma linha por ciclo de matrícula com término previsto no ano anterior ao ano-base** (aqui, ciclos que deveriam terminar em 2022, iniciados entre 2017 e 2022), com a **situação final** de cada um (concluído, evadido ou em curso). Por isso ele é a base adequada para um modelo de evasão.

## O que está no repositório

| Arquivo | Conteúdo | Versionado? |
|---|---|---|
| `data/ifsc/eficiencia_academica_2023_ifsc.csv` | Recorte do IFSC (19.724 linhas, 54 colunas, ~10 MB) | ✅ Sim |
| `data/raw/microdados_eficiencia_academica_2023.csv` | Arquivo original da Rede Federal (~800 mil linhas, ~400 MB) | ❌ Não (grande demais para o GitHub) |

**Para trabalhar com o IFSC, não é preciso baixar nada:** o recorte já está no repositório.

```python
from src.carregar_dados import ler_recorte_ifsc

df = ler_recorte_ifsc()
```

## Como reproduzir o recorte a partir do arquivo original

1. Acesse a [página de download](https://dadosabertos.mec.gov.br/pnp/item/261-2023-microdados-eficiencia-academica) e baixe o CSV de microdados de eficiência acadêmica. O servidor do MEC costuma ser lento; o download pode demorar alguns minutos.
2. Salve o arquivo como:
   ```
   data/raw/microdados_eficiencia_academica_2023.csv
   ```
3. Na raiz do repositório, rode:
   ```bash
   python -m src.carregar_dados
   ```
   O script lê o arquivo original, filtra `Instituição == "Instituto Federal de Santa Catarina"` e regrava `data/ifsc/eficiencia_academica_2023_ifsc.csv`.

### Formato do arquivo original

- CSV em UTF-8, separador `;`, decimal com vírgula (`1,085`), quebra de linha CRLF
- Datas no formato `dd/mm/aaaa`
- 54 colunas, sem linhas malformadas

### Formato do recorte do IFSC

- CSV padrão: separador `,`, decimal com ponto
- Datas no formato ISO (`aaaa-mm-dd`)
- Colunas de código (ex.: `Código da Matricula`) lidas como texto

## Recorte do IFSC: resumo

19.724 registros, 23 campi.

| Categoria da Situação | Situação de Matrícula | Registros |
|---|---|---|
| Concluídos | Concluída | 6.790 |
| Concluintes | Integralizada | 36 |
| Evadidos | Desligada | 4.318 |
| Evadidos | Reprovado | 3.234 |
| Evadidos | Abandono | 2.883 |
| Evadidos | Transf. externa | 368 |
| Evadidos | Cancelada | 206 |
| Evadidos | Transf. interna | 4 |
| Em Curso | Em curso | 1.885 |

## Dicionário de dados

Colunas do recorte do IFSC (`data/ifsc/eficiencia_academica_2023_ifsc.csv`) e colunas criadas na preparação. Os tipos são os do recorte lido com `ler_recorte_ifsc()`.

### Colunas do arquivo

| Coluna | Significado | Tipo | Uso no modelo |
|---|---|---|---|
| `Ano` | Ano-base da coleta (sempre 2023) | inteiro | Descartada: constante |
| `Carga Horaria` | Carga horária total do curso, em horas | inteiro | Variável numérica |
| `Carga Horaria Mínima` | Carga horária mínima exigida para o tipo de curso | inteiro | Variável numérica |
| `Categoria da Situação` | Situação agrupada: Concluídos, Concluintes, Evadidos ou Em Curso | texto | Alvo: origem de `evadiu` (Em Curso é removido) |
| `Co Inst` | Código da instituição | texto | Descartada: constante no IFSC |
| `Cod Unidade` | Código do campus | texto | Descartada: identificador (o campus entra por `Unidade de Ensino`) |
| `Cor / Raça` | Cor ou raça declarada pelo estudante, incluindo "Não declarada" | texto | Variável categórica sensível |
| `Código da Matricula` | Identificador da matrícula (uma por linha) | texto | Descartada: identificador |
| `Código da Unidade de Ensino - SISTEC` | Código do campus no SISTEC | texto | Descartada: identificador |
| `Código do Ciclo Matricula` | Identificador do ciclo, ou seja, da turma (533 turmas com desfecho) | texto | Auxiliar: vira `turma`, usada na divisão treino/teste e na validação cruzada |
| `Código do Município com DV` | Código IBGE do município do campus | texto | Descartada: identificador, redundante com o campus |
| `Data de Fim Previsto do Ciclo` | Data prevista para o fim da turma (sempre em 2022) | data | Descartada: usada só para criar `duracao_prevista_meses` |
| `Data de Inicio do Ciclo` | Data de início da turma (2017 a 2022) | data | Descartada: usada só para criar `idade_ingresso` e `duracao_prevista_meses` |
| `Data de Ocorrencia da Matricula` | Mês em que a matrícula foi feita | data | Descartada: redundante com a data de início |
| `Eixo Tecnológico` | Área ampla do curso (12 eixos) | texto | Variável categórica |
| `Faixa Etária` | Faixa de idade no ano-base | texto | Descartada: idade em 2023, não no ingresso (vazaria o tempo decorrido) |
| `Fator Esforço Curso` | Peso do curso usado pela Rede Federal no cálculo de matrículas equivalentes | decimal | Variável numérica |
| `Fonte de Financiamento` | Programa que financia a oferta (ex.: UAB, EJA, sem programa) | texto | Variável categórica |
| `Idade` | Idade do estudante no ano-base (2023) | inteiro | Descartada: substituída por `idade_ingresso` |
| `Instituição` | Nome da instituição | texto | Descartada: constante no IFSC |
| `Matrícula Atendida` | Se a matrícula foi atendida no ano-base | texto | Descartada: vazamento, depende da situação no ano |
| `Modalidade de Ensino` | Presencial ou a distância | texto | Variável categórica |
| `Município` | No arquivo original vem com a região, e não o município | texto | Descartada: constante no IFSC (cabeçalho trocado) |
| `Mês De Ocorrência da Situação` | Mês em que a situação final aconteceu | data | Descartada: vazamento, é a data do desfecho |
| `Nome de Curso` | Nome do curso (147 cursos) | texto | Descartada: muitas categorias, informação já coberta por tipo, eixo e subeixo |
| `Número de registros` | Contador (sempre 1) | inteiro | Descartada: constante |
| `Região` | No arquivo original vem com o nome da instituição, e não a região | texto | Descartada: constante no IFSC (cabeçalho trocado) |
| `Renda Familiar` | Faixa de renda familiar per capita em salários mínimos, incluindo "Não declarada" | texto | Variável categórica sensível |
| `Sexo` | Sexo do estudante (F, M ou S/I) | texto | Variável categórica sensível |
| `Situação de Matrícula` | Situação detalhada (concluída, desligada, abandono, reprovado etc.) | texto | Auxiliar: vira `situacao_matricula`, só para o experimento sem "Reprovado" (é o desfecho, vazamento se usada) |
| `Subeixo Tecnológico` | Área específica do curso (39 subeixos) | texto | Variável categórica (subeixos raros viram "Outros") |
| `Tipo de Curso` | FIC, técnico, tecnologia, bacharelado, licenciatura, especialização ou mestrado | texto | Variável categórica; também vira o auxiliar `grupo_curso` |
| `Tipo de Oferta` | Integrado, subsequente, concomitante, PROEJA ou "Não se aplica" (cursos não técnicos) | texto | Variável categórica |
| `Turno` | Matutino, vespertino, noturno, integral ou "Não se aplica" (cursos a distância) | texto | Variável categórica |
| `UF` | Estado (sempre SC) | texto | Descartada: constante |
| `Unidade de Ensino` | Campus (23 unidades, incluindo o centro de EAD) | texto | Variável categórica |
| `Vagas Extraordinárias ...` e `Vagas Regulares ...` (18 colunas) | Vagas da oferta por tipo (regular ou extraordinária) e por reserva (ampla concorrência e cotas l1 a l14) | decimal | Descartadas: a maioria é quase constante; a soma vira `total_vagas` |

### Colunas criadas

| Coluna | Significado | Tipo | Uso no modelo |
|---|---|---|---|
| `evadiu` | 1 se a categoria é "Evadidos", 0 se é "Concluídos" ou "Concluintes" | inteiro | Alvo |
| `idade_ingresso` | `Idade - (2023 - ano de início do ciclo)`: idade aproximada ao entrar no curso | inteiro | Variável numérica |
| `duracao_prevista_meses` | Meses entre o início e o fim previsto do ciclo | decimal | Variável numérica |
| `total_vagas` | Soma das 18 colunas de vagas (tamanho da oferta) | decimal | Variável numérica |
| `turma` | Cópia de `Código do Ciclo Matricula` | texto | Auxiliar: grupos da divisão e da validação cruzada, nunca entra no modelo |
| `grupo_curso` | Tipo de curso agrupado em FIC, Técnico, Superior e Pós | texto | Auxiliar: métricas por grupo, nunca entra no modelo |
| `situacao_matricula` | Cópia de `Situação de Matrícula` | texto | Auxiliar: experimento sem "Reprovado", nunca entra no modelo |

## Decisões de tratamento

### Alvo

| Categoria da Situação | Alvo |
|---|---|
| Evadidos (desligada, reprovado, abandono, transferência externa/interna, cancelada) | `evadiu = 1` |
| Concluídos, Concluintes | `evadiu = 0` |
| Em Curso | removido (desfecho desconhecido) |

Resultado: **17.839 registros, 61,7% de evasão**.

### Escopo

- **Só o IFSC**, tanto no treino quanto no teste. O volume é suficiente e o foco fica no problema da instituição.
- **Cursos FIC incluídos** (9.266 registros, cerca de metade da base). O tipo de curso entra como variável, e as métricas também são reportadas por grupo (FIC, Técnico, Superior, Pós).
- **"Reprovado" é tratado como evasão**, seguindo a definição oficial da PNP. Dos 3.234 registros "Reprovado", 3.227 são de cursos FIC, nos quais a reprovação costuma ser por frequência, ou seja, um abandono na prática. Um experimento à parte avalia o modelo sem esses registros.

### Variáveis

| Tipo | Variáveis |
|---|---|
| Curso | `Tipo de Curso`, `Tipo de Oferta`, `Modalidade de Ensino`, `Turno`, `Eixo Tecnológico`, `Subeixo Tecnológico` (categorias com menos de 50 registros agrupadas em "Outros"), `Unidade de Ensino`, `Fonte de Financiamento`, `Carga Horaria`, `Carga Horaria Mínima`, `Fator Esforço Curso` |
| Estudante | `Sexo`, `Cor / Raça`, `Renda Familiar` ("Não declarada" mantida como categoria própria) |
| Criadas | `idade_ingresso`, `duracao_prevista_meses`, `total_vagas` (ver abaixo) |

**Variáveis criadas:**
- `idade_ingresso = Idade − (2023 − ano de início do ciclo)`. A coluna `Idade` do arquivo é a idade no ano-base (2023), não no ingresso; usá-la diretamente vazaria informação sobre o tempo decorrido. Pelo mesmo motivo, `Faixa Etária` não é usada.
- `duracao_prevista_meses = (Data de Fim Previsto − Data de Início do Ciclo) / 30,44`.
- `total_vagas`: soma das 18 colunas `Vagas ...` (tamanho da oferta). As colunas originais são descartadas, porque a maioria é quase constante.

**Colunas descartadas:**
- **Vazamento** (revelam o desfecho): `Situação de Matrícula`, `Categoria da Situação`, `Mês De Ocorrência da Situação`, `Matrícula Atendida`.
- **Identificadores e constantes:** `Código da Matricula`, `Código do Ciclo Matricula`, `Número de registros`, `Ano`, `Instituição`, `Co Inst`, `Cod Unidade`, `Código da Unidade de Ensino - SISTEC`, `Código do Município com DV`, `Município`, `Região`, `UF`.
- **Redundantes:** `Nome de Curso` (147 categorias; a informação já está no tipo, eixo e subeixo), `Idade`, `Faixa Etária`, `Data de Ocorrencia da Matricula`, `Data de Inicio do Ciclo` e `Data de Fim Previsto do Ciclo` (usadas só para criar variáveis).

### Limpeza

- **7 registros removidos** por idade de ingresso impossível (menor que 14 ou maior que 80 anos, por exemplo 2 e 109 anos): erros de cadastro.
- **Sem valores nulos e sem linhas duplicadas** no recorte. Ausências aparecem como categorias explícitas ("Não declarada"), mantidas como categoria própria.
- **Subeixos tecnológicos com menos de 50 registros no treino** viram "Outros" (38 → 30 categorias). A contagem usa só o treino.

O passo a passo, com o antes e o depois de cada etapa, está em [`notebooks/02_preparacao.ipynb`](../notebooks/02_preparacao.ipynb).

### Divisão treino/teste

**Por turma, estratificada pelo alvo** (`StratifiedGroupKFold`, 5 folds, 1 para teste, `random_state=42`):

| Conjunto | Registros | Turmas | Evasão |
|---|---|---|---|
| Treino | 14.273 | 412 | 61,7% |
| Teste | 3.559 | 121 | 61,8% |

- Cada `Código do Ciclo Matricula` é uma **turma** (533 no total, mediana de 29 alunos). Alunos da mesma turma compartilham curso, campus, carga horária e datas, e tendem a ter o mesmo desfecho: **só a taxa de evasão dos colegas de turma já prevê o desfecho com ROC-AUC de 0,75**. Numa divisão aleatória, colegas de turma ficariam em treino e teste, e o resultado seria otimista demais. Como o sistema seria usado em **turmas novas**, nenhuma turma aparece nos dois conjuntos.
- **A validação cruzada dos modelos também é por turma:** `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)` com `groups=treino["turma"]`.
- A divisão por ano de início **não** é usada: como o arquivo reúne ciclos com término previsto em 2022, o ano de início indica a duração do curso (2017 = bacharelado, 2022 = FIC curto).

### Arquivos gerados (`python -m src.preparar_dados`)

`data/processed/treino.csv` e `data/processed/teste.csv` (não versionados; gerados em segundos). Colunas:
- **17 variáveis do modelo** (`FEATURES` em `src/preparar_dados.py`);
- **alvo** `evadiu`;
- **3 colunas auxiliares, que NUNCA entram no modelo:**
  - `turma`: grupos da validação cruzada;
  - `grupo_curso`: FIC / Técnico / Superior / Pós, para métricas por grupo;
  - `situacao_matricula`: para o experimento sem "Reprovado". É o próprio desfecho, então usá-la como variável seria vazamento.

Use sempre `separar_X_y(df)` (ou `separar_X_y(df, sem_sensiveis=True)`) para montar `X` e `y`.

### Problemas de qualidade encontrados

- **Cabeçalhos trocados no arquivo original:** a coluna `Município` contém a região, e a coluna `Região` contém o nome da instituição. No recorte do IFSC ambas são constantes e são descartadas.
- **Viés de seleção nos cursos superiores:** só aparecem ciclos com término previsto em 2022. Quem atrasou costuma aparecer como "em curso" e é removido, o que infla a taxa de evasão de bacharelados e licenciaturas.
