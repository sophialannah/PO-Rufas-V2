# Linearidade das restrições

As classificações se referem à decisão \(x\) de uma tentativa fixa. Um requisito pode depender não linearmente do peso, por exemplo, e ainda entrar como constante em uma restrição afim em \(x\).

| Bloco | Classificação em x | Condição ou justificativa |
| --- | --- | --- |
| Caixa \(l_i\le x_i\le u_i\) e DMI inferior/superior | Afim | Limites e exigências são fixados antes da chamada. |
| Ca e P absorvíveis | Afim | Teores e coeficientes de absorção são constantes. O máximo de exigências de P usa dois parâmetros constantes. |
| FDN inferior/superior, FDN de forragem e gordura | Equivalente a afim no domínio \(D>0\) | Multiplicação pelo denominador positivo preserva a desigualdade. |
| Proteína inferior e superior, ambos os padrões | Não linear, geralmente aproximável localmente | Taxa de passagem depende do consumo e da fração de concentrado. Degradabilidade usa uma razão. Desconto e mínimo entre proteínas microbianas introduzem ramos. |
| NRC manutenção/atividade, crescimento e lactação/gestação | Não linear em geral | A densidade energética inclui desconto dependente da composição e do consumo. Polinômios de ME e produtos por \(x_i\) convertem a densidade em oferta. Num domínio com desconto fixo, essas ofertas tornam-se afins. |
| NRC energia total em lactantes | Não linear e com disjunção | \(\max(E_m,E_g,E_l)\ge R\) equivale à união de três conjuntos, um para cada oferta que atinja \(R\). Mesmo se todas as ofertas forem afins, essa união não é, em geral, um poliedro convexo. |
| NASEM energia líquida | Quadrática em geral, em uma tentativa fixa | As densidades de digestibilidade são afins em \(D\) e amido agregado. Os tipos e atributos dos ingredientes são constantes. Multiplicar densidade por \(x_i\) forma termos quadráticos. |

Se \(D=\sum_i x_i>0\), as quatro linhas equivalentes são:

\[
\sum_i (NDF_i-25)x_i\ge0,\quad
\sum_i (45-NDF_i)x_i\ge0,\quad
\sum_i (\mathbf{1}_{i\in F}NDF_i-15)x_i\ge0,\quad
\sum_i (7-EE_i)x_i\ge0 .
\]

Em \(D=0\), essas somas lineares aceitariam o vetor nulo. Os callbacks originais o rejeitam com −1. Em uma instância com piso de DMI estritamente positivo a equivalência é válida em toda a caixa admissível após aplicar o piso. Os resíduos lineares têm escala \(D\) vezes maior que os percentuais. Para diagnosticar tolerância numérica, converta de volta ao residual original.

Em NRC, a função de desconto é analítica no interior de cada ramo regular. O piso por máximo pode criar quina, e a passagem dos limiares de TDN pode mudar o valor de forma descontínua, pois o ramo de desconto não precisa coincidir com 1 na fronteira. O máximo de energia pode perder diferenciabilidade em empates. Dentro do seu domínio físico regular, o mínimo microbiano é contínuo se as duas funções de entrada forem contínuas, mas pode ter quina quando elas cruzam. O ramo de passagem exige atenção adicional quando \(k_i+Kd_i\) se aproxima de zero. Derivadas locais exigem checar essas condições.

Para NASEM, escreva \(E(x)=a^\top x+(b^\top x)(\mathbf{1}^\top x)+(d^\top x)(s^\top x)+e\), com \(s\) identificando o amido por kg MS. O Hessiano simétrico é \(b\mathbf{1}^\top+\mathbf{1}b^\top+ds^\top+sd^\top\). A condição que tornaria \(E(x)\ge R\) um conjunto convexo é, por exemplo, concavidade de \(E\) no domínio relevante. Ela precisa ser verificada com os coeficientes e a região da instância. A estrutura não dá sinal universal ao Hessiano. Fixar DMI e amido com igualdades já presentes tornaria a oferta afim, caso as duas quantidades fossem de fato fixadas. Introduzir tais igualdades para facilitar a resolução altera a instância.

Um LP que retira restrições não lineares fornece limite inferior ao custo mínimo se conservar as demais linhas exatamente, tiver ótimo finito e a instância original for viável. Um candidato viável nas equações originais fornece limite superior ao mínimo. A função linearizada local não é em geral nem majorante nem minorante global. Uma região pequena e verificações tanto do vetor bruto quanto do arredondado são necessárias para aceitar passos. Para a fase inicial, compare SLSQP nativo com outro método de programação não linear em instâncias congeladas e bem escaladas. HiGHS é justificável para relaxações, subproblemas de PL sequencial ou instâncias com redução exata demonstrada. Nenhuma dessas justificativas implica garantia automática de ótimo global.
