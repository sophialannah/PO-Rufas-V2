# Explicação para Pesquisa Operacional

Sophia Lannah Beatriz Ferreira de Sousa e Anderson Alberto da Costa Silva estudam a mesma escolha de dieta por animal e dia, para requisitos médios de um curral. O índice \(i\) identifica o alimento, \(x_i\) é a quantidade em matéria seca, \(c_i\) é o preço em USD/kg MS, e \([l_i,u_i]\) é a faixa admissível. Custo diário é \(\sum_i c_ix_i\), sem converter matéria seca para matéria natural nessa soma. Exigências em kg de MS, gramas, megacalorias e pontos percentuais são avaliadas em suas próprias unidades.

| Grupo de restrições | Pergunta respondida |
| --- | --- |
| Inclusão e DMI | Cada alimento cabe no intervalo disponível? A massa seca total atende sua banda? |
| Ca e P | A massa absorvível supera o mínimo? Para P, usa-se a maior entre as exigências nutricional e baseada em processos. |
| FDN, FDN de forragem e gordura | A proporção de fibra está na faixa, a contribuição da forragem tem piso e a gordura respeita o teto? |
| Proteína | A proteína metabolizável, somando fontes microbiana, alimentar e endógena, está entre os limites? |
| Energia NRC em lactantes | Oferta suficiente para manutenção e atividade, crescimento, lactação mais gestação e energia total? |
| Energia NASEM | A energia líquida total supera a exigência agregada? |

Um limite de concentração como FDN ≥25% equivale a \(\sum_i(NDF_i-25)x_i\ge0\) para consumo positivo. Em contraste, a proteína inclui taxa de passagem no denominador, descontos de digestibilidade e mínimo entre duas fontes de proteína microbiana. A energia também depende da mistura. Essa diferença explica por que um programa linear geral não substitui a formulação nativa sem demonstração de equivalência.

### Exemplo manual reduzido

Considere uma forragem de 0,20 USD/kg MS e um concentrado de 0,40, com DMI fixa de 15 kg. Se \(F\) é a massa de forragem, a massa de concentrado é \(15-F\), e o custo é \(6-0.20F\). Com teores de FDN de 50% e 20%, a FDN total é \(20+2F\), que limita \(F\) a no máximo 12,5 kg. Um piso de Ca de 40 g, com ofertas absorvíveis de 1,5 e 6 g por kg MS, exige \(1.5F+6(15-F)\ge40\). Logo \(F\le100/9\), que é o limite ativo. O ponto \(F=100/9\), concentrado \(35/9\), custa \(34/9\) USD, fornece 40 g de Ca e 42,22% de FDN. A verificação adicional de P, FDN de forragem e gordura encontra-se no [exemplo detalhado](23_MODELO_MATEMATICO_DIDATICO.md). O exemplo é didático e deixa de fora energia e proteína.

### Instância real e métodos

No NRC automático há cinco ingredientes, limites por ingrediente de 0 a 100 kg MS e 14 restrições além da caixa. O SLSQP nativo retornou custo de 0,359345745324052 USD/animal/dia. O Trust-Constr retornou aproximadamente 0,93880050 a partir do mesmo ponto inicial. Ambos passam na regra numérica externa em seus vetores brutos. O SLSQP termina com resíduo de proteína da ordem de 10⁻¹⁰ g e o Trust-Constr encurta a região de confiança antes de atingir a condição de estacionariedade desejada. Quando o Trust-Constr começa na solução SLSQP, retorna uma dieta próxima da referência. Essa troca de ponto inicial é um diagnóstico separado.

SLSQP resolve passos de programação quadrática sequencial. Trust-Constr usa uma região de confiança e barreira para desigualdades. Ambos usam modelos locais. Um resultado viável e caro pode refletir término prematuro, escala, quinas ou a trajetória da busca. Um resultado barato e inviável não representa dieta admissível. O teste deve comunicar condições de validade, resíduo por unidade, convergência, custo e tempo. [Instâncias completas](etapa02a/resultados.json) · [Análise de convergência](31_ANALISE_DE_CONVERGENCIA.md)
