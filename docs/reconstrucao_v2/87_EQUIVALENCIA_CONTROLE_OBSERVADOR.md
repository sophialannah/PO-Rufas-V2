# Equivalência do controle e do observador

O cenário NRC automático parte do mesmo rebanho, clima, preços e biblioteca de ingredientes. Usa a inicialização com semente habilitada e PYTHONHASHSEED=0 para os dois processos. A configuração muda apenas a data final entre janelas. As duas execuções de cada janela usam a mesma configuração científica, com destinos próprios.

| Dias | Colunas | Linhas de dados | Valores, ordem e SHA-256 |
|---|---:|---:|---|
| 1 | 889 | 91 | Idênticos |
| 3 | 890 | 275 | Idênticos |
| 7 | 900 | 647 | Idênticos |

O cotejo cobre todo o CSV observado, sem exclusão de colunas. Inclui rações por animal e por curral, totais diários do pedido, leite, pesos, indicadores de crescimento, população e reprodução disponíveis. Logs, tempos do solver, caminhos de saída, manifesto e JSONs exclusivos do observador ficam fora por definição. O cenário animals_only não contém transações de armazém ou uma série de despesas de aquisição. O motor trata o atendimento como comprado por convenção nesse modo. Os indicadores de emissões de compras presentes no CSV foram comparados. O custo de formulação em evidência é preço vezes quantidade da dieta, e não um fluxo de caixa. A Etapa 04 fornece evidência separada de quatro transações reais num cenário com FeedManager ativo.

Uma diferença de valor científico faz a comparação falhar antes da ampliação. O CSV de cada controle e captura permanece disponível com os hashes. [1 dia](etapa05a/evidencias/1d/equivalencia.json) · [3 dias](etapa05a/evidencias/3d/equivalencia.json) · [7 dias](etapa05a/evidencias/7d/equivalencia.json).
