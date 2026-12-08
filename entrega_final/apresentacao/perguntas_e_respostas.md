# Perguntas e respostas para a arguição

**Por que a primeira versão apresentou custos menores?** Mudanças de insumos, protocolos e condições de viabilidade impedem uma atribuição causal. A nova comparação exige as mesmas entradas e a mesma validação.

**Havia arquivos ausentes?** A auditoria achou seis caminhos ausentes na importação inicial e quatro ainda ausentes no HEAD anterior comparado à revisão candidata. O achado não mede um efeito causal nos custos. A matriz da Etapa 01B preserva os detalhes. [Relatório 01B](../../docs/reconstrucao_v2/24_RELATORIO_FINAL_ETAPA_01B.md).

**Por que o problema é não linear?** Ingestão e composição afetam as densidades de energia e a oferta de proteína. As funções incluem razões, mínimos e mudanças de ramo.

**Qual é o objetivo?** Minimizar Σ cᵢxᵢ, em USD/animal/dia, com xᵢ em kg MS/animal/dia e cᵢ em USD/kg MS.

**Quais são as restrições?** Caixa de inclusão, MS, proteína, energia por padrão, FDN, FDN de forragem, gordura, Ca e P. [Modelagem](../modelagem_matematica/MODELAGEM.md).

**Por que usar HiGHS e o que a dupla fez?** HiGHS dual simplex resolve o LP local. A dupla implementou linearização, restauração, confiança, controle de ramos, checagem original, reparo e integração observacional.

**Por que não houve superioridade universal?** Métodos locais visitam regiões diferentes. Taxas de viabilidade e custo mudam por protocolo. No único par dinâmico elegível, SLSQP foi mais barato.

**O que é modo observador?** O RuFaS usa a dieta escolhida normalmente. Uma cópia congelada vai ao HiGHS e produz uma saída de análise, sem alterar animais, compras ou estoque.

**O que é viabilidade?** Cada folga e domínio deve passar nas equações originais com o critério externo. Depois há as verificações de processamento, estoque e parecer.

**Por que os pareceres foram negativos?** O ramo NASEM deixa dois campos de energia em zero e o avaliador usa esses campos. A gordura abaixo do teto também pode reprovar porque a regra testa igualdade da margem.

**Por que a dieta alternativa não foi aplicada?** A política estrita exige estoque, matemática e parecer oficial positivo. Nenhuma candidata da série dinâmica passou em todos os critérios.

**O que a sensibilidade mede?** Efeito de mudanças econômicas, limites hipotéticos e fotos de estoque, mantendo o restante fixo. O maior fator de custo bruto em NASEM foi o preço do ID 44 no recorte. Trust-Constr reteve mais viabilidade na grade nos dois problemas.

**Um marginal HiGHS é o preço-sombra da dieta?** Ele mede a variação local do valor do LP ao perturbar sua linha escalada, com base e região de confiança fixadas. A equação não linear pode mudar de ramo e a próxima iteração usa um modelo diferente.

**O projeto atingiu os objetivos?** Sim, como estudo comparativo e integração observacional, com resultado reprodutível e limites documentados. A aplicação das dietas permanece fora desse parecer.
