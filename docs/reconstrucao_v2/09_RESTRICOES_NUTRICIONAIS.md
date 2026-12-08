# Restrições nutricionais ativas

Cada entrada abaixo representa \(g(x)\ge0\) em `RationOptimizer`. \(D=\sum_i x_i\), \(Q_T=\sum_i x_i T_i/D\) para um teor \(T_i\) em %MS e \(D>0\). \(R_h\) é a exigência média do curral, fixa em cada tentativa. Consulte [equações de oferta](07_MODELO_MATEMATICO_ORIGINAL.md) e [unidades](08_DICIONARIO_VARIAVEIS_E_UNIDADES.md).

| Callback | Resíduo | Unidade | Aplicação | Estrutura |
| --- | --- | --- | --- | --- |
| `NE_total_constraint` | max(E_m,E_g,E_l) − R_total | Mcal/dia | NRC lactação | Não linear, com máximo |
| `NE_maintenance_and_activity_constraint` | E_m − R_m − R_atividade | Mcal/dia | NRC todos os adultos | Não linear em geral |
| `NE_growth_constraint` | E_g − R_g | Mcal/dia | NRC todos os adultos | Não linear em geral |
| `NE_lactation_constraint` | E_l − R_l − R_gestação | Mcal/dia | NRC lactação | Não linear em geral |
| `NASEM_net_energy_constraint` | E_NASEM − R_total | Mcal/dia | NASEM todos os adultos | Não linear em geral |
| `calcium_constraint` | 10 Σ xᵢ Caᵢ aᵢ − R_Ca | g/dia | Ambos | Afim |
| `phosphorus_constraint` | 10 Σ xᵢ Pᵢ aᵢ − max(R_P, R_P,processo) | g/dia | Ambos | Afim em x |
| `protein_constraint_lower` | P_m − R_PM,corrente | g/dia | Ambos | Não linear |
| `protein_constraint_upper` | 1,5 R_PM,inicial − P_m | g/dia | Ambos | Não linear |
| `NDF_constraint_lower` | Q_NDF − 25 | pontos percentuais | Ambos | Razão com equivalente linear para D>0 |
| `NDF_constraint_upper` | 45 − Q_NDF | pontos percentuais | Ambos | Idem |
| `forage_NDF_constraint` | Σ(forragem) xᵢ NDFᵢ / D − 15 | pontos percentuais | Ambos | Idem |
| `fat_constraint` | 7 − Q_EE | pontos percentuais | Ambos | Idem |
| `DMI_constraint_lower` | D − D_req (1−δ) | kg MS/dia | Ambos | Afim |
| `DMI_constraint_upper` | D₀ (1+δ) − D | kg MS/dia | Ambos | Afim |

Ca usa \(a_i=0{,}30,0{,}60,0{,}95\) para forragem, concentrado e mineral. P usa \(0{,}64,0{,}70,0{,}80\) nas mesmas classes. Demais classes recebem 0. As funções `calculate_calcium_supply` e `calculate_phosphorus_supply` calculam a massa absorvível. As linhas são pisos, em contraste com os tetos históricos em base total. Não se registram diretamente no solver restrições de proporção Ca:P, máximo de mineral total ou exigência de aminoácidos. `effective_dmi_constraint_fraction` fornece 0,30 normalmente e 0 quando o grupo usa opção de DMI informada. As quatro razões de fibra/gordura retornam −1 em D=0.

**Exemplo de verificação.** Em uma dieta hipotética de 10 kg MS de forragem e 5 kg MS de concentrado com FDN 40% e 20%, EE de 3% e 5%, a FDN é 33,33% da MS, a contribuição de FDN da forragem é 26,67% e EE é 3,67%. Os resíduos são 8,33, 11,67, 11,67 e 3,33 p.p. Com Ca de 0,5% e 1%, a oferta absorvível é \(15+30=45\) g. Com P de 0,3% e 0,4%, é \(19{,}2+14=33{,}2\) g. Requisitos ilustrativos de 40 e 30 g dão resíduos 5 e 3,2 g. Com DMI corrente e inicial 15 e δ=0,30, os dois resíduos são 4,5 kg. Se a oferta proteica for 904,8 g e ambas as referências forem 850 g, os resíduos são 54,8 e 370,2 g. Com ofertas NRC de manutenção, crescimento e lactação de 16, 8 e 17 Mcal e exigências de 10, 2, 4, 3 e 1 Mcal para manutenção, atividade, lactação, crescimento e gestação, os resíduos são −3 para o total, 4 para manutenção+atividade, 5 para crescimento e 12 para lactação+gestação. Para NASEM, com 15,24336 Mcal de oferta e 20 de requisito, o resíduo é −4,75664 Mcal.

No exemplo de fósforo, os 30 g representam o maior valor entre a exigência nutricional e a baseada em processos. O máximo compara dois parâmetros fixos para a tentativa. Por isso, a restrição permanece afim em x. Os valores ilustram a operação dos callbacks, sem alegação de que a dieta é adequada. Referências das funções de oferta e da formulação constam em [animal.tex](../scientific/animal.tex) e na [reconstrução matemática](07_MODELO_MATEMATICO_ORIGINAL.md).
