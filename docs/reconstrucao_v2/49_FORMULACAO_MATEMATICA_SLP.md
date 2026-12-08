# Formulação matemática SLP

Seja \(I\) a lista de ingredientes na ordem congelada. Escolhemos \(x_i\) em kg MS/animal/dia, com preço \(c_i\) em USD/kg MS e caixa \(l_i\le x_i\le u_i\). O problema é minimizar \(c^\top x\) sujeito aos resíduos originais \(g_j(x)\ge0\). Uma igualdade, se ativa, tem \(g_j(x)=0\). As 45 instâncias reais contêm desigualdades.

No iterado \(x^k\) escolhemos \(d_i=s_i z_i\). \(s_i=\min(\max(1,|x_i^0|),\max(1,u_i-l_i))\) é uma escala em kg MS e \(z_i\) é adimensional. Para raio \(\Delta_k\), \(z_i\) fica entre \(\max(-\Delta_k,(l_i-x_i^k)/s_i)\) e \(\min(\Delta_k,(u_i-x_i^k)/s_i)\). O custo do LP é \(\sum_i c_i s_i z_i\), pois \(c^\top x^k\) é constante.

Se \(b_j\) é a folga no ponto e \(a_{ji}\) é a derivada ou o coeficiente afim, a linha é \(b_j+\sum_i a_{ji}s_i z_i\ge0\). Dividimos a linha por uma escala positiva \(\sigma_j\). Para o HiGHS, \(A_{ub,j}=-a_j\,\mathrm{diag}(s)/\sigma_j\) e \(b_{ub,j}=b_j/\sigma_j\). Para igualdade, \(A_{eq,j}=a_j\,\mathrm{diag}(s)/\sigma_j\) e \(b_{eq,j}=-b_j/\sigma_j\). Restrições percentuais entram na forma multiplicada descrita no documento 50.

Na fase de custo a caixa e todas as linhas do LP são rígidas. Na restauração há variáveis auxiliares separadas. Qualquer ponto proposto passa novamente pelos callbacks científicos, antes e depois do arredondamento oficial. [Restauração](52_RESTAURACAO_DE_VIABILIDADE.md) · [Transformações](50_RESTRICOES_E_LINEARIZACOES.md)
