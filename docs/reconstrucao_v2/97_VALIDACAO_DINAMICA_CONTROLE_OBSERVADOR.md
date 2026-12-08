# Validação dinâmica do controle e observador

| Janela | Colunas | Linhas | Tentativas | Problemas únicos | Igualdade |
|---|---:|---:|---:|---:|---|
| 1 dia | 2.127 | 100 | 4 | 4 | Valores, ordem, bytes e SHA-256 idênticos |
| 7 dias | 2.139 | 711 | 15 | 15 | Valores, ordem, bytes e SHA-256 idênticos |

A comparação cobre todas as colunas científicas, incluindo 124 do FeedManager, rações, indicadores biológicos e valores de compra. Logs, tempos computacionais e arquivos exclusivos de telemetria ficam em artefatos separados. O observador registra nove decisões de curral na janela longa, uma de resultado SLSQP e oito de dieta definida pelo usuário em fallback nativo. Tentativas intermediárias e a dieta final do grupo são campos distintos.

Em sete dias, houve três reposições por compra de 11.224,109, 9.628,119 e 8.720,328 kg MS, por **3.351,35 USD** ao todo. As baixas totalizaram 22.565,445 kg MS. Não houve compra diária positiva, colheita para o armazenamento ou perda de estoque registrada no período. O saldo por ingrediente foi reconciliado como estoque inicial + movimentos − baixas, com erro absoluto máximo de 9,10 × 10⁻¹³ kg MS. Os custos de compra calculados pela captura foram confrontados com os campos de despesa do CSV de controle.

Cada replay mantém os demais currais e avalia isoladamente a substituição de um curral na fotografia do pedido diário, após a programação nativa de compras. As 15 candidatas tiveram pedido atendível nesse estado. As avaliações não provam compra antecipada de uma trajetória HiGHS, atendimento simultâneo de várias candidatas ou equivalência sob escassez. O saldo imediatamente antes e depois das reformulações é uma captura separada. As reformulações observadas já satisfizeram a meta, de modo que a rodada terminou com sete dias. [Equivalência](etapa05b/resultados/7d/equivalencia.json) · [Balanço](etapa05b/resultados/7d/estoque.json) · [Captura](etapa05b/resultados/7d/captura/estado.json).
