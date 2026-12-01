# Relatório: Previsão de Risco de Evasão Escolar no IFSC

## 1. Escopo

O sistema estima a probabilidade de um estudante do IFSC evadir do curso, usando só o perfil de ingresso: o curso (tipo, oferta, modalidade, turno, eixo, subeixo, campus, financiamento, carga horária e duração prevista), o tamanho da oferta e alguns dados do estudante (idade no ingresso, sexo, cor/raça e renda familiar).

A ideia é ser um alerta precoce. Com a probabilidade em mãos, o campus pode priorizar quem recebe apoio primeiro (assistência estudantil, tutoria, acompanhamento pedagógico) antes que a evasão aconteça.

Os dados são os microdados de Eficiência Acadêmica 2023 da Plataforma Nilo Peçanha, recortados para o IFSC: 17.839 matrículas com desfecho conhecido, das quais 61,7% terminaram em evasão. Os detalhes do tratamento estão em [`data/README.md`](../data/README.md).

**Fora do escopo:**

- decidir sozinho quem recebe ou perde algum benefício, vaga ou atendimento;
- selecionar candidatos no ingresso;
- explicar por que um estudante específico evadiu (o modelo mostra associações, não causas);
- acompanhar o estudante durante o curso, já que o modelo não usa notas nem frequência;
- outras instituições da Rede Federal.

## 2. Requisitos

**Funcionais**

| Código | Requisito |
|---|---|
| RF01 | Receber o perfil de ingresso de um estudante (campus, curso, turno, idade, renda etc.) |
| RF02 | Retornar a probabilidade de evasão e a faixa de risco (baixo abaixo de 40%, médio de 40% a 70%, alto a partir de 70%) |
| RF03 | Exibir os principais fatores que pesaram naquela previsão |
| RF04 | Exibir estatísticas exploratórias da base |

**Não funcionais**

| Código | Requisito |
|---|---|
| RNF01 | Reprodutível: semente fixa (42), versões fixas no `requirements.txt` e o recorte do IFSC versionado, sem precisar baixar os dados brutos |
| RNF02 | Rodar localmente e no Google Colab |
| RNF03 | O app mostra sempre o aviso: "Ferramenta de apoio. Não deve ser usada para selecionar, excluir ou punir estudantes." |
| RNF04 | Avaliação honesta: divisão treino/teste por turma e conjunto de teste usado uma única vez |

## 3. Resultados

Todos os modelos foram comparados com validação cruzada por turma (5 partes) no treino. A métrica principal é o ROC-AUC, e a secundária é o F1-macro. A acurácia e o recall da classe "evadiu" enganam aqui: um modelo que diz "todo mundo evade" já acerta 61,7% e tem recall de 100%.

| Modelo | ROC-AUC | F1-macro |
|---|---|---|
| **Random Forest** | **0,723** | **0,640** |
| XGBoost | 0,714 | 0,636 |
| Random Forest (sem variáveis sensíveis) | 0,705 | 0,628 |
| XGBoost (sem variáveis sensíveis) | 0,694 | 0,627 |
| Regressão Logística (baseline) | 0,679 | 0,620 |
| Dummy ("todo mundo evade") | 0,500 | 0,382 |

**Modelo final: Random Forest com as variáveis sensíveis.** A escolha seguiu uma regra combinada antes de ver os resultados: fica o maior ROC-AUC, com desempate pelo modelo mais simples quando a diferença é menor que 0,01, e sem as variáveis sensíveis se tirá-las custar menos de 0,01. O XGBoost ficou 0,009 abaixo, mas é mais complexo. Tirar as variáveis sensíveis custou 0,018 (ver seção 4).

**No teste** (20% dos registros, em 121 turmas que o modelo nunca viu, usado uma única vez), o modelo final teve **ROC-AUC de 0,718 e F1-macro de 0,642**, quase igual à validação cruzada. Com o limiar de 0,5, o alerta encontra 61,7% dos alunos que evadem e acerta em 76,7% das vezes que dispara.

O que mais pesa na previsão (SHAP) são as características do curso: duração prevista, carga horária e campus. Depois vêm a renda familiar e a idade de ingresso. Por grupo de curso, o alerta é mais útil nos cursos técnicos (ROC-AUC de 0,76 no teste). Nos superiores o ROC-AUC é alto (0,80), mas quase todos os alunos entram no alerta, porque quase todos evadem na base. O ponto fraco são os cursos FIC, metade dos alunos, onde o alerta encontra menos da metade dos que evadem (ROC-AUC de 0,64), e a pós-graduação, com o pior ROC-AUC (0,54 no teste).

Dois experimentos do notebook 03, feitos com o XGBoost, ajudam a entender o teto do modelo:

- **Sem os registros "Reprovado"**, o ROC-AUC sobe de 0,71 para 0,81. A reprovação, quase toda por frequência em cursos FIC, é o tipo de evasão que o perfil de ingresso menos consegue prever.
- **Limiar:** com 0,3, o alerta encontra 92% dos que evadem, mas marca 85% de todos os alunos. Com 0,7, acerta 87% das vezes, mas deixa de fora dois terços dos que evadem. O limiar de 0,5 equilibra as duas classes.

Detalhes: [`notebooks/03_modelagem.ipynb`](../notebooks/03_modelagem.ipynb) (comparação dos modelos) e [`notebooks/04_modelo_final.ipynb`](../notebooks/04_modelo_final.ipynb) (escolha, análise por grupos e teste).

## 4. Análise ética

### Variáveis sensíveis

Sexo, cor/raça e renda familiar estão na base e têm taxas de evasão diferentes entre os grupos. Usar essas variáveis pode deixar o modelo um pouco melhor, mas também pode fazer ele repetir uma desigualdade que já existe, marcando um grupo inteiro como "de risco" por causa de quem a pessoa é, e não pelo curso que escolheu.

Por isso a decisão não foi tomada no chute. O modelo é treinado com e sem essas três variáveis. Se a versão sem elas perder menos de 0,01 de ROC-AUC, o modelo final fica sem elas. Se perder 0,01 ou mais, ficamos com elas e mostramos o desempenho separado por grupo.

**Resultado:** sem as três variáveis, o ROC-AUC do Random Forest cai de 0,723 para 0,705, uma perda de 0,018. Pela regra, o modelo final fica **com** elas. É uma diferença pequena, do tamanho da variação entre as partes da validação cruzada (desvio de cerca de 0,02), e a seção abaixo mostra o preço dessa escolha.

### Desempenho por grupo

A métrica que mais importa aqui é a **taxa de falsos positivos**: dos alunos que concluíram, quantos o modelo marcou "de risco" sem precisar. É esse erro que pode estigmatizar. Os valores abaixo vêm da validação cruzada por turma, com o modelo final.

| Grupo | Evasão real | Falsos positivos (com as variáveis) | Falsos positivos (sem as variáveis) |
|---|---|---|---|
| Mulheres | 58% | 32% | 34% |
| Homens | 66% | 41% | 40% |
| Branca | 59% | 34% | 37% |
| Parda | 66% | 40% | 33% |
| Preta | 66% | 48% | 47% |
| Renda acima de 3,5 SM | 51% | 19% | 24% |
| Renda até 0,5 SM | 69% | 54% | 46% |

![Falsos positivos por grupo](img/final_justica_falsos_positivos.png)

- **O modelo não erra igual para todos.** Os grupos mais vulneráveis (pretos, pardos, homens e a menor faixa de renda) são os mais marcados "de risco" sem precisar.
- **Parte disso vem da realidade:** esses grupos evadem mais de fato, e um modelo que acerta a taxa de cada grupo acaba marcando mais alunos deles.
- **Tirar as variáveis sensíveis ajuda pouco e de forma desigual.** A diferença de falsos positivos entre as faixas de renda cai de 0,35 para 0,22, e entre os sexos de 0,09 para 0,06. Em cor/raça ela fica igual (0,15), porque o curso, o campus e o turno já carregam boa parte dessa informação. Tirar a variável não tira o viés.
- **No teste**, as diferenças continuam entre os sexos (23% de falsos positivos nas mulheres contra 42% nos homens) e entre brancos e pardos (28% contra 41%). Entre pretos, a taxa cai para 32%, mas o teste tem só cerca de 100 concluintes pretos, então esse número é instável.

**Como isso afeta o uso:** o alerta só é aceitável se servir para **oferecer** apoio, nunca para restringir. Para um aluno marcado sem precisar, o custo é receber uma oferta de ajuda que não vai usar. Se o alerta fosse usado para negar algo, esse mesmo erro recairia de forma desproporcional sobre os grupos que já evadem mais. Um uso real deveria acompanhar essas taxas por grupo ao longo do tempo.

### Risco de estigmatização

Uma probabilidade alta é fácil de virar rótulo: "esse aluno vai desistir". Se professores ou a gestão olharem o estudante desse jeito, o tratamento muda, e isso pode atrapalhar justamente quem mais precisa de apoio. O resultado deve ser visto como um sinal para oferecer ajuda, nunca como um julgamento sobre a pessoa.

### Profecia autorrealizável

Se o alerta for usado para tirar investimento de quem tem risco alto (por exemplo, "não vale a pena gastar com essa turma"), a evasão aumenta e o modelo parece ter acertado. O uso certo é o contrário: o risco alto deve aumentar o apoio. Também por isso o modelo precisaria ser revisto com o tempo, já que as ações tomadas mudam os próprios dados.

### Privacidade e LGPD

Os microdados da PNP são públicos e anonimizados: não têm nome, CPF nem matrícula real, só códigos. Mesmo assim, idade, sexo, cor/raça, renda e curso juntos podem ajudar a identificar alguém numa turma pequena. Por isso o projeto não cruza esses dados com nenhuma outra fonte, e um uso real dentro do IFSC precisaria seguir a LGPD (finalidade definida, acesso restrito e transparência com os estudantes).

## 5. Limitações

- **Faltam as causas mais diretas da evasão.** A base não tem notas, frequência, saúde, trabalho, distância até o campus nem motivação. O modelo só enxerga o perfil de ingresso, então o desempenho tem um teto.
- **"Reprovado" conta como evasão.** É a definição oficial da PNP. Dos 3.234 registros "Reprovado", 3.227 são de cursos FIC, nos quais reprovar quase sempre é reprovar por falta. Mesmo assim, isso mistura dois desfechos diferentes, e por isso existe um experimento sem esses registros.
- **Viés de seleção nos cursos superiores.** O arquivo só traz ciclos com término previsto em 2022. Quem atrasou costuma aparecer como "em curso" e sai da base, o que deixa a evasão de bacharelados e licenciaturas maior do que é de verdade.
- **Só um ano-base.** Os dados vêm de um único arquivo (ano-base 2023, ciclos iniciados entre 2017 e 2022). Mudanças nos cursos, nas políticas de permanência ou os efeitos da pandemia podem fazer o modelo envelhecer rápido.
- **Turmas diferentes, comportamento diferente.** Colegas de turma tendem a ter o mesmo desfecho. A divisão por turma deixa a avaliação mais honesta, mas também mostra que parte da evasão depende de coisas da turma que o modelo não vê.
