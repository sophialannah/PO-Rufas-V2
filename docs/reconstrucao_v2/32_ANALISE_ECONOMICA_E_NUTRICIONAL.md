# Análise econômica e nutricional

| Par viável no bruto | Trust-Constr − SLSQP (USD/animal/dia) | Diferença relativa | Maior diferença de uma variável |
| --- | ---: | ---: | ---: |
| NRC automático | +0,579454756635 | +161,25% | 18,73913 kg MS |
| NASEM | +0,000254437902 | +0,00765% | 0,00050258 kg MS |

As duas diferenças excedem a margem de equivalência econômica pré-registrada de 10⁻⁶ USD/animal/dia. O NRC com dieta definida é inviável por construção e fica fora da comparação de custos. Os valores reportados daquele caso são custos dos vetores retornados.

No NRC automático, o Trust-Constr elevou o ingrediente 44 em cerca de 0,87144 kg MS e esta parcela sozinha aumentou o custo em 0,43572 USD. Também reduziu o ingrediente 110 em 18,73913 kg MS e aumentou o 104 em 12,94711 kg MS. O custo total é a soma dessas diferenças ponderadas pelos preços congelados. No NASEM, a maior alteração foi também no ingrediente 44, cerca de +0,00050258 kg MS, que responde por +0,00025129 USD antes de somar as outras parcelas.

No NRC automático, arredondar a dieta SLSQP a seis casas excede a DMI máxima em 1,02039443×10⁻⁶ kg MS, marginalmente acima da margem pré-registrada. A dieta Trust-Constr preserva viabilidade após arredondar nesse cenário. No NASEM, as duas dietas preservam a viabilidade numérica após arredondar. Os seis candidatos receberam parecer nutricional representativo falso. Entre os mecanismos observados estão o avaliador tratar a margem positiva de gordura como campo que deve ser zero e o NASEM produzir oferta agregada de energia com energia de manutenção e crescimento nulas no cálculo de oferta usado pelo avaliador. Esses critérios foram preservados. Portanto o custo bruto favorável ao SLSQP responde à pergunta de instância matemática, enquanto a dieta aplicada em rebanho requer outra validação.

[Diferenças por ingrediente](etapa02a/diferencas.csv) · [Diferenças de resíduos](etapa02a/residuos-delta.csv) · [Ofertas e exigências](etapa02a/nutrientes.csv)
