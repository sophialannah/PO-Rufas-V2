# Comparação econômica dinâmica

Na janela de sete dias houve uma candidata HiGHS bruta viável, nenhuma diretamente viável após arredondar e uma recuperada em lactação. O HiGHS registrou 13 falhas de restauração, um certificado de inviabilidade e um limite de iterações com vetor reparável. Os 15 pedidos hipotéticos tinham estoque suficiente. O critério nutricional oficial aprovou zero candidatas. Os conjuntos comparáveis bruto, processado e com estoque têm um par em cada caso, sempre a mesma tentativa. O conjunto sob a política estrita está vazio.

| Lactação, 1 de janeiro | SLSQP | HiGHS |
|---|---:|---:|
| Bruto, USD/animal/dia | 3,38509738775 | 3,45900386591 |
| Arredondado, USD/animal/dia | 3,38509748 | 3,45900372 |
| Reparado, USD/animal/dia | — | 3,45900402 |
| Aplicado nativo ou hipotético reparado, USD/curral/dia, 84 animais | 284,34818832 | 290,55633768 |

O SLSQP foi mais barato no único par elegível com estoque, por 0,07390654 USD/animal/dia, cerca de 2,18%. O custo bruto apresentou a mesma ordenação. A mediana das 15 chamadas foi de 0,0372 s para SLSQP e 0,1607 s para HiGHS, sem inicialização do subprocesso. Candidatas descartadas continuam no CSV para diagnóstico. A compra contabilizada no período, a produção de leite e o crescimento pertencem ao controle nativo. Nenhuma diferença estimada de custo foi tratada como economia realizada. A janela de um dia integra a de sete dias e não foi somada. [CSV](etapa05b/resultados/7d/comparacao.csv) · [Resumo](etapa05b/resultados/7d/resumo.json).
