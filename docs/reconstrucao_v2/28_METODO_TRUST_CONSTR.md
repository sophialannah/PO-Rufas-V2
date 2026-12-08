# Trust-Constr

O Trust-Constr constrói passos num modelo local limitado pelo raio da região de confiança. Para desigualdades, o SciPy usa um esquema de barreira e variáveis auxiliares para os subproblemas. Dentro do subproblema, o modelo precisa aproximar as funções apenas na vizinhança do ponto corrente. A qualidade da aproximação influencia a aceitação do passo e a evolução do raio.

A derivada do objetivo linear é exatamente o vetor de preços, com Hessiana nula. Para o vetor de restrições o SciPy calcula diferenças finitas `2-point` com passo padrão e atualiza a Hessiana aproximada com BFGS. Isso evita pressupor derivadas fechadas para energia, proteína e seus ramos. A caixa foi entregue como `Bounds`. Os critérios configurados foram `gtol=1e-8`, `xtol=1e-8`, `barrier_tol=1e-8` e `maxiter=1000`. O último critério limita o orçamento. O solver pode encerrar por raio pequeno mesmo quando a condição de otimalidade medida está longe de `gtol`. Os limiares do algoritmo e a validação externa são grandezas distintas.

A avaliação trata divisão por zero, overflow e valor não finito como término diagnóstico da chamada alternativa, preservando o último ponto observado e o status de falha. A trajetória interna pode visitar pontos fora da caixa, pois eles fazem parte da estratégia numérica do solver. Apenas a validação externa aceita ou rejeita o candidato final. Os callbacks não recebem um denominador artificial nem limites nutricionais adicionais.

A estabilidade foi sondada com diferenças de três pontos e dois passos, respeitando os limites nos pontos examinados. É um diagnóstico posterior ao solver. A análise completa está no [documento de convergência](31_ANALISE_DE_CONVERGENCIA.md).
