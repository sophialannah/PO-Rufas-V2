# Especificação para programação linear sequencial

O problema original é \(\min c^\top x\) com \(x_i\) em kg MS/animal/dia, \(c_i\) em USD/kg MS e caixa \(l\le x\le u\). Os callbacks afins incluem DMI inferior/superior e Ca/P absorvíveis. A FDN total entre 25% e 45%, FDN de forragem ≥15% e gordura ≤7% podem ser escritas como linhas afins exatamente no domínio \(D=\mathbf1^\top x>0\). Exemplo, FDN ≥25% vira \(\sum_i(NDF_i-25)x_i\ge0\). \(NDF_i\) é o teor percentual de FDN do ingrediente. DMI positiva deve decorrer das restrições originais aplicáveis. Não se deve aceitar o vetor nulo por multiplicação indevida de uma razão.

Energia e proteína gerais mantêm os callbacks originais. Nas regiões regulares, denote por \(g_j(x)\) a folga original de uma linha não linear, \(x_k\) o ponto atual, \(d\) o passo em kg MS e \(J_j(x_k)\) sua derivada local. Um possível subproblema é:

\[
\min_d c^\top(x_k+d),\qquad
l-x_k\le d\le u-x_k,\quad |d_i|\le\Delta_i,\quad
g^{\mathrm{afim}}(x_k+d)\ge0,\quad
g_j(x_k)+J_j(x_k)d\ge0.
\]

\(\Delta_i\) é um raio em kg MS por componente. A parte afim inclui as reformulações percentuais válidas. Se \(g_j\) for não diferenciável ou descontínua, a expansão de Taylor pode falhar. O limiar \(p=60\) corresponde à fronteira afim \(\sum_i(t_i-60)x_i=0\) para \(D>0\). Também é preciso monitorar o limiar de massa de TDN, o piso do desconto, os mínimos/máximos das ofertas e denominadores. Pode-se manter um passo dentro do regime conhecido ou avaliar uma candidata do outro ramo diretamente com o código oficial e construir novo modelo local. Nenhum desses recortes vira restrição global adicional do modelo.

**Inicialização e restauração.** Antes de iterar, use certificados afins quando disponíveis. Se a instância não for comprovadamente inviável, teste uma solução nativa existente via avaliador bruto e arredondado. Um LP de restauração pode introduzir folgas \(s_j\ge0\) nas linhas linearizadas e minimizar \(\sum_j s_j/\sigma_j\), com \(\sigma_j\) uma escala positiva na unidade de cada resíduo. As folgas são auxiliares do subproblema. Uma saída com folga ou violação nos callbacks oficiais ainda é inelegível como nova dieta válida.

**Aceitação e parada.** Recalcule limites, objetivo e todos os resíduos originais da candidata. Use a mesma margem externa por unidade para os dois métodos, incluindo os vetores bruto e arredondado. Faça o replay do parecer na mesma população e identifique qual dieta a política nativa aceitaria. Registre redução prevista e observada, redução de violações, reavaliações e raio. Reduza o raio ou reconstrua o modelo diante de uma previsão incompatível. Termine registrando separadamente viabilidade, melhoria observada, passo pequeno, possível estagnação e falha. Se o orçamento acabar sem candidata válida, devolva status documentado e siga a política de falha explicitamente escolhida para o ensaio futuro.

Uma regra candidata é separar a fase viável da restauração. Em fase viável, aceite somente se o ponto avaliado pelos callbacks mantiver viabilidade, e se o custo cair mais que a margem econômica pré-registrada, salvo quando se estiver testando uma condição de parada. Na restauração compare a redução prevista de penalidades no LP com a redução observada na soma de violações normalizadas. Se a redução prevista for positiva, a razão observado/previsto orienta a atualização do raio. Antes do ensaio, fixe os limiares dessa razão, o raio mínimo e o orçamento. Um passo pequeno com custo estável e candidato viável permite terminar com evidência local quando o regime é regular e o subproblema é informativo. Próximo de uma descontinuidade, classifique o término como estagnação até avaliar ramos adjacentes. Preserve em separado viabilidade do vetor retornado, término do algoritmo e parecer da dieta aplicada.

O ótimo do LP vale para aquele modelo local. A candidata, mesmo viável, não certifica o ótimo global do problema nutricional. A prova de inviabilidade por Ca da Etapa 02B é independente do método e serve como teste de que o procedimento não tenta reduzir o custo à custa das restrições.

## Exemplo manual e instância real

Com 15 kg MS fixos e duas opções didáticas, uma forragem de USD 0,20/kg e um concentrado de USD 0,40/kg, seja \(F\) a massa da forragem. O custo é \(6-0.20F\). Com Ca absorvível de 1,5 e 6 g/kg, o piso de 40 g vira \(1.5F+6(15-F)\ge40\), logo \(F\le100/9\). O custo mínimo das linhas reduzidas ocorre em \(F=100/9\), concentrado \(35/9\) e custo \(34/9\) USD/dia. A oferta de FDN é 42,22% para teores 50% e 20%. O exemplo não contém energia ou proteína; a instância completa usa suas funções originais.

No curral 3 NRC automático, os cinco preços e as quantidades congeladas constam no [replay real](etapa02b/referencia-aplicada.json). A explicação do objetivo, de todas as classes de restrições e dos passos conceituais de SLSQP e Trust-Constr permanece no [documento para o professor](36_EXPLICACAO_MATEMATICA_PARA_PROFESSOR.md). O exemplo real desta etapa mostra também por que 33,637058979605015 kg MS no vetor matemático resultaram em 33,63706 kg MS na dieta aplicada.
