# Reparação acadêmica de dietas

A busca acadêmica parte do vetor arredondado q. Avalia x = q + d × 10⁻⁶ kg MS, com d inteiro, limite absoluto total Σ|dᵢ| ≤ 4 e quantidades não negativas dentro dos limites por ingrediente. Reavalia os callbacks originais em cada candidato. Escolhe o menor raio viável e, em caso de empate, a menor mudança absoluta de custo e a ordem lexicográfica. Reaplica o arredondamento original e valida novamente.

No exemplo manual de soma 2,000001 kg MS para um teto de 2 kg, retirar um passo de um ingrediente cujo piso permita a redução devolve a soma a 2. Se esse ingrediente custar 0,10 USD/kg MS, o custo muda em −0,0000001 USD por animal por dia. Num problema real, a mesma alteração pode infringir outra restrição e precisa revalidação completa.

As cinco perdas históricas foram reparadas. As mudanças foram de um ou dois passos, com deltas de −1 × 10⁻⁸ a +1 × 10⁻⁷ USD/animal/dia. O candidato HiGHS de lactação da nova captura ficou sem reparo no raio escolhido. Ausência de reparo é um resultado limitado ao orçamento discreto, e a busca cresce com o número de ingredientes e o raio. [Vetores e custos históricos](etapa04/evidencias/arredondamento.json) · [Novo caso](etapa04/evidencias/freestall-dia0-curral3-2.json).
