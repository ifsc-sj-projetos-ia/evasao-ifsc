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

_Em construção._

## 4. Análise ética

### Variáveis sensíveis

Sexo, cor/raça e renda familiar estão na base e têm taxas de evasão diferentes entre os grupos. Usar essas variáveis pode deixar o modelo um pouco melhor, mas também pode fazer ele repetir uma desigualdade que já existe, marcando um grupo inteiro como "de risco" por causa de quem a pessoa é, e não pelo curso que escolheu.

Por isso a decisão não foi tomada no chute. O modelo é treinado com e sem essas três variáveis. Se a versão sem elas perder menos de 0,01 de ROC-AUC, o modelo final fica sem elas. Se perder 0,01 ou mais, ficamos com elas e mostramos o desempenho separado por grupo.

### Desempenho por grupo

_Em construção._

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
