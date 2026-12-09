# Análise de sensibilidade

O protocolo univariado compara duas instâncias reais escolhidas para cobrir os padrões documentados. A primeira é a lactação NRC automática histórica. A segunda é a lactação NASEM do primeiro dia de freestall, tentativa 01, com fotografia de estoque da Etapa 05B. São 250 cenários, incluindo duas bases, 750 saídas de solver e 84 avaliações operacionais. Os cenários compartilham duas instâncias de origem e não são observações independentes de rebanhos.

## Desenho

Variaram-se individualmente todos os preços positivos em −20%, −10%, −5%, +5%, +10% e +20%. Limites não nulos passaram por −10%, −5%, +5% e +10%, individualmente. As linhas alteradas cobrem energia, proteína, pisos e tetos de MS, Ca, P, FDN total, FDN de forragem, gordura e limites de inclusão positivos por ingrediente. Um limite nulo não muda com variação relativa. A oferta continua calculada pelo callback original. Para um piso L, a folga passa de oferta − L para oferta − L′. Para um teto U, passa de U − oferta para U′ − oferta. A mudança hipotética na linha não altera as exigências do parecer oficial usado como referência. Os três métodos receberam a mesma caixa e o mesmo x₀, projetado à caixa quando a mudança no limite exigiu.

Para estoque, variou-se em −50%, −25%, +25% e +50% a massa inicial e de lotes de cada um dos sete ingredientes do curral NASEM. As permissões de compra e os pedidos dos demais currais foram mantidos. A disponibilidade não é entrada de restrição do solver neste contrato. Por isso, a solução reotimizada da base matemática serve a todas as fotografias cujo único dado alterado é estoque. Foram reavaliados o pedido agregado, a compra e a baixa. Todos os 84 pedidos foram atendíveis, sem nova compra diária neste recorte. O resultado não cobre escassez simultânea, reposição de intervalo com outra dieta ou estoques próximos de zero.

## Resultados

O campo histórico `official` registra o diagnóstico com o avaliador oficial nas médias do curral e no contexto nutricional de referência. A viabilidade matemática usa o cenário perturbado. O replay individual usa os estados observados dos animais. A aprovação operacional exige viabilidade, estoque e parecer positivo.

| Instância | Método | Brutas viáveis | Arredondadas viáveis | Convergências |
| --- | --- | ---: | ---: | ---: |
| NRC, 107 cenários | SLSQP | 107 | 13 | 107 |
| NRC, 107 cenários | Trust-Constr | 107 | 106 | 101 |
| NRC, 107 cenários | HiGHS-SLP | 107 | 15 | 4 |
| NASEM, 143 cenários | SLSQP | 141 | 133 | 141 |
| NASEM, 143 cenários | Trust-Constr | 141 | 141 | 141 |
| NASEM, 143 cenários | HiGHS-SLP | 141 | 19 | 11 |

O preço do ID 44 foi o principal impacto bruto em NASEM nos três métodos. A amplitude em torno do custo base ficou próxima de ±0,36 USD/animal/dia para SLSQP e Trust-Constr e ±0,374 para HiGHS. O limite inferior de inclusão do ID 44 e o piso de proteína também tiveram efeitos expressivos. Em NRC, o teto de FDN teve o maior efeito observado no SLSQP, até +0,105 USD/animal/dia. No HiGHS, o teto de MS alcançou +0,563. No Trust-Constr, o preço do ID 110 chegou a −0,644 em relação à solução-base encontrada. Variações que relaxam restrições podem levar métodos locais a soluções diferentes. O sinal observado mistura deslocamento do problema com a trajetória da busca e não é uma derivada global do ótimo.

O Trust-Constr teve maior retenção de viabilidade após a grade nestes dois problemas. No NRC, o SLSQP obteve mais status de sucesso. No NASEM, os dois empataram em 141 convergências. O HiGHS reteve muitos vetores brutos viáveis apesar da parada sem convergência. As contagens de arredondamento não incluem reparo e os vetores inviáveis ficam fora das comparações de custo. Os cenários são hipóteses matemáticas e não recomendações nutricionais.

## Duais e teste por perturbação

No LP de custo em z, o marginal HiGHS é ∂v/∂bⱼ para uma linha Aⱼz ≤ bⱼ, no regime local. Uma inclinação de −0,241488 na linha escalada de energia NASEM significa queda prevista de 0,000000241488 USD para aumento de 10⁻⁶ na unidade escalada do lado direito. O sinal deve ser convertido ao falar em aumento de requisito real. Para uma folga original de piso multiplicada por escala q, Δb=−ΔR/q. A solução usa z escalado. O custo reduzido r=c−Aᵀλ neste LP de desigualdades é o efeito de movimentar uma variável a partir do limite ativo na base atual, com sinal conforme o limite. Marginais inferiores e superiores medem sensibilidade do valor à mudança dos respectivos limites. Vínculos da região de confiança também podem gerar marginais.

Em cada base reconstruímos o primeiro LP de custo resolvido. Perturbamos os lados direitos em ±10⁻⁶ e relaxamos cada limite de z em 10⁻⁶. Foram 40 verificações NRC e 38 NASEM. O maior erro absoluto da previsão do valor nesses subproblemas foi inferior a 6 × 10⁻¹⁶ USD. No NRC, marginais não nulos incluíram piso de PM e teto de FDN. No NASEM, piso de PM e energia. A validade é para o LP e a vizinhança testada. Região de confiança, troca de base, escalonamento e ramos não lineares limitam inferência para o problema original.

O SciPy registrou multipliers do SLSQP para as restrições do subproblema quadrático, sem marginais de caixa. O Trust-Constr expôs v por bloco de restrições e caixa. Esses valores só são candidatos a multiplicadores locais do problema, sujeitos a convergência, condições KKT, qualificação de restrições e convenção de sinais. Uma parada malsucedida, degenerescência ou troca de ramo limita a interpretação. As reotimizações finitas mostram mudanças de solução e não constituem validação universal de multiplicadores não lineares.

## Sensibilidade numérica e exemplo manual

Os ensaios históricos com vetor inicial e tolerâncias, as sondas unilaterais de TDN, a atualização da confiança, o limite de restauração e o arredondamento verificam robustez numérica. São separados das mudanças de preço, de requisitos e de estoque desta rodada. Uma falha de restauração indica que a busca não encontrou saída, enquanto um certificado por caixa prova uma incompatibilidade na região descrita. O gráfico tornado mostra a faixa de mudanças observadas entre valores viáveis comparáveis com a base, com pontos nos extremos.

O limiar percentual de TDN é 60%, acompanhado de limiares de massa e piso de desconto. O código compara diferenças em h e h/2 e reduz a confiança nos cruzamentos. O ensaio histórico publicou resíduos nos dois lados. A viabilidade externa usa 10⁻⁶ na unidade de cada linha. Nos 45 casos históricos, três soluções HiGHS brutas perderam viabilidade na grade. A Etapa 04 recuperou as três. No estudo operacional novo da Etapa 04B, o reparo de lactação exigiu cinco passos depois de falhar no raio quatro. [Sensibilidade ao TDN](../docs/reconstrucao_v2/etapa02b/sensibilidade-tdn.json) · [Derivadas e raios](../docs/reconstrucao_v2/51_DERIVADAS_E_DESCONTINUIDADES.md) · [Auditoria de arredondamento](../docs/reconstrucao_v2/65_AUDITORIA_ARREDONDAMENTO_HIGHS.md).

No exemplo de 10 kg MS com A a 0,20 USD/kg e B a 0,40, A fornece 100 g/kg e B 200. Com piso de 1.400 g, A=6, B=4 e custo 2,80. Elevar o preço de B 10% mantém a dieta e eleva o custo a 2,96. A preços iniciais, elevar o piso para 1.500 g muda a dieta para 5 kg de cada e custa 3,00. Nesse segmento linear, o valor do piso é 0,002 USD por g adicional. No problema real, validação de base e domínio é indispensável.

Evidência: CSV comparativo, CSV de estoque, JSONs com quantidades, resíduos, linhas ativas e parecer às médias do curral, e tornados em entrega_final/evidencias/sensibilidade. Os arquivos de base de índice 000 guardam matrizes, marginais, custos reduzidos e verificações finitas.
