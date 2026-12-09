# Formulação definitiva para a defesa

Uma instância é uma tentativa congelada de um curral. O conjunto I contém os ingredientes elegíveis desse curral, na ordem de identificação RuFaS, e i é seu índice. O padrão nutricional e a categoria determinam as linhas ativas. As quantidades são contínuas durante a solução e arredondadas a seis casas na aplicação. Preço vezes inclusão produz USD/animal/dia. Estoque diário e compras são avaliados pelo FeedManager depois da formulação.

## Problema original do RuFaS

`min Σᵢ cᵢxᵢ, com lᵢ ≤ xᵢ ≤ uᵢ e D = Σᵢxᵢ`

Cada xᵢ é kg MS/animal/dia. cᵢ é USD/kg MS. lᵢ e uᵢ vêm dos limites físicos e, quando configurada, da fração da dieta definida pelo usuário. A regra usa D₀ × fração × (1 ± tolerância), com truncamento aos limites do ingrediente. O índice i percorre alimentos. Requisitos R são agregados no curral, e R₀ indica valor inicial quando usado por uma tentativa posterior.

| Linha em forma de folga ≥ 0 | Unidade | Aplicação e classificação | Callback |
| --- | --- | --- | --- |
| D − R_D(1−δ) e R_D,0(1+δ) − D | kg MS | NRC/NASEM, afim | DMI_constraint_lower e upper |
| PM(x) − R_PM e 1,5 R_PM,0 − PM(x) | g | NRC/NASEM, não linear | protein_constraint_lower e upper |
| Σ nᵢxᵢ/D − 25 e 45 − Σ nᵢxᵢ/D | p.p. | ambos, razões equivalentes a linhas se D > 0 | NDF_constraint_lower e upper |
| Σ fᵢnᵢxᵢ/D − 15 | p.p. | ambos, razão equivalente sob D > 0 | forage_NDF_constraint |
| 7 − Σ eᵢxᵢ/D | p.p. | ambos, razão equivalente sob D > 0 | fat_constraint |
| Σ 10 aᵢ qᵢ xᵢ − R_Ca | g | ambos, afim | calcium_constraint |
| Σ 10 bᵢ pᵢ xᵢ − max(R_P,R_P,processo) | g | ambos, afim | phosphorus_constraint |
| E_m(x) − R_m − R_a | Mcal | NRC, não linear | NE_maintenance_and_activity_constraint |
| E_g(x) − R_g | Mcal | NRC, não linear | NE_growth_constraint |
| E_l(x) − R_l − R_p | Mcal | NRC lactação, não linear | NE_lactation_constraint |
| max(E_m,E_g,E_l) − R_total | Mcal | NRC lactação, não linear | NE_total_constraint |
| E_NASEM(x) − R_total | Mcal | NASEM, não linear | NASEM_net_energy_constraint |

n, e, q e p são teores percentuais de FDN, gordura, cálcio e fósforo. f é o indicador de forragem. a e b são frações de absorção. O fator 10 converte porcentagem por kg MS em g. m, a, g, l e p nos requisitos de energia são manutenção, atividade, crescimento, lactação e gestação. δ é a fração de variação admitida na matéria seca. A caixa e as linhas em ambos os padrões valem para currais otimizados. Bezerros usam rota própria. NRC tem 14 desigualdades para lactação e 12 para os demais currais otimizados. NASEM tem 11. A fonte de todas as linhas é [ration_optimizer.py](../../RUFAS/biophysical/animal/ration/ration_optimizer.py).

As expressões expandidas de **cada função de oferta**, incluindo descontos de TDN, densidades NRC, energia NASEM e proteína microbiana, estão no [modelo matemático original](../../docs/reconstrucao_v2/07_MODELO_MATEMATICO_ORIGINAL.md). O complemento faz parte deste modelo. As equações de exigência geram parâmetros dados à otimização. Referências científicas por componente constam na [documentação do módulo animal](../../docs/scientific/animal.tex), [NRC 2001](https://doi.org/10.17226/9825) e [NASEM 2021](https://doi.org/10.17226/25806).

Um vetor é matematicamente viável pela avaliação externa quando todas as folgas originais são finitas, os limites são respeitados e a maior violação de cada unidade é ≤ 10⁻⁶ na unidade da respectiva linha. As comparações registram essa condição separadamente do código de saída do solver, do parecer e do arredondamento. No SLSQP a convergência é o sinal success da execução nativa com seus parâmetros. O Trust-Constr tem gtol, xtol e barrier_tol de 10⁻⁸ e até 1.000 iterações. Ambos passam pela mesma avaliação externa.

## Programação linear sequencial da dupla

A reprodução da energia NASEM mantém a expressão oficial `total_starch - 26`. A interpretação dimensional da constante 26 ainda carece de validação científica independente. A comparação com os callbacks verifica a implementação acadêmica. A validação nutricional da equação requer evidência própria.

No ponto xₖ calcula-se Jₖ por diferenças unilaterais h e h/2 dentro da caixa e do ramo de TDN. As linhas afins entram exatamente. As razões são multiplicadas por D positivo e seus numeradores entram afins. Para as outras linhas gⱼ(xₖ+d) ≈ αⱼ+Jⱼd, com αⱼ = gⱼ(xₖ). Define-se d=diag(s)z, onde s parte de max(1,|x₀|) truncado pela amplitude útil da caixa. Os limites de z são a interseção da caixa deslocada com [−Δ,Δ]. Coluna sem derivada confiável fica bloqueada naquela iteração.

Montagem de cada desigualdade do LP: Aⱼ = −Jⱼdiag(s)/qⱼ e bⱼ = αⱼ/qⱼ. qⱼ combina escala física da unidade e, para linhas de razão transformadas, ingestão atual. Em fase de custo, minimizar (diag(s)c)ᵀz. Em restauração, incluir z e uma folga vⱼ ≥ 0 por linha, usar Aⱼz − vⱼ ≤ bⱼ e minimizar Σⱼvⱼ. O piso de segurança de D positivo é rendido como uma linha adicional quando as razões são transformadas. HiGHS dual simplex resolve apenas esses LPs.

A candidata é projetada numericamente à caixa e recalculada com as equações originais. Restauração aceita viabilidade ou melhora normalizada suficiente. Em custo, exige-se candidato viável e redução de custo acima de 10⁻⁶. A confiança diminui quando o passo falha, cruza ramo ou tem baixa concordância e cresce quando o passo próximo da fronteira tem boa concordância. O limite é de 60 passos. O término local exige baixo ganho, passo normalizado ≤ 10⁻⁵, região com raio ao menos 10⁻³, derivadas estáveis e ramo estável. Guarda-se a melhor candidata viável, inclusive se o motivo de parada for limite ou estagnação, e registra-se separadamente a melhor candidata que também passa ao arredondar.

O reparo em grade de 10⁻⁶ kg MS explora deslocamentos inteiros coordenados. Usa prioridade por violações, menor raio e custo de alteração para desempate. Orçamento: raio 24, fila de 16, até 4.096 avaliações e dois segundos verificados entre avaliações. O vetor devolvido passa pelo arredondamento e pelas equações originais. Falha de reparo é um resultado de busca limitada. [Implementação SLP](../../po_rufas_v2/slp.py) · [Reparo](../../po_rufas_v2/etapa04b.py).

### Uma iteração real

Começo da trajetória NRC automática, em fase elástica e raio 0,5. Os preços dos IDs 23, 44, 50, 104 e 110 são 0,10, 0,50, 0,01, 0,01 e 0,01 USD/kg MS. O passo em kg MS foi aproximadamente (0,5000, −3,6169, 2,0747, 4,6712, 2,5387). As matrizes efetivas A_ub e b_ub, limites de z, coeficientes da função objetivo, valores xₖ, escalas, passo, solução e resíduos reais da candidata constam na [iteração reproduzida](../evidencias/iteracao-real.json). São valores da implementação, inclusive o bloco −I das folgas. A redução de violação normalizada foi cerca de 0,06449 e a candidata passou na checagem original. O raio seguinte foi 1. O próximo LP propôs reduzir custo, mas a candidata falhou na reavaliação e o raio voltou a 0,5. A trajetória não certifica ótimo global.

## Exemplos didáticos resolvidos

**A. PL de dois ingredientes.** A custa 0,20 USD/kg MS e tem 100 g de proteína/kg MS. B custa 0,40 e tem 200 g/kg MS. Exigimos 10 kg MS e ao menos 1.400 g. As variáveis A e B são não negativas. Substituir A=10−B dá B≥4 e B≤10. A região viável é o segmento entre (6,4) e (0,10). C=2+0,20B cresce, então (6,4) é ótimo. A verificação dá 10 kg MS, 1.400 g e 2,80 USD/animal/dia. Se o preço de B sobe 10%, C=2+0,24B e a dieta continua igual, com 2,96 USD. Se a exigência sobe para 1.500 g com os preços originais, B≥5, A=B=5 e C=3 USD. Essas mudanças ilustram coeficiente de objetivo e lado direito.

**B. Uma iteração SLP.** Minimizar x ∈ [0,5] sujeito a x²−4 ≥ 0. Em x₀=3, g=5 e gradiente=6. Com |d|≤1, o LP é minimizar 3+d com 5+6d≥0. A solução d=−5/6 dá x=13/6 e custo=13/6. O resíduo original 25/36 ≥ 0 e a redução 5/6 justificam aceitação. A restrição linearizada previa resíduo zero. O ótimo desse passo não é a solução global x=2.
