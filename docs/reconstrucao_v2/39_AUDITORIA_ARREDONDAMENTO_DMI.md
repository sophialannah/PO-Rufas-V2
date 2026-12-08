# Arredondamento da dieta NRC automática

Curral 3, 1º de janeiro de 2013, 76 animais na aplicação. O replay SLSQP retornou o mesmo vetor bruto da captura. A dieta construída pela função oficial coincidiu exatamente com o mapa escolhido e com o mapa recebido no ponto de aplicação individual.

| ID | Vetor bruto (kg MS) | Construída, selecionada e aplicada (kg MS) |
| --- | ---: | ---: |
| 23 | 0,2552795058626534 | 0,255280 |
| 44 | 7,407880179419405×10⁻¹³ | 0 |
| 50 | 6,566493652883376 | 6,566494 |
| 104 | 6,974224036255887×10⁻¹³ | 0 |
| 110 | 26,81528582085755 | 26,815286 |

| Indicador por animal/dia | Bruto nas médias | Aplicado, oferta média dos 76 animais |
| --- | ---: | ---: |
| Custo (USD) | 0,35934574532405195 | 0,3593458 |
| DMI (kg MS) | 33,637058979605015 | 33,63706000000001 |
| Energia metabolizável (Mcal) | 76,638180562 | 76,638183465 |
| Proteína metabolizável (g) | 2.843,456938 | 2.845,165691 |
| Cálcio absorvível (g) | 115,578719 | 115,578721 |
| Fósforo absorvível (g) | 70,688461 | 70,688463 |
| FDN (kg MS) | 15,136676541 | 15,136676806 |
| Gordura (kg MS) | 0,757161983 | 0,757162002 |

O teto DMI original é **33,63705897960557 kg MS/animal/dia**. O resíduo de `DMI_constraint_upper` no bruto foi +5,54×10⁻¹³ kg MS. Ao somar as quantidades arredondadas, a DMI chega a 33,63706 kg MS e o resíduo vira **−1,020394428508098×10⁻⁶ kg MS**. A violação equivale a cerca de **1,02 mg de MS por animal por dia**, ou **3,03×10⁻⁸** do limite. As três quantidades positivas relevantes arredondaram para cima. Como o vetor bruto estava praticamente no teto, a soma dos erros ultrapassou a margem externa de 10⁻⁶ kg MS em cerca de 2,04×10⁻⁸ kg MS.

O SLSQP oficial usa `ftol=1e-6` na versão instalada como critério do algoritmo, e o callback original devolve a folga sem ajustar a tolerância. O diagnóstico nativo de falha julga o sinal do resíduo. Não há verificação adicional de DMI do solver depois do arredondamento na seleção. O avaliador nutricional posterior tem sua própria regra de banda. É uma violação numérica do protocolo, sem evidência de deficiência biológica material nesta magnitude. O custo muda cerca de +5,47×10⁻⁸ USD/animal/dia. [Vetores, ofertas, parecer e todos os resíduos](etapa02b/referencia-aplicada.json)

O CSV científico registra as mesmas cinco quantidades e DMI de 33,63706000000001 no relatório da ração. A população diária do curral 3 é 77, enquanto a aplicação capturada tinha 76. A comparação por animal/dia mantém os denominadores coerentes. [Saída científica](etapa02b/cenarios/nrc-automatico/captura/saida.csv)
