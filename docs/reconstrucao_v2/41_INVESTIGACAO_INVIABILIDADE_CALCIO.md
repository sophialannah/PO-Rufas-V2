# Certificado de inviabilidade por cálcio

Nesta instância NRC com dieta definida, a exigência de Ca absorvível é 72,09716098275173 g/animal/dia. Para cada ingrediente \(i\), \(x_i\) é massa seca em kg/animal/dia, \(a_i\) é a fração de absorção e \(q_i\) é o percentual de Ca na MS. O callback `calcium_constraint` chama `NutritionSupplyCalculator.calculate_calcium_supply`. A oferta é \(\sum_i(10a_iq_i)x_i\) g/animal/dia. As frações de absorção são fixas por classe e todos os coeficientes desta instância são não negativos. Logo para todo \(x_i\le u_i\), a oferta é limitada por \(\sum_i(10a_iq_i)u_i\). Essa prova usa a monotonicidade de cada contribuição e não depende de satisfazer simultaneamente DMI ou energia no canto superior.

| ID | Máx. kg MS | Ca % MS | Fração absorvida | Contribuição máxima em g |
| --- | ---: | ---: | ---: | ---: |
| 23 | 0,356334 | 0,30 | 0,60 | 0,641401 |
| 44 | 7,372256 | 0,04 | 0,60 | 1,769341 |
| 50 | 18,033376 | 0,29 | 0,30 | 15,689037 |
| 104 | 0,178167 | 1,14 | 0,30 | 0,609331 |
| 110 | 8,499041 | 1,36 | 0,30 | 34,676087 |

A oferta máxima na caixa é **53,38519711582352 g**, ou **18,7119638669282 g abaixo** do requisito. A DMI no canto superior é 34,43917346296541 kg MS, com folga de 6,261667902357338 kg MS até o teto original de 40,70084136532275 kg MS. Energia, proteína e demais restrições só podem restringir os vetores já considerados. O certificado não requer simplificar essas funções nem adicionar tetos minerais. As duas falhas do solver são coerentes com a prova. O RuFaS do cenário permite a dieta declarada como fallback quando o algoritmo encerra sem sucesso, e a aplicação dessa dieta também não prova satisfação das restrições.

[Coeficientes, teto de DMI e resíduos](etapa02b/calcio-certificado.json) · [Captura da trajetória NRC](etapa02b/cenarios/nrc/captura/telemetria.json)
