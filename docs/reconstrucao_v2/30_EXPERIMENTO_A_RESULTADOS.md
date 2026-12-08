# Experimento A · Resultados

Cada método recebeu o mesmo vetor inicial e modelo em cada instância. Houve um aquecimento por método, seguido de cinco medições com ordem alternada. As cinco repetições de cada combinação retornaram o mesmo custo. Os valores apresentados na tabela estão arredondados apenas para leitura. [Resumo completo](etapa02a/resumo.csv) · [Cada repetição](etapa02a/repeticoes.csv) · [Resultados, opções e hashes](etapa02a/resultados.json)

| Instância | Categoria/padrão | Método | USD/animal/dia bruto | Viável a 10⁻⁶ | Viável após 6 casas | Parecer nutricional bruto¹ | Status | Iter. | Mediana solver (s) | IQR solver (s) |
| --- | --- | --- | ---: | --- | --- | --- | --- | ---: | ---: | ---: |
| NRC automático | lactante / NRC | SLSQP | 0,359345745324 | Sim | Não | Falso | 0 · sucesso | 25 | 0,102619 | 0,00218 |
| NRC automático | lactante / NRC | Trust-Constr | 0,938800501959 | Sim | Sim | Falso | 2 · raio | 167 | 0,446293 | 0,01408 |
| NRC com dieta definida | lactante / NRC | SLSQP | 3,988867187013 | Não | Não | Falso | 8 · falha | 18 | 0,083118 | 0,00256 |
| NRC com dieta definida | lactante / NRC | Trust-Constr | 4,203848078824 | Não | Não | Falso | 4 · falha | 374 | 0,922135 | 0,00853 |
| NASEM | lactante / NASEM | SLSQP | 3,326863172046 | Sim | Sim | Falso | 0 · sucesso | 5 | 0,020188 | 0,00018 |
| NASEM | lactante / NASEM | Trust-Constr | 3,327117609948 | Sim | Sim | Falso | 1 · gradiente | 33 | 0,103241 | 0,00179 |

¹ Avaliador nativo aplicado com suprimento representativo nas médias congeladas do curral. Confira [a distinção entre parecer e viabilidade](29_VALIDACAO_INDEPENDENTE.md).

No bruto, o SLSQP NRC automático teve violação máxima de 9,23×10⁻¹¹ g de proteína. No NASEM, teve 7,68×10⁻¹¹ Mcal na energia. Ambos passam na margem pré-registrada. O Trust-Constr retornou vetores estritamente viáveis nesses dois casos. No NRC com dieta definida, o SLSQP registrou até 18,71 g de violação e o Trust-Constr chegou a 2,29 kg MS de violação de caixa e 0,56 g de violação mineral. Um agregado que trate gramas e kg MS como se fossem comparáveis perde essa distinção.

O SLSQP teve menor mediana de solver nas três instâncias neste ambiente. As razões Trust-Constr/SLSQP foram cerca de 4,35, 11,09 e 5,11. O ensaio não permite inferir desempenho universal. A separação de preparação, solver e validação, seus intervalos observados e medianas está nos arquivos estruturados. [Resíduos e folgas](etapa02a/restricoes.csv) · [Parcelas dos ingredientes](etapa02a/ingredientes.csv)
