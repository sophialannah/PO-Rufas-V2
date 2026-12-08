# Comparação operacional dos três métodos

Foram resolvidos três casos reais do dia 0, com 82, 21 e 84 animais nos currais no momento do pedido. Cada método recebeu o mesmo problema e ponto inicial do curral. Cada projeção usa uma cópia da mesma fotografia de estoque, substitui a dieta de um curral por vez e mantém os demais pedidos observados. Os nove pedidos alternativos tiveram estoque suficiente. As quatro transações originais e o saldo acumulado foram reproduzidos por ingrediente, com erro absoluto inferior a 10⁻⁸ kg MS.

| Caso | SLSQP | Trust-Constr | HiGHS-SLP |
|---|---:|---:|---:|
| Curral 1 | 0,53004653 | 0,09625458 | 0,53004653 |
| Curral 2 | 0,68391998 | 0,67397998 | 0,68391998 |
| Lactação, curral 3 | 3,38509748 | 3,38516374 | 3,45900372 |

Valores por vetor arredondado em USD/animal/dia, independentemente de sua aprovação. Somente SLSQP e Trust-Constr no curral 3 passaram na validação matemática do vetor aplicado. O HiGHS chegou ao limite de iterações no curral 3, com viabilidade bruta e perda após arredondar. A busca discreta não recuperou esse caso. Nenhum dos nove recebeu parecer positivo. Uma execução por método sustenta observação local de tempo, sem inferência de desempenho. [Comparação](etapa04/evidencias/comparacao.csv) · [Balanço acumulado](etapa04/evidencias/balanco-periodo.json).

Na comparação de custos com viabilidade aplicada e estoque, sete resultados ficaram excluídos pela matemática. Sob a política integral, os nove ficaram excluídos e o conjunto comparável ficou vazio.
