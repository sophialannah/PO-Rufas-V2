# Validação comparativa final

Foram reexecutados três problemas do freestall e 45 históricos, com cinco estratégias por problema e 240 registros. Três históricos eram casos de desenvolvimento previamente definidos na Etapa 03. Os outros 42 mantiveram o rótulo de validação, com os mesmos parâmetros em toda a rodada. Como o corpus já havia sido estudado, essa avaliação é retrospectiva e não constitui uma validação prospectiva cega.

| Estratégia | Brutas viáveis, histórico | Processadas viáveis, histórico | Processadas viáveis, 42 de validação | Processadas viáveis, freestall |
|---|---:|---:|---:|---:|
| SLSQP | 14 | 12 | 11 | 1 |
| Trust-Constr | 14 | 14 | 12 | 1 |
| HiGHS original | 14 | 11 | 10 | 0 |
| HiGHS seleção robusta | 14 | 14 | 12 | 1 |
| HiGHS com reparação | 14 | 14 | 12 | 1 |

A reparação recuperou três saídas históricas de HiGHS e uma de lactação no freestall. Os dois modos aprimorados tiveram cinco vetores processados históricos viáveis sem convergência da trajetória e um operacional cada. Nenhuma estratégia obteve parecer positivo. As 15 projeções do freestall tiveram estoque suficiente, e as instâncias históricas ficaram com estoque indisponível para avaliação. Os dois currais sem candidata viável continuam como impedimento.

Na lactação, as alternativas matematicamente comparáveis com estoque custaram 3,38509748 (SLSQP), 3,38516374 (Trust-Constr), 3,45900402 (HiGHS reparado) e 3,46193999 (seleção robusta), em USD/animal/dia. As comparações históricas matemáticas estão disponíveis por instância. Pela política estrita, o conjunto econômico está vazio. O tempo de solver foi medido em uma repetição por caso após aquecimento. As variantes compartilham a trajetória HiGHS, e o tempo do reparo bem-sucedido é informado à parte. [Resumo, custos e tempos](etapa04b/evidencias/resumo.json) · [CSV](etapa04b/evidencias/comparacao.csv).
