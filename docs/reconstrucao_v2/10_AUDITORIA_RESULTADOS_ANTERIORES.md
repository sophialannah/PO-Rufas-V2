# Auditoria dos resultados anteriores

A tabela `evidencias/correcao_dinamica/comparacao_anual.csv` registra 365 dias, 10 vacas inicialmente, semente 42 e 9.173 animal-dias. A versão declarada é `5bb6775a4797f7c445bcfa025c3121aa2fb3bc96`. Os hashes em `hashes_implementacao.json` identificam a implementação usada no experimento. O hash do commit sozinho não comprova identidade do diretório de trabalho na data da execução.

| Indicador | SLSQP com MTL | HiGHS exclusivo |
| --- | ---: | ---: |
| Custo estimado da dieta (UM) | 2.319,34875854 | 2.316,45106770 |
| Despesa de compra (UM) | 2.323,21061538 | 2.320,31250669 |
| Leite (kg) | 140.223,666523 | 140.223,666523 |
| Curral-dias adultos aprovados | 362 de 998 | 998 de 998 |
| Chamadas registradas | 1.002 | 1.002 |

A redução de custo estimado é 2,89769084 UM ou 0,12493554%. O custo de consumo valorado a preços de compra e a despesa de aquisição são indicadores distintos. As evidências acadêmicas reportam estados biológicos iguais nesse protocolo. O leite igual é uma observação do cenário controlado.

A auditoria nutricional classifica 636 curral-dias SLSQP como reprovados, com 751 ocorrências de violação porque uma dieta pode infringir mais de um critério. DMI responde por 358 ocorrências, P por 305, FDN por 59, proteína por 26, Ca por 2 e energia total por 1. A fonte aplica um limiar diagnóstico de 0,001 na unidade de cada campo para descrever esses desvios. O indicador estrito e o sucesso numérico do solver medem coisas diferentes. O HiGHS conservou 43 candidatas viáveis sem convergência, 38 em close-up e 5 em lactação. O README histórico atribui 42 à estagnação e uma ao limite de iterações. A publicação acadêmica registra 998 curral-dias adultos avaliados e 1.002 chamadas. O significado das quatro chamadas excedentes deve ser confirmado pelo cruzamento de logs de tentativa e registros efetivos.

A comparação controlada impôs Ca total ≤1,5% e P total ≤0,7% MS aos dois métodos. Esses tetos adicionais modificam o problema nativo. Também houve intervenção compartilhada no estoque e uso de uma reserva de arredondamento na abordagem sequencial. O replay do primeiro dia registra uma inicialização do suplemento 231 em 9,8361876887 kg MS e uma região local de 5 kg MS que impunha um piso transitório de 4,8361876887. Isso explica a anomalia histórica do primeiro LP, que custou 26,5926553519 UM/animal/dia nesse curral. O SLSQP nativo e o HiGHS aprimorado custaram, respectivamente, 0,3453396277 e 0,3453402669 no replay. Esse caso ilustra que custo menor ao longo do ano e custo estático para a mesma instância respondem a perguntas diferentes.

O LP histórico em matéria natural exige multiplicar pela fração seca ao aplicar coeficientes e preços expressos por kg MS. As equações, limites e critérios de avaliação, além da estratégia de inicialização, precisam coincidir para atribuir diferenças ao método de solução. Custos estáticos em `evidencias/comparacao/resultados.json` também podem refletir formulações diferentes. Cada comparação deve usar o mesmo vetor de ingredientes, a mesma conversão de MS e as restrições nativas antes e depois de arredondar.

`evidencias/anual/confirmacao/resumo.csv` registra outra rodada, em que a estratégia híbrida custou 2.529,21882951 UM e o SLSQP 2.319,21917113 UM, para o mesmo leite. Preserve o vínculo entre cada resultado e o respectivo protocolo. Esta etapa conferiu as evidências existentes e recalculou a diferença percentual, sem executar uma nova comparação anual.

## Comparação estática A/B

Em `evidencias/comparacao/resumo.csv`, os métodos A usam o mesmo LP em matéria natural. Para os animais 98605 e 93785, ambos deram respectivamente 35,34162112 e 35,24799232 por dia no preço do cenário. O SLSQP nativo B, em kg MS, retornou 32,78012211 e 33,39456233 na tabela corrente. As duas candidatas B foram marcadas como viáveis na coluna de verificação do ensaio, mas reprovadas na coluna de parecer estrito. O README preserva outra agregação das cinco repetições, com uma aprovação B para 93785 na rodada arquivada.

O A_SLSQP usou ponto médio dos limites, Jacobiana analítica, `ftol=1e-9` e `maxiter=1000`. O B usou a chamada nativa, seus limites ajustados ao estoque e as opções padrão. O contraste A_HiGHS/A_SLSQP verifica concordância no LP. O contraste entre A e B envolve mudança de formulação, ponto inicial, tolerância e domínio dos coeficientes. Esses resultados estáticos pertencem ao cenário demonstrativo de quatro ingredientes. O cenário parcialmente comercial usa cotação só para o milho e é um conjunto de evidências separado. O README estático registra explicitamente o estado `dirty=true`, e a comparação por hashes é a forma de identificar os arquivos usados.
