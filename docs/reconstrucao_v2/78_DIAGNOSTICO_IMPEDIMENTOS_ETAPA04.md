# Diagnóstico dos impedimentos

A repetição do freestall recuperou os nove candidatos de referência. O estoque foi suficiente nos nove. As sete exclusões matemáticas têm as causas abaixo. Os JSONs por curral trazem categoria, padrão, vetor inicial, bruto e processado, custos, limites, tolerâncias, resíduos, status e parecer individual.

| Curral | Método | Impedimento matemático |
|---|---|---|
| 1 | SLSQP e HiGHS | PM acima do teto em 375,605695 g após processamento, com violação já presente no bruto |
| 1 | Trust-Constr | Sete pisos de ingrediente, piso de MS em 1,125521 kg e teto de PM em 0,115498 g, já no bruto |
| 2 | SLSQP e HiGHS | PM acima do teto em 14,327659 g, com violação já presente no bruto |
| 2 | Trust-Constr | Sete pisos de ingrediente e teto de PM em 0,000290 g, já no bruto |
| 3 | HiGHS | Piso de PM, 0,000095204 g após arredondar. O bruto passava na tolerância |

A falha em encontrar vetor viável nos currais 1 e 2 é registrada pelo status de cada solver. O filtro de certificado é aplicado ao domínio original antes de autorizar busca de reparo. O ramo da lactação tinha solução viável conhecida e o raio anterior foi insuficiente. As comparações usam as mesmas entradas congeladas, e os campos de avaliação nutricional têm significado próprio. [Evidências por caso](etapa04b/evidencias/comparacao.csv).

As quatro transações reais foram novamente conferidas. Todos os IDs capturados permitiam compra diária de até 1.000 kg MS por ingrediente. A compra no intervalo repôs 112.241,0865347206 kg MS, e quatro currais compartilhavam os estoques. A captura disponível não apresentou ingrediente não comprável, compra diária, perda observada ou insuficiência. Os casos de estoque zero, insuficiente e no limite permanecem ensaios sintéticos da Etapa 04. As 45 instâncias históricas não têm fotografias de estoque equivalentes, portanto seu status operacional fica indisponível. [Captura original](etapa04/freestall-validado/captura/estado.json).
