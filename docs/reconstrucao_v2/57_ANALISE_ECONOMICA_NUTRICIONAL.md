# Análise econômica e nutricional

Compare custos em USD por animal/dia apenas quando os dois métodos satisfazem caixa e callbacks pela mesma margem externa. A comparação é repetida entre dietas arredondadas, com novo filtro de viabilidade. Uma diferença até 10⁻⁶ USD/animal/dia conta como equivalência. A convergência e o parecer nutricional são apresentados separadamente.

Na referência NRC automática, o SLP bruto custa 0,367697463989, ou cerca de 0,008351719 a mais que SLSQP e 0,571103038 a menos que Trust-Constr. O SLP e o SLSQP perdem a viabilidade após arredondar. O custo arredondado desse par fica inelegível para comparação pelo protocolo. Entre os casos de desenvolvimento, o NASEM oferece um exemplo de custo SLP equivalente a SLSQP com ambos os vetores viáveis após arredondar. No NRC com Ca certificado, os custos apresentados pertencem a vetores inviáveis.

| Comparação | Representação | Pares elegíveis | SLP menor | Referência menor | Equivalentes | Excluídos |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| SLP / SLSQP | Bruta | 14 | 8 | 4 | 2 | 31, ambos inviáveis |
| SLP / SLSQP | Arredondada | 11 | 7 | 2 | 2 | 33 ambos inviáveis e 1 só SLP inviável |
| SLP / Trust-Constr | Bruta | 14 | 11 | 3 | 0 | 31, ambos inviáveis |
| SLP / Trust-Constr | Arredondada | 11 | 9 | 2 | 0 | 31 ambos inviáveis e 3 só SLP inviável |

Entre as 42 reservadas, a maior redução bruta do SLP frente ao SLSQP foi 0,000767162 USD/dia, no curral 2 de 01/05. A maior piora foi 0,709378128 USD/dia, no curral 2 de 01/01. Nesse segundo caso o SLP permaneceu no ramo de desconto ativo nas últimas iterações e alternou passos aceitos e rejeitados por inviabilidade. Terminou ao consumir o orçamento, com custo 0,813764793465 ante 0,104386665864 do SLSQP. A série documenta o comportamento do algoritmo local, sem provar a existência de mínimos distintos.

A oferta individual é calculada nos animais capturados e agregada para produzir a decisão oficial do curral. As capturas não contêm requisitos individuais suficientes para reproduzir uma suposta aprovação oficial individual, e o código nativo decide pelo parecer agregado. A divergência de gordura continua presente no avaliador oficial e seu critério foi preservado. Um preço menor no modelo matemático não permite inferir que o RuFaS aceitaria operacionalmente a dieta.

Os três métodos tiveram zero aprovações entre os resultados finais com parecer disponível. Entre as 716 candidatas SLP com parecer no traço representativo, houve zero aprovações. Os demais pareceres ficaram indisponíveis por ausência de contexto de aplicação ou por vetor não físico.

[Exclusões por viabilidade e diferenças pareadas](etapa03/experimento/agregados.json) · [Dados individuais do ensaio](etapa03/experimento/resumo.csv)
