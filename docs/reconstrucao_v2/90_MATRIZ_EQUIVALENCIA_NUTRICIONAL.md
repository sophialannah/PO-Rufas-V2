# Matriz de equivalência nutricional

| Nutriente | Solver | Avaliador | Unidade | Contexto e evidência |
|---|---|---|---|---|
| MS | Banda em torno da exigência inicial | Desvio zero dentro da banda de exigência agregada | kg MS | Equivalência condicional ao mesmo centro e banda. Precisão da comparação pode divergir. |
| Energia de manutenção | NRC EL de manutenção menos exigência e atividade. NASEM EL total | Oferta específica menos exigência e atividade | Mcal | Forma equivalente no NRC com mesmos insumos. Divergência comprovada no NASEM pelo campo zero. |
| Energia de crescimento | NRC oferta de crescimento menos exigência. NASEM EL total | Oferta específica menos exigência | Mcal | Forma equivalente no NRC com mesmos insumos. Seis folgas negativas NASEM explicadas pelo campo zero. |
| Energia de lactação e total | NRC pisos próprios para lactação e total em lactantes. NASEM EL total | Pisos avaliados para vacas conforme disponibilidade | Mcal | No NRC, lactação inclui gestação e total usa o máximo de ELs. No NASEM, EL líquida calculada fica no campo de lactação, com demanda total no solver. |
| Proteína metabolizável | Piso e teto de PM calculada | Desvio zero fora/dentro codificado pelo intervalo, zero dentro | g | Mesma forma de banda em contexto igual. Peso, TDN e tolerância podem produzir diferenças. |
| Gordura | Teto de teor | Igualdade da margem a zero | % MS | Divergência comprovada. Uma dieta abaixo de 7% passa no teto e pode reprovar no parecer oficial. |
| FDN total | Piso e teto | Desvio zero em relação à banda | % MS | Equivalência de intervalo com as mesmas bases e comparação. |
| FDN de forragem | Piso | Margem não negativa | % MS | Equivalência de forma com as mesmas bases. |
| Cálcio | Piso de oferta | Oferta menos requisito do contexto | g | Revalidar insumos, tolerância e padrão antes de inferir equivalência numérica. |
| Fósforo | Piso de oferta | Oferta menos máximo das duas exigências | g | Revalidar requisitos e tolerância por instância. |
| EM e consumo | EM entra nas conversões de EL | EM é também suprimento para o balanço diário | Mcal | Funções complementares. A oferta modelada e a ingestão medida são grandezas distintas. |

As formas iguais podem divergir quando o solver usa peso médio e o replay agrega funções avaliadas nos pesos individuais. Tolerâncias externas da comparação matemática e testes exatos do parecer podem discordar mesmo no mesmo contexto. Os resíduos observados apontam critérios para revisão. A evidência disponível não determina adequação física ou zootécnica de uma dieta alternativa. [Etapas e fontes da manutenção](88_INVESTIGACAO_ENERGIA_MANUTENCAO.md) · [Evidências por critério](etapa05a/evidencias/consolidado.json).
