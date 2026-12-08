# Análise de convergência e sensibilidade

## NRC automático

Trust-Constr encerrou por `xtol`, com raio de aproximadamente 10⁻⁹, violação nula e otimalidade do SciPy de 0,14556. A condição de gradiente `gtol=1e-8` ficou longe de ser satisfeita. O ponto obteve sucesso computacional do SciPy, mas a estacionariedade fica sem confirmação.

O TDN ponderado no ponto final foi 60,00000000002847%, com desconto 0,96985909. Um passo de 10⁻⁸ da distância para o ponto SLSQP reduziu o TDN para 59,99999998518698% e mudou o desconto para 1. O custo caiu e o vetor continuou viável pela auditoria. Isso é evidência contra interpretar o ponto Trust-Constr padrão como um mínimo local confirmado. A diferença entre duas estimativas de derivada da restrição de proteína foi da ordem de 2,23×10⁷ g/kg MS nesse ponto, frente a cerca de 1,9×10⁻⁷ g/kg MS no vetor inicial. A regressão de escala e o salto do desconto fornecem um mecanismo concreto para a dificuldade do modelo local. A evidência não prova que o ponto SLSQP é um ótimo global.

## NRC com dieta definida

O Ca absorvível é afim e seus coeficientes são não negativos. Portanto seu máximo na caixa é o valor no vetor de todos os limites superiores. O callback de Ca nesse vetor é **−18,7119638669282 g**, provando a inviabilidade da instância. SLSQP termina em status 8. Trust-Constr termina em status 4 com violação de caixa e Ca. O SciPy alternou para fatoração SVD após detectar Jacobiana singular e reportou uma atualização BFGS com diferença de gradiente nula. A estimativa limitada de derivadas no vetor final alternativo ficou indisponível por estar fora da caixa. O diagnóstico registrou essa condição sem modificar a candidata.

## NASEM

Trust-Constr encerrou por `gtol` com otimalidade de 3,41×10⁻⁹, violação nula e parâmetro de barreira 3,2×10⁻⁵. O resíduo energético bruto foi cerca de 1,07×10⁻⁴ Mcal, ante −7,68×10⁻¹¹ no SLSQP. O vetor alternativo está ligeiramente mais afastado da fronteira energética. A diferença máxima entre estimativas da derivada de proteína no final alternativo foi cerca de 2,0×10⁻⁷ g/kg MS. Isso é evidência numérica local em um ponto específico. O parâmetro de barreira não nulo e os custos diferentes não demonstram a existência de mínimos distintos.

## Pontos iniciais trocados · Diagnóstico separado

| Instância | SLSQP iniciado no Trust-Constr | Trust-Constr iniciado no SLSQP |
| --- | --- | --- |
| NRC automático | 0,359345745324. Status 0 e viável. | 0,359355985059. Status 1 e viável. |
| NRC com dieta definida | 3,988867187013. Status 8 e inviável. | 4,203848077809. Status 4 e inviável. |
| NASEM | 3,326863172167. Status 0 e viável. | 3,327081402841. Status 1 e viável. |

A troca de ponto inicial aproxima o Trust-Constr do custo SLSQP no NRC automático. O resultado sustenta sensibilidade à trajetória perto do limiar, sem afirmar múltiplos ótimos nem ajustar o ensaio principal. [Diagnósticos e mensagens completas](etapa02a/resultados.json)
