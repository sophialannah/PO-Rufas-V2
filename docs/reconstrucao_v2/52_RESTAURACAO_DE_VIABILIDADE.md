# Restauração de viabilidade

Enquanto o ponto não satisfaz a validação externa, adicionamos uma folga \(t_j\ge0\) à linha \(g_j\) normalizada no LP e minimizamos \(\sum_j t_j\). Uma igualdade elástica vira duas desigualdades com a mesma folga. A caixa e o raio continuam rígidos. As escalas por linha são 10 kg MS, 1000 g, 50 Mcal e 10 p.p. Para uma razão multiplicada por DMI, a linha é escalada também pela DMI corrente. O valor da folga é adimensional e não representa ingrediente.

A medida real é a soma de violações, cada uma dividida por sua escala em unidade original. Restauração pode aceitar custo maior se reduzir essa medida. Aceitamos também o ingresso na região viável. As folgas usadas pelo LP não participam do julgamento final. O melhor vetor retido precisa satisfazer todos os callbacks e a caixa pela margem comum.

Para as linhas afins, maximizamos o resíduo em toda a caixa escolhendo o limite superior quando o coeficiente é positivo e o inferior quando é negativo. Se até o máximo ficar abaixo do limite tolerado, temos certificado de inviabilidade. Para igualdade, o intervalo de alcance também pode excluir zero. A prova evita chamadas LP desnecessárias. Subproblema inviável, raio esgotado na fase elástica e orçamento expirado aparecem em campos próprios e não provam inviabilidade global.
