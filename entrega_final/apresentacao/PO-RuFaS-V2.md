# O problema de pesquisa
O custo é linear. A nutrição depende da dieta.
- Como comparar três métodos no mesmo modelo matemático?
- RuFaS oficial · 997 arquivos preservados
- Sophia Lannah Beatriz Ferreira de Sousa e Anderson Alberto da Costa Silva

# Da dieta à função objetivo
Minimizar Σ cᵢxᵢ em USD por animal por dia
- xᵢ mede kg MS. Limites de inclusão, MS, PM, energia, FDN, gordura, Ca e P.
- A custa 0,20 e fornece 100 g/kg. B custa 0,40 e fornece 200 g/kg.
- Com 10 kg MS e piso de 1.400 g: A = 6, B = 4, custo = 2,80 USD.

# O HiGHS sequencial
Linearizar → resolver o LP → reavaliar
- g(x+d) ≈ g(x)+Jd. A região de confiança limita d.
- Quando o ponto falha, um LP elástico busca restaurar a viabilidade.
- O observador recebe uma cópia. O RuFaS aplica a dieta nativa.

# O que a evidência demonstra
Apto como pesquisa comparativa
- Freestall · 15 problemas em três datas. CSVs idênticos em 1 e 7 dias.
- Único par com estoque: 3,38509748 SLSQP e 3,45900402 HiGHS reparado.
- USD/animal/dia. Zero candidatas HiGHS aprovadas pelo parecer oficial.

# Restrições em detalhe
Os limites dependem do padrão e da categoria
- MS e minerais afins. FDN entre 25–45%, FDN forragem ≥ 15%, gordura ≤ 7%.
- PM: piso corrente e teto de 1,5 vezes o requisito inicial.
- NRC: energia por função. NASEM: piso de energia líquida total no solver.

# Uma iteração real do HiGHS
NRC automático · primeira restauração
- IDs 23, 44, 50, 104 e 110. Raio inicial 0,5.
- Passo em kg MS: +0,5000; −3,6169; +2,0747; +4,6712; +2,5387.
- Queda normalizada 0,06449. Raio seguinte 1. Matriz completa no JSON.

# Comparação histórica
45 problemas · SLSQP / Trust-Constr / HiGHS-SLP
- Viáveis brutos: 14 / 14 / 14. Arredondados: 12 / 14 / 11.
- Convergências: 14 / 14 / 9. HiGHS: 13 certificados e 18 falhas de restauração.
- Tempos medianos: 0,089 / 1,577 / 0,185 s no corpus histórico.

# Arredondamento e reparo
O vetor aplicado passa pelas equações originais
- A grade aplicada usa 10⁻⁶ kg MS. Uma mudança pode cruzar uma restrição ativa.
- No freestall, uma candidata HiGHS foi recuperada em cinco passos.
- Aumento de 0,00000030 USD/animal/dia. O parecer continuou negativo.

# Compras e estoque
Balanço por ingrediente em kg MS
- Três reposições nativas, 3.351,35 USD em sete dias.
- Baixas de 22.565,445 kg MS. Erro máximo inferior a 10⁻⁸ kg MS.
- Os 15 pedidos alternativos seriam atendíveis na fotografia diária.

# Parecer nutricional
Viabilidade matemática é um filtro
- NASEM calcula energia total e mantém dois campos de oferta em zero.
- Gordura tem teto no solver e igualdade da margem no avaliador.
- A aplicação exige revisão nutricional e aprovação estrita.

# Integridade e reprodução
Código oficial e histórico preservados
- Commit 1f133a85fda92f3642a8b61fc610f04617b27068.
- Capturas com hashes e replay isolado. HiGHS exclusivo sem fallback.
- 71 testes acadêmicos e 440 oficiais pertinentes. Evidências em entrega_final.

# Análise de sensibilidade
Um parâmetro de cada vez, com reotimização
- 250 cenários, 750 saídas de solver e 84 replays de estoque.
- Preço do ID 44 teve o maior efeito no custo bruto NASEM.
- Marginais do LP são locais. Trust-Constr reteve mais saídas arredondadas viáveis.
