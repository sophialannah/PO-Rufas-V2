# Formulação compartilhada

Para ingredientes \(i\in I\), ambos os métodos recebem \(x_i\) em kg MS/animal/dia, \(c_i\) em USD/kg MS e limites \(l_i,u_i\) na mesma unidade de \(x_i\). O modelo entregue é \(\min c^\top x\) sujeito a \(l_i\le x_i\le u_i\) e \(g_j(x)\ge0\) para os callbacks ativos. O repositório oficial fornece tanto \(c^\top x\) quanto \(g_j\). Uma igualdade, se presente, teria \(g_j(x)=0\). As três capturas contêm apenas desigualdades explícitas.

| Instância | Variáveis | Restrições além da caixa | Linhas afins | Razões com equivalente afim para DMI positiva | Não lineares gerais |
| --- | ---: | ---: | ---: | ---: | ---: |
| NRC automático | 5 | 14 | 4 | 4 | 6 |
| NRC com dieta definida | 5 | 14 | 4 | 4 | 6 |
| NASEM | 7 | 11 | 4 | 4 | 3 |

As quatro linhas afins são DMI mínima/máxima e Ca/P absorvíveis. As quatro razões são FDN mínima/máxima, FDN de forragem e gordura. As não lineares são os dois limites de proteína, mais quatro energias NRC ou uma energia NASEM. O domínio físico exige o vetor dentro da caixa e DMI positiva. As expressões percentuais continuam como razões nos dois métodos. Nenhum coeficiente nutricional é substituído por uma aproximação no modelo entregue.

O adaptador Trust-Constr empilha os resultados dos callbacks originais, na ordem original. O intervalo \([0,+\infty)\) devolve exatamente a condição \(g_j(x)\ge0\). Para uma igualdade, \([0,0]\) devolveria \(g_j(x)=0\). A caixa SciPy usa as mesmas margens da captura. Os testes confrontam o adaptador com os callbacks em \(x_0\), no ponto médio, na fronteira superior e fora da caixa. O caso \(D=0\) preserva a rejeição original da razão FDN. A convergência de um solver ou a disponibilidade de suas informações de otimalidade não alteram essa equivalência.

Os coeficientes, os ingredientes na ordem da decisão, preços, teores, exigências, \(x_0\), limites e proveniência acompanham cada cenário. [Entradas e resultados completos](etapa02a/resultados.json) · [Tabela de ingredientes](etapa02a/ingredientes.csv) · [Catálogo das funções](09_RESTRICOES_NUTRICIONAIS.md)
