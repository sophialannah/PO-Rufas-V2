# Modelo matemático original

Para um curral, resolva \(\min_{x\in\mathbb R^n} c^\top x\) com \(l_i\le x_i\le u_i\) e \(g_j(x)\ge0\). \(x_i\) é kg de matéria seca (MS) por animal por dia, \(c_i\) é o preço por kg MS e \(n\) é o número de ingredientes elegíveis. `RationOptimizer.objective` implementa \(c^\top x\). Com \(x=(10,5)\), \(c=(0{,}2,0{,}4)\) em unidades monetárias, o objetivo é 4 UM/animal/dia. O exemplo é aritmético, sem parâmetros experimentais.

`RationConfig` lê `lower_limit` e `limit`. Na ração definida, `_build_bounds_user_defined_ration` calcula \(q_iD_0(1\pm\tau)/100\), com \(q_i\) em porcentagem, \(D_0\) em kg MS/dia e \(\tau\) adimensional. O piso do alvo inferior é zero. Ambos os extremos são limitados ao intervalo físico. Se o alvo está completamente fora, o ingrediente fica preso ao limite físico correspondente e um aviso é registrado. Por exemplo, \(q_i=25\%\), \(D_0=20\), \(\tau=0{,}1\) dão 4,5 a 5,5 kg MS. Com máximo físico 4, ambos viram 4. Os limites são constantes dentro da tentativa.

`set_constraints` cria 14 desigualdades NRC para lactantes e 12 para os grupos de novilhas: o código remove energia total e lactação. NASEM usa 11 desigualdades para ambos os grupos. Os grupos de novilhas são `GROWING`, `CLOSE_UP` e `GROWING_AND_CLOSE_UP`. Não há linha explícita de igualdade. A banda de DMI se reduz a uma igualdade implícita quando \(\delta=0\) e ambas as referências coincidem. Bezerros seguem outra rota.

### Energia NRC

As equações desta seção são de `NutritionSupplyCalculator` e alimentam `RationOptimizer._calculate_NE_parameters`. \(D=\sum x_i\), \(W\) é peso vivo médio em kg, \(T=\sum x_i\,TDN_i/100\) em kg/dia e \(p=100T/D\) para \(D>0\), ou zero. `calculate_nutrient_intake_discount` usa:

\[
a=\begin{cases}1 & p<60\ \text{ou}\ T<0.035W^{0.75}\\
\max\!\left(0.6,\,[p-(0.18p-10.3)(T/(0.035(0.96W)^{0.75})-1)]/p\right)&\text{demais casos}.\end{cases}
\]

\(e_i=aDE_i\) é energia digestível ajustada em Mcal/kg MS. `calculate_actual_metabolizable_energy` usa \(m_i=0\) para mineral, \(m_i=DE_i\) para gordura e \(m_i=1.01e_i-0.45+0.0046\max(EE_i-3,0)\) para os demais. \(EE_i\) é extrato etéreo em %MS.

| Densidade líquida (Mcal/kg MS) | Demais alimentos | Alimento gordura | Mineral | Função |
| --- | --- | --- | --- | --- |
| Manutenção | \(1.37m_i-0.138m_i^2+0.0105m_i^3-1.12\) | \(0.8m_i\) | 0 | `calculate_actual_maintenance_net_energy` |
| Crescimento | \(1.42m_i-0.174m_i^2+0.0122m_i^3-1.65\) | \(0.55m_i\) | 0 | `calculate_actual_growth_net_energy` |
| Lactação | \(0.703m_i-0.19+(0.097m_i+0.19)\max(EE_i-3,0)/97\) | \(0.8e_i\) | 0 | `calculate_actual_lactation_net_energy` |

Cada oferta \(E_h\) é a soma de \(x_i\) vezes a densidade pertinente. Quando \(a\) varia com \(x\), surgem razões, potências e produtos. Mesmo com densidades fixas, a linha de energia total NRC usa um máximo entre três ofertas. Como exemplo de cálculo, com \(10\) kg MS de um ingrediente comum com \(TDN=55\%\), \(DE=3\) e \(EE=3\%\), \(a=1\), \(m_i=2.58\), e a oferta de lactação vale \(10(0.703\cdot2.58-0.19)=16.2374\) Mcal/dia.

### Energia NASEM

Em `calculate_NASEM_dNDF`, com \(s=\sum_i x_i\,starch_i/100\) e \(L_i\) o teor de lignina em %MS, a digestibilidade da FDN é \(d_i=0.75(NDF_i-L_i)(1-(L_i/NDF_i)^{0.667})/NDF_i-0.0059(s-26)-1.1(D/W-0.035)\). O código usa zero se FDN ou lignina não forem positivas. A entrada \(s\) neste callback é o total de amido ponderado em kg/dia, conforme `NASEM_net_energy_constraint`. A constante 26 foi preservada como implementada. A interpretação dimensional dessa subtração exige conferir a referência e o uso da variável em outros chamadores.

`calculate_NASEM_dstarch` dá \(dS_i=starchDigest_i/100-(D/W-0.035)\). Para \(CP_i>0\), `calculate_NASEM_digestible_energy` define \(U_i=RUP_i CP_i/100\), \(R_i=CP_i-U_i\), e \(O_i=\max(0,100-FA_i/1.06-ash_i-NDF_i-starch_i-(CP_i-0.64 b_i))\). Aqui \(b_i=NPN_i/CP_i\) em suplemento NPN e 1 nos demais. Com \(CP_i\le0\), \(U_i,R_i,O_i=0\). \(CP,FA,ash,NDF,starch\) são composições percentuais, \(U,R,O\) são quantidades em pontos percentuais e \(NPN_i\) é o campo `NPN_source` da composição.

\[
e_i=0.042NDF_i d_i+0.0423\,starch_i dS_i+0.094FA_i(0.73)
+0.0565(R_i+U_i dRUP_i/100-NPN_i)+0.0089NPN_i+0.04 O_i(0.96)-0.318.
\]
\[
E_{\mathrm{NASEM}}=0.66\left(\sum_i x_i e_i-13.28 M/1000-0.0146(1000N)\right).
\]

`calculate_NASEM_metabolizable_energy` e `calculate_NASEM_net_energy` usam \(M\) em g CH₄/dia e \(N\) em kg de N urinário/dia, médias no curral. \(e_i\) está em Mcal/kg MS e \(E\) em Mcal/dia. Com peso e composição fixos, a densidade apresenta termos afins em \(x\) e é multiplicada por \(x_i\), podendo produzir termos quadráticos. Exemplo: \(D/W=0.04\), amido digerido de 85% dá \(dS_i=0.845\). Uma soma digestível de 30 Mcal, \(M=300\), \(N=0.2\) dá \(0.66(30-3.984-2.92)=15.24336\) Mcal/dia.

### Proteína metabolizável (ambos os padrões)

`_calculate_protein_constraint_parameters` aplica o desconto de TDN acima também no caminho NASEM. Com \(f=100\sum_{\text{concentrado}}x_i/D\) e \(z=100D/W\), `_calculate_protein_passage_rates` calcula \(k_i\) como \(2.904+1.375z-0.02f\) para concentrado, \(3.362+0.479z-0.017NDF_i-0.007f\) para forragem seca, \(3.054+0.614z\) para forragem úmida e zero para demais. Taxas \(k_i,Kd_i\) usam a mesma escala. `_calculate_rumen_degradable_protein_percentages` retorna \(RDP_i=CP_i[(Kd_i/(Kd_i+k_i))N_{B,i}+N_{A,i}]/100\) se \(k_i>-Kd_i\), e zero caso contrário. \(N_A,N_B\) são percentuais das frações proteicas. `_calculate_rumen_undegradable_protein_percentages` usa \(RUP_i=CP_i-RDP_i\).

\[
P_m(x)=0.64\min(130aT,850\sum_i x_i RDP_i/100)
+1000\sum_i x_i(RUP_i/100)(dRUP_i/100)+4.72D .
\]

`calculate_metabolizable_protein_supply` soma proteína microbiana, fração alimentar não degradada digerível e contribuição endógena em g/dia. Relações racionais, o desconto variável, a troca de ramo do mínimo e produtos com \(x_i\) tornam a oferta não linear em geral. Exemplo: \(D=10\), \(aT=5.5\), \(\sum x_i RDP_i/100=1\), RUP digerível de 0,4 kg dão \(0.64\min(715,850)+400+47.2=904.8\) g/dia.

Os exemplos são avaliações manuais das fórmulas. As referências de origem são NRC 2001, NASEM 2021 e as seções de exigência, oferta e formulação de [animal.tex](../scientific/animal.tex), com [bibliografia](../scientific/resources/animal.bib). O código é a fonte da seleção efetiva de restrições. [NRC 2001](https://doi.org/10.17226/9825) · [NASEM 2021](https://doi.org/10.17226/25806)

### Origem dos parâmetros de exigência

`Animal.calculate_nutrition_requirements` escolhe o calculador conforme o padrão e a classe, e `Pen.average_nutrition_requirements` usa a média aritmética das exigências. Os valores de nutrição anteriores podem entrar nas equações animais. A referência inicial e a corrente podem se separar entre tentativas, como mostra o limite superior de proteína. Essa separação não introduz dependência no vetor \(x\) dentro da mesma tentativa.

| Parâmetro de entrada | Implementação a consultar para o animal individual |
| --- | --- |
| Manutenção, crescimento, gestação, atividade e lactação | `nrc_requirements_calculator.py` ou `nasem_requirements_calculator.py`, métodos `_calculate_*_energy_requirements`. Lactação é compartilhada por meio de `NutritionRequirementsCalculator`. |
| Proteína, Ca e P | `_calculate_protein_requirement`, `_calculate_calcium_requirement` e `_calculate_phosphorus_requirement` dos calculadores de cada padrão. |
| DMI | `_calculate_dry_matter_intake` de cada calculador e as opções de ingestão em `RationManager`. |
| Bezerros | `CalfRationManager.calculate_intake` e `calculate_requirements`. Não entram nas restrições de SLSQP. |

A manutenção NRC de vacas usa \(0.08(W-C)^{0.75}\), em Mcal/dia, com \(C=0\) até 190 dias de gestação e \(C=(18+0.665(d-190))W_{\text{nasc}}/45\) após esse dia. \(W_{\text{nasc}}=0.06275W_\text{maduro}\) durante a gestação. Para novilhas o NRC usa \((W-C)^{0.75}[0.086(0.8+0.05(B_9-1))]+0.0007(20-T)\), com \(B_9=2(B_5-1)+1\) e temperatura prévia \(T\) em °C. A manutenção NASEM usa \(0.10W^{0.75}\) fora da prenhez e \(0.10(W-G-U)^{0.75}\) durante a prenhez, com \(G,U\) os pesos uterinos calculados pela função em kg. Para vacas de 600 kg sem prenhez, os resultados são aproximadamente 9,70 e 12,12 Mcal/dia. As equações são não lineares no peso, mas geram parâmetros da otimização.

A exigência compartilhada de lactação é \(Y[0.0929F+(0.0547/0.93)P+0.0395L]\), com \(Y\) a produção de leite em kg/dia e \(F,P,L\) os teores percentuais de gordura, proteína verdadeira e lactose. Aplica-se às lactantes e retorna zero nas demais classes. Com 30 kg/dia, gordura 4%, proteína 3,2% e lactose 4,8%, gera cerca de 22,48 Mcal/dia. A implementação cita NRC 2001, cap. 2, e NASEM 2021, cap. 3.

Para lactantes, a previsão NRC de DMI usa produção corrigida em gordura, peso e dias em leite. A NASEM usa escore corporal, energia de lactação, peso, dias em leite e um indicador de multiparidade. Para animais fora da lactação, o NRC diferencia vacas secas e novilhas, e a expressão NASEM usa peso atual em relação ao maduro e FDN da dieta. Ambas usam pisos de DMI. Essas equações mudam os valores paramétricos entre padrões. A expansão algébrica de todos os ramos das exigências individuais ainda não está incluída.
