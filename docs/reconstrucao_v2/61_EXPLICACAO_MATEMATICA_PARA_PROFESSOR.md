# Programação linear sequencial para Pesquisa Operacional

O RuFaS fornece alimentos em uma ordem fixa, preços \(c_i\) em USD/kg MS, limites \(l_i,u_i\) em kg MS por animal/dia e exigências de um curral. A variável \(x_i\) é a quantidade de matéria seca do ingrediente \(i\) nessa unidade. Minimiza-se \(Z(x)=\sum_i c_ix_i\). Ca/P absorvíveis, ingestão e caixa são afins. FDN e gordura são razões que se tornam linhas equivalentes ao multiplicar por ingestão positiva. Energia e proteína dependem do vetor e incluem ramos. [Todas as linhas originais e suas unidades](50_RESTRICOES_E_LINEARIZACOES.md)

A dupla desenvolveu o procedimento que constrói, testa e aceita passos. As fórmulas científicas e a avaliação vêm do RuFaS. O HiGHS resolve o problema linear de cada passo. A expansão \(g(x+d)\approx g(x)+g'(x)d\) significa que o gradiente descreve a mudança local por unidade do ingrediente. Uma região de confiança limita o tamanho do passo. Se a dieta atual for inviável, um LP elástico reduz a medida de violações. Depois, o algoritmo busca custo menor mantendo a viabilidade verificada.

## Uma iteração resolvida à mão

Considere uma quantidade \(x\in[0,5]\), preço ilustrativo de 1 USD por unidade e requisito \(g(x)=x^2-4\ge0\). Este é um exemplo matemático reduzido. A solução exata é \(x=2\), mas o LP usa somente informações no ponto \(x^k=3\). Nesse ponto \(g=5\) e \(g'=6\). Com raio de 1, o passo \(d\) pertence a \([-1,1]\). A linha aproximada é \(5+6d\ge0\), ou \(-6d\le5\). O LP minimiza \(3+d\). A solução é \(d=-5/6\), com candidata \(x=13/6\).

| Grandeza | Antes | Previsão LP | Avaliação real |
| --- | ---: | ---: | ---: |
| Quantidade | 3 | 13/6 | 13/6 |
| Custo | 3 | 13/6 | 13/6 |
| Resíduo | 5 | 0 | 25/36 |

O custo caiu \(5/6\) e o resíduo real é positivo. O passo passa na checagem original. Uma iteração futura constrói outra linha no novo ponto. Se o requisito fosse \(1-(x-3)^2\ge0\), no mesmo ponto a derivada seria zero. Um LP poderia propor um passo grande que violasse a curva, e a validação rejeitaria a candidata. Por isso a solução ótima do LP é somente uma direção proposta.

## Instância real NRC automática

Cinco alimentos, 14 restrições e a caixa por ingrediente produzem o problema de lactação capturado em 1º de janeiro de 2013. SLSQP entregou 0,359345745324 USD/animal/dia, Trust-Constr 0,938800501959 e o SLP 0,367697463989. A candidata SLP bruta passou na margem comum, mas a arredondada falhou. O limite de iterações foi atingido. Isso ilustra a diferença entre custo, viabilidade, processamento da dieta e conclusão sobre convergência. [Trajeto e dados reais](etapa03/experimento/nrc-automatico.json) · [Base matemática compartilhada](26_FORMULACAO_MATEMATICA_COMPARTILHADA.md)

Os IDs foram 23, 44, 50, 104 e 110, com preços de 0,10, 0,50, 0,01, 0,01 e 0,01 USD/kg MS, respectivamente. O primeiro LP elástico propôs o passo aproximado `(0,5000; −3,6169; 2,0747; 4,6712; 2,5387)` kg MS. A queda efetiva da violação normalizada foi 0,06449, igual à previsão na precisão apresentada. A candidata tornou-se viável e o raio dobrou de 0,5 a 1. O segundo LP baixaria o custo de 2,57010507 para 0,37141570 USD/dia. Como seus resíduos reais eram inviáveis, o SLP rejeitou o passo e voltou ao raio 0,5. Essa rejeição é a contribuição do controle acadêmico, com o HiGHS operando apenas sobre o LP.
