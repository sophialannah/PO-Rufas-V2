# Modelo matemático para Pesquisa Operacional

Seja \(I\) o conjunto de ingredientes do curral e \(J\) o conjunto de callbacks do padrão e grupo. Escolhem-se \(x_i\) kg MS/animal/dia, com \(l_i\le x_i\le u_i\). Cada preço \(c_i\) está em USD/kg MS. Resolva:

\[
\min \sum_{i\in I} c_i x_i
\qquad \text{sujeito a}\qquad l_i\le x_i\le u_i,\quad g_j(x)\ge0\quad(j\in J).
\]

Com \(D=\sum_i x_i\), as desigualdades comuns são DMI superior e inferior, proteína metabolizável corrente e teto baseado na exigência inicial, pisos de Ca e P absorvíveis, FDN total entre 25% e 45%, piso de 15% de FDN da forragem e teto de 7% de gordura. O NRC acrescenta manutenção/atividade e crescimento em currais adultos, e também lactação/gestação e energia total em lactantes. O NASEM usa a mesma linha de energia líquida total para ambos os grupos. A função de oferta proteica depende da mistura, e as equações energéticas dependem do consumo e da composição. O SLSQP parte de \(x_0\) e pode encontrar uma solução local. O relatório de status e a viabilidade devem ser examinados juntos. [Equações exatas e fontes](07_MODELO_MATEMATICO_ORIGINAL.md) · [Catálogo das restrições](09_RESTRICOES_NUTRICIONAIS.md)

## Exemplo reduzido e resolvido à mão

Os números a seguir são didáticos. O exemplo mantém custo, DMI, fibra, gordura e minerais para mostrar a álgebra. A instância real inclui energia e proteína exatamente como no código.

| Ingrediente | Custo USD/kg MS | FDN % | Gordura % | Ca % | P % |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forragem F | 0,20 | 50 | 3 | 0,50 | 0,30 |
| Concentrado C | 0,40 | 20 | 5 | 1,00 | 0,40 |

Fixe \(D=15\), caixa de 0 a 15 kg, requisitos absorvíveis de 40 g de Ca e 30 g de P. Substituindo \(x_C=15-x_F\), o custo é \(6-0.20x_F\). Para minimizá-lo, maximize \(x_F\) dentro das linhas.

1. A FDN total é \(20+2x_F\) em pontos percentuais. O intervalo admite \(2.5\le x_F\le12.5\). A FDN da forragem exige \(50x_F/15\ge15\), isto é, \(x_F\ge4.5\).
2. Ca absorvível é \(1.5x_F+6x_C\) g. O piso exige \(90-4.5x_F\ge40\), isto é, \(x_F\le100/9\). Esse limite é mais forte que o da FDN.
3. P absorvível é \(1.92x_F+2.8x_C\) g. No máximo de forragem permitido pelo Ca, isso dá aproximadamente 32,22 g. A gordura fica aproximadamente em 3,52%. As duas linhas são satisfeitas.
4. O melhor ponto do problema reduzido é \(x_F=100/9\), \(x_C=35/9\), com custo \(34/9\approx3.77778\) USD/animal/dia. Sua FDN total é 42,22% e a parcela vinda da forragem é 37,04%. A DMI soma 15 kg e o Ca atinge 40 g exatamente.

No RuFaS, esse vetor precisaria ainda satisfazer energia, proteína e a caixa da instância real. Uma metodologia defensável resolve o modelo original ou demonstra a equivalência das transformações empregadas. Para testar esse procedimento em valores reais, execute o [replay de lactação](19_INSTANCIA_MATEMATICA_REPRODUZIVEL.md).
