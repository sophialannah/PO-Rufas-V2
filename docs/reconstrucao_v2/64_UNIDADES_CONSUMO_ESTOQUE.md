# Unidades de consumo e estoque

O vetor x contém kg de matéria seca (MS) por animal por dia, por ingrediente. O teor de MS é um percentual da massa natural (MN). Multiplica-se MN pelo teor dividido por 100 e faz-se a operação inversa para recuperar MN. Exemplo com 5 kg MN a 30% MS, resultando em 1,5 kg MS ou 0,0015 t MS. Para retornar à massa natural, calcula-se 1,5 / 0,30 = 5 kg MN.

O pedido original por ingrediente é Qᵢ = Σₚ Nₚ xₚᵢ, usando a população Nₚ no momento do pedido. Três animais a 1,5 kg MS e dois a 0,25 kg MS pedem juntos 5 kg MS. Baixas, compras e saldos usam kg MS. A dedução original admite um residual de até 0,001 kg MS e pode pular um lote nessa faixa. Pedido e baixa são quantidades simuladas, enquanto ingestão física exigiria medição.

A comparação oficial preserva as tolerâncias por unidade da validação da Etapa 03. Proteína e minerais podem aparecer em g, energia em Mcal e critérios de concentração em pontos percentuais. Cada residual deve ser lido com sua unidade.
