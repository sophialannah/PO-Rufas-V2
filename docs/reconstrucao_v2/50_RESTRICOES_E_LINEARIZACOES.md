# Restrições e linearizações

Use \(D=\sum_i x_i\), com \(x_i\) em kg MS/animal/dia. \(n_i,e_i,q_i,p_i\) são teores percentuais de FDN, gordura, Ca e P, e \(a_i,b_i\) são frações de absorção de Ca e P. \(f_i\) é 1 quando o ingrediente é forragem, 0 nos demais. \(L_D,U_D\) são os limites de DMI produzidos pelas exigências inicial e corrente com a tolerância da captura. \(R\) denota requisito congelado. Cada nome na coluna final identifica um callback oficial em `ration_optimizer.py`.

| Grupo | Resíduo original, em sua unidade | Implementação e adaptação |
| --- | --- | --- |
| A | \(D-L_D,\ U_D-D\), kg MS | `DMI_constraint_lower`, `DMI_constraint_upper`. Linhas exatas. |
| A | \(\sum_i10a_iq_ix_i-R_{Ca}\) e \(\sum_i10b_ip_ix_i-\max(R_P,R_{P,processo})\), g | `calcium_constraint`, `phosphorus_constraint`. Linhas exatas. |
| B | \(\sum_i n_i x_i/D-25,\ 45-\sum_i n_i x_i/D\), p.p. | `NDF_constraint_lower`, `NDF_constraint_upper`. Multiplicação por \(D\). |
| B | \(\sum_i f_i n_i x_i/D-15,\ 7-\sum_i e_i x_i/D\), p.p. | `forage_NDF_constraint`, `fat_constraint`. Multiplicação por \(D\). |
| C/D | \(P_m(x)-R_{\mathrm{PM,corrente}},\ 1{,}5R_{\mathrm{PM,inicial}}-P_m(x)\), g | `protein_constraint_lower`, `protein_constraint_upper`. Combina taxa de passagem e mínimo microbiano. Aproximação local nas regiões regulares. |
| C/D | \(E_m-R_m-R_a,\ E_g-R_g,\ E_l-R_l-R_p,\ \max(E_m,E_g,E_l)-R_{\rm total}\), Mcal | `NE_maintenance_and_activity_constraint`, `NE_growth_constraint`, `NE_lactation_constraint`, `NE_total_constraint`. NRC. Os dois últimos são para lactantes. Desconto TDN e máximo podem trocar de ramo. |
| C | \(E_{\rm NASEM}(x)-R_{\rm total}\), Mcal | `NASEM_net_energy_constraint`. Oferta quadrática em geral uma vez fixado o estado. Aproximação local. |

\(P_m\) é oferta de proteína metabolizável. \(E_m,E_g,E_l\) são ofertas NRC de energia de manutenção, crescimento e lactação. \(R_m,R_a,R_g,R_l,R_p\) são os requisitos de manutenção, atividade, crescimento, lactação e gestação. \(E_{\rm NASEM}\) é a oferta líquida agregada. Todos os termos internos, unidades de parâmetros e funções de oferta são definidos nos [documentos 07](07_MODELO_MATEMATICO_ORIGINAL.md) e [09](09_RESTRICOES_NUTRICIONAIS.md).

Para uma linha afim oficial \(g(x)=a^\top x+b\), recuperamos \(b=g(0)\) e \(a_i=g(e_i)-g(0)\) com vetores unitários \(e_i\). Os testes confrontam as linhas com os callbacks. Para uma razão com \(D>0\), multiplicar a desigualdade por \(D\) conserva seu sentido. Por exemplo, a FDN mínima vira \(\sum_i(n_i-25)x_i\ge0\). O adaptador só transforma percentuais quando o piso original garante DMI positiva mesmo pela margem externa. O LP usa DMI de segurança de 1% desse piso durante a busca, abaixo de qualquer DMI viável nas instâncias transformadas. A validação final usa as razões originais. Nas linhas C/D o erro observado é \(g_j(x+d)-[g_j(x)+\nabla g_j(x)^\top d]\), arquivado por iteração.
