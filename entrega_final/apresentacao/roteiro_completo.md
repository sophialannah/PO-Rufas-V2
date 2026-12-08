# Roteiro — cinco minutos e cinco de arguição

## Sophia, 0:00 a 2:30

**Slide 1, 0:00–0:45.** O objetivo é comparar métodos para o problema de dieta do RuFaS sob as mesmas entradas. Reconstruímos a referência oficial para tornar as fórmulas, as unidades e os custos auditáveis. O simulador aplica suas dietas nativas.

**Slide 2, 0:45–2:30.** Cada variável mede kg de matéria seca por animal por dia. Somar o preço por kg de cada ingrediente multiplicado pela quantidade dá USD por animal por dia. A caixa limita inclusões. A soma é a matéria seca e há limites de proteína, fibras, gordura, energia e minerais. No exemplo, A tem 100 g/kg e B tem 200. Fixar A+B=10 transforma a restrição de 1.400 g em B≥4. O custo cresce com B. Logo, A=6, B=4 e o custo é 2,80 USD. A versão real inclui relações não lineares na oferta de energia e proteína, por isso esse exemplo serve apenas para explicar as unidades e a decisão.

## Anderson, 2:30 a 5:00

**Slide 3, 2:30–3:45.** Em cada iteração aproximamos as restrições ao redor da candidata atual, limitamos o deslocamento e resolvemos o LP com HiGHS. A estratégia desenvolvida pela dupla inclui restauração, controle de confiança, validação pelas fórmulas originais e reparo na grade. A integração observacional entrega uma cópia isolada e conserva a dieta nativa do simulador.

**Slide 4, 3:45–5:00.** O freestall teve 15 problemas distintos em três datas. Os relatórios foram idênticos nos dois braços. Quinze pedidos seriam atendíveis, uma dieta passou após reparo e nenhuma teve parecer positivo. O SLSQP custou menos no único par comparável com estoque. A conclusão é apta como pesquisa comparativa. Até cinco minutos de arguição, consulte energia, iteração real, reparação, estoque, duais e sensibilidade nos slides suplementares.
