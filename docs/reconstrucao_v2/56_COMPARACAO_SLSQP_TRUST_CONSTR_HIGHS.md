# Comparação SLSQP, Trust-Constr e HiGHS sequencial

O corpus contém as três instâncias iniciais de desenvolvimento e as 42 instâncias reservadas para validação da política congelada. A checagem por hash do problema ignora somente o vetor inicial na identificação de duplicatas, conforme a Etapa 02B. Os hashes das capturas completas identificam a execução. Todas as candidatas de cada instância começaram no mesmo vetor, salvo passos internos decididos pelo próprio método. SLSQP e Trust-Constr mantiveram as configurações da Etapa 02A.

Cada método foi aquecido e medido cinco vezes por caso, em ordem rotativa. A avaliação do contexto individual e a serialização ficaram fora do cronômetro de solução. A mediana reportada por método agrega as medianas de cada caso. Uma certificação por caixa pode terminar antes de executar um LP, então seu tempo tem interpretação diferente do tempo de resolução de uma instância viável.

| Método | Viáveis brutos | Viáveis arredondados | Convergências | Viáveis sem convergência | Pareceres positivos / disponíveis | Mediana de solver |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SLSQP | 14 | 12 | 14 | 0 | 0/43 | 0,08908 s |
| Trust-Constr | 14 | 14 | 14 | 0 | 0/37 | 1,57702 s |
| HiGHS-SLP | 14 | 11 | 9 | 5 | 0/43 | 0,18481 s |

Nas 42 instâncias reservadas, os três encontraram 12 vetores brutos viáveis. Após arredondar, foram 11, 12 e 10 para SLSQP, Trust-Constr e SLP. O SLSQP registrou a menor mediana agregada. No NRC definido o SLP teve menor mediana, dominada pelos certificados de caixa. Os tempos foram coletados em duas sessões no mesmo ambiente verificado. Oscilações de carga entre sessões limitam a leitura de diferenças pequenas. Os estratos publicam a mediana dos intervalos interquartis de cada caso.

O SLP encerrou por convergência local em nove casos, por limite de iterações em quatro, por estagnação em um, por certificado de inviabilidade em 13 e por falha de restauração em 18. Os quatro limites e a estagnação conservaram um vetor bruto viável. Os 18 casos de falha de restauração ficaram sem solução viável encontrada. A classificação de inviabilidade do LP e a do problema original são registradas separadamente.

[Resumo por instância](etapa03/experimento/resumo.csv) · [Agregados](etapa03/experimento/agregados.json) · [Estratos e diagnósticos](etapa03/experimento/diagnosticos.json)
