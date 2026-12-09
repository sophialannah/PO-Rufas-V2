# PO-RuFaS

## Resumo

Sophia Lannah Beatriz Ferreira de Sousa e Anderson Alberto da Costa Silva. Trabalho acadêmico de Pesquisa Operacional. Implementamos programação linear sequencial (SLP), com resolução dos LPs pelo HiGHS, para comparar custos e condições de viabilidade de dietas do simulador RuFaS. A integração em modo observador manteve os resultados nativos. A liberação de dietas alternativas ficou bloqueada.

## 1. Introdução

A formulação de dietas para bovinos leiteiros combina a minimização do custo dos ingredientes com restrições de consumo e oferta de nutrientes. Este estudo usa instâncias do simulador RuFaS para comparar métodos de resolução, verificar a viabilidade após o arredondamento e avaliar a disponibilidade dos alimentos no contexto de uma simulação.

## 2. Problema de pesquisa

Em quais condições um método sequencial baseado em LP encontra dietas de menor custo local que respeitam as mesmas equações nutricionais, e que evidência é necessária para aplicação no motor?

## 3. Objetivos

Reconstituir o modelo original, comparar três métodos nos mesmos problemas, medir os efeitos do processamento e avaliar a integração observacional sem intervenção nas decisões nativas.

## 4. Fundamentação teórica

Em programação linear, objetivo e restrições são afins. O custo de uma mistura é linear em inclusões, mas energia e proteína deste problema dependem de ingestão, desconto de TDN, razões e mudanças de ramo. Portanto usamos gradientes locais e avaliamos cada proposta na função original. O método restitui a viabilidade antes de reduzir o custo quando necessário.

## 5. Arquitetura do RuFaS

O herd manager agrupa animais e o curral agrega as exigências. RationOptimizer cria as restrições e chama SLSQP. A seleção nativa precede distribuição, pedidos e compra pelo gerenciador de alimentos. O código original está no commit 1f133a85fda92f3642a8b61fc610f04617b27068. Os 997 arquivos oficiais foram preservados.

## 6. Modelagem matemática original

O conjunto I contém os ingredientes. A variável contínua xᵢ é kg MS/animal/dia e cᵢ é USD/kg MS. O custo é Σᵢ cᵢxᵢ com limites lᵢ ≤ xᵢ ≤ uᵢ. A ingestão D=Σᵢxᵢ deve respeitar a banda original. A proteína metabolizável tem piso corrente e teto ligado à exigência inicial. A FDN total deve ficar entre 25% e 45% da MS, FDN de forragem ≥ 15% e gordura ≤ 7%. Os pisos de Ca e P usam conteúdo absorvível. NRC usa as ofertas de energia líquida por função, incluindo pisos total e de lactação nas lactantes, e NASEM usa piso de energia líquida total. A modelagem que acompanha este relatório fornece equações, unidades e fontes por linha.

## 7. Métodos de otimização

SLSQP usa programação quadrática sequencial. Trust-Constr usa região de confiança com restrições não lineares e condições de parada explícitas. HiGHS em dual simplex resolve os LPs locais; a dupla desenvolveu o esquema de sequência, aceitação, restauração, revalidação e reparo. O HiGHS exclusivo registra zero chamadas aos outros dois solvers.

## 8. Metodologia experimental

O corpus de avaliação histórica tem 45 problemas distintos, dos quais 42 foram reservados para avaliação da política da Etapa 03. As métricas preservam distinções entre bruto, arredondado, aceito, estoque e parecer. As séries observacionais NRC animals_only de 1, 3 e 7 dias repetiram três instâncias. A série NASEM full_farm, com intervalo acadêmico de três dias, usou janelas sobrepostas de 1 e 7 dias e gerou 15 problemas distintos na janela maior.

## 9. Desenvolvimento do HiGHS sequencial

Calculamos g(x+d) ≈ g(x)+Jd em cada ponto. A região de confiança limita o passo escalado. Quando a candidata atual é inviável, o LP elástico minimiza a soma das violações parametrizadas. Recalculamos as equações originais após o passo. Derivadas unilaterais dentro do ramo comparam h e h/2. A confiança aumenta ou diminui com a qualidade da previsão e o ramo visitado. A melhor saída viável é preservada mesmo quando o limite de iterações termina a busca.

## 10. Arredondamento e reparação

A quantidade aplicada tem seis casas em kg MS. A Etapa 04 identificou cinco perdas históricas de viabilidade e as recuperou. A Etapa 04B usou uma busca discreta limitada e recuperou uma candidata real de lactação em cinco passos totais de grade, com acréscimo de 0,00000030 USD/animal/dia. No conjunto de 45 casos o HiGHS original passou em 11 após processamento e as duas variantes passaram em 14, separadamente.

## 11. Integração em modo observador

O wrapper captura o problema em torno da chamada nativa e devolve seu resultado intocado. Após a execução, o processo separado recompõe as entradas a partir de JSON e consulta os estoques em cópia. No freestall, os CSVs dos braços têm SHA-256 idênticos nas janelas de 1 e 7 dias. O procedimento não contém rota de aplicação da solução alternativa.

## 12. Resultados

| Protocolo | Resultado comprovado |
| --- | --- |
| Etapa 03, 45 problemas | 14 brutos viáveis por método. Arredondados viáveis: SLSQP 12, Trust-Constr 14, SLP 11. Convergências 14, 14 e 9. |
| Etapa 03, HiGHS | 13 certificados por caixa e 18 falhas de restauração. As falhas não são certificados. |
| Etapa 05B, 7 dias | 15 problemas, três datas de formulação, três reposições, 3.351,35 USD em compra e 22.565,445 kg MS em baixas. |
| Etapa 05B, HiGHS | 15 pedidos atendíveis, zero processados viáveis diretamente, um recuperado, zero pareceres positivos. |
| Único par NASEM após conferência de estoque | SLSQP 3,38509748 e HiGHS reparado 3,45900402 USD/animal/dia. Diferença de 0,07390654 USD, cerca de 2,18%. |
| Tempos 05B | Medianas locais de 0,0372 s SLSQP e 0,1607 s HiGHS. |

![Único par com estoque](../evidencias/custo-observacional.png)

![Tornado NASEM, SLSQP](../evidencias/sensibilidade/tornado-nasem-freestall-lactacao-SLSQP.png)

## 13. Discussão

Os métodos compartilham problema matemático e critérios externos. Cada método mantém condições de parada e orçamento próprios. O protocolo dinâmico compara SLSQP nativo e HiGHS em replay, com tempos de alcance local. Para interpretar os custos, consulte também viabilidade, convergência e tempos no CSV dinâmico.

O ramo NASEM preserva a expressão original total_starch - 26. A interpretação dimensional da constante carece de validação científica independente das verificações da implementação acadêmica.

Viabilidade das equações, convergência, atendimento do pedido e parecer nutricional respondem a perguntas diferentes. Em NASEM a oferta líquida agregada é calculada e os campos específicos de manutenção e crescimento permanecem zerados. O avaliador usa esses campos nas subtrações. Gordura abaixo do teto pode reprovar porque a margem é comparada à igualdade. Essas divergências são verificáveis e pedem revisão especializada antes de uma decisão zootécnica.

## 14. Limitações

Os ensaios são retrospectivos e localizados. A janela curta de estoque ativo não exerceu escassez real, perdas ou trocas simultâneas. O reparo é limitado. Nem os LPs locais nem os solvers não lineares fornecem certificado global de ótimo para esses ensaios. Os custos HiGHS são hipotéticos e o leite medido pertence ao braço nativo.

## 15. Conclusão

A pesquisa está apta para entrega como comparação integrada em modo observador. A aplicação efetiva permanece não apta. O único par dinâmico com viabilidade e estoque favoreceu o SLSQP e a amostra não sustenta superioridade universal.

A série final no ambiente independente aprovou 71 testes acadêmicos e 440 oficiais pertinentes. As contagens não somam execuções das etapas anteriores. Os relatórios, capturas, gráficos e a interface permitem rastrear preços, limites, convergência e resultados de viabilidade.

## 16. Trabalhos futuros

Uma etapa futura, se autorizada, poderá validar o significado nutricional das divergências, incluir mais regimes de estoque e recrutar instâncias prospectivas. A entrega atual atende ao objetivo comparativo.

## 17. Referências

- National Research Council. Nutrient Requirements of Dairy Cattle, 7th edition, 2001. https://doi.org/10.17226/9825
- National Academies of Sciences, Engineering, and Medicine. Nutrient Requirements of Dairy Cattle, 8th edition, 2021. https://doi.org/10.17226/25806
- Ruminant Farm Systems. RuFaS, commit 1f133a85fda92f3642a8b61fc610f04617b27068. https://github.com/RuminantFarmSystems/RuFaS
- SciPy. linprog HiGHS dual simplex. https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs-ds.html
- SciPy. SLSQP e Trust-Constr. https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html e https://docs.scipy.org/doc/scipy/reference/optimize.minimize-trustconstr.html
- HiGHS project. https://highs.dev/
