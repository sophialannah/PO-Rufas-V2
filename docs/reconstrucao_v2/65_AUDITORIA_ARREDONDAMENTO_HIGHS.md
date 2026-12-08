# Auditoria do arredondamento

Foram reabertos 45 modelos com 135 resultados arquivados. Cinco vetores passaram nas restrições originais antes do arredondamento a seis casas em kg MS e reprovaram depois. A inviabilidade é aferida com a tolerância de 10⁻⁶ na unidade do residual.

| Instância NRC | Método | Restrição ativa | Violação após arredondamento |
|---|---|---|---:|
| nrc-automatico | SLSQP | Limite superior de MS | 1,0203944 × 10⁻⁶ kg |
| nrc-automatico | HiGHS | Limite inferior de PM | 0,000225046 g |
| 2013-01-31 curral 3 | HiGHS | Limite inferior de PM | 0,000019311 g |
| 2013-04-01 curral 3 | SLSQP | Limite inferior de PM | 0,000269158 g |
| 2013-04-01 curral 3 | HiGHS | Limite inferior de PM | 0,000160962 g |

Em um limite superior de 2 kg MS, 0,9999996 + 1,0000004 = 2. Se os valores forem 0,9999996 e 1,0000005, pequenos erros de representação e arredondamento nos termos influenciam o residual. Um caso de cruzamento sem empate é 0,6666666 + 0,6666666 + 0,6666666 = 1,9999998 antes do arredondamento e 2,000001 após. Na PM, a mudança é propagada pelo callback nutricional original, com suas unidades e dependências. Os resíduos, IDs, quantidade relativa ao limite, custos e vetores constam na [auditoria por dieta](etapa04/evidencias/arredondamento.json).
