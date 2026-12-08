# Limiar de TDN e diagnóstico do Trust-Constr

Defina \(D=\sum_i x_i\) em kg MS/animal/dia, \(T=\sum_i x_i t_i/100\) em kg TDN/animal/dia, \(p=100T/D\) em porcentagem, \(t_i\) em % de TDN do ingrediente e \(W\) como peso do curral em kg. Se \(D=0\), o código atribui \(p=0\). `NutritionSupplyCalculator.calculate_nutrient_intake_discount` retorna 1 quando \(p<60\) ou \(T<0.035W^{0.75}\). Nos demais casos calcula:

\[
a=\max\!\left(a_{\min},\ 1-\frac{(0.18p-10.3)}{p}
\left[\frac{T}{0.035(0.96W)^{0.75}}-1\right]\right).
\]

\(a_{\min}=0.60\) é o desconto mínimo adimensional. Em \(p=60\), o termo \(0.18p-10.3=0.5\) não se anula. Quando a segunda guarda está inativa e o termo entre colchetes é positivo, o limite abaixo de 60% é 1 enquanto o próprio valor do ramo em 60% é menor. No NRC automático capturado, o desconto muda de 0,96985909 para 1 ao cruzar a fronteira. Portanto é **descontinuidade de valor** nesse ponto, além do efeito sobre derivadas. Energia NRC e proteína recebem o desconto.

As duas estratégias partiram de \(x_0\) idêntico, com quantidades em kg MS, caixa 0–100 e callbacks em escalas heterogêneas (g, Mcal, kg MS, p.p.). O Trust-Constr empregou diferenças finitas e BFGS nas restrições. Sua condição `xtol` encerrou a chamada com raio próximo de 10⁻⁹ e indicador de otimalidade 0,14556, bem acima de `gtol=1e-8`. O candidato alternativo ficou estritamente viável no bruto e junto ao limiar de TDN, enquanto o SLSQP terminou com DMI máxima, FDN próxima de 45% e proteína inferior próxima de zero. A estreiteza da região e a mudança de ramo são mecanismos observados, não uma prova de mínimos distintos.

**Diagnósticos fora da comparação principal.** Foram cruzados os vetores iniciais SLSQP e Trust-Constr e avaliadas frações fixas \(0,10^{-8},10^{-6},10^{-4},0.01,0.1,0.5,1\) do segmento entre as soluções. O passo de \(10^{-8}\) cruzou o limiar de 60% e reduziu custo com viabilidade externa preservada. Trust-Constr iniciado no SLSQP retornou cerca de 0,359355985 USD/animal/dia, próximo ao SLSQP. A estimativa de derivada de proteína mudou da ordem de 10⁻⁷ g/kg MS em pontos regulares para diferença de ordem 10⁷ g/kg MS entre passos em torno do ponto final alternativo. Isso sustenta cautela ao linearizar nessa vizinhança.

[Experimento anterior e métodos](31_ANALISE_DE_CONVERGENCIA.md) · [Diagnósticos reproduzidos](etapa02b/sensibilidade-tdn.json)
