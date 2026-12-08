# Validação do custo original

`RationConfig` copia `feed.purchase_cost` em `price_list`. `AvailableFeedsBuilder` usa `purchased_feed_cost` da configuração. O schema `RUFAS/input/metadata/properties/default.json` identifica USD/kg MS para esse preço. Com (x_i) em kg MS por animal por dia, `float(sum(np.multiply(decision_vector, ration_config.price_list)))` retorna USD/animal/dia. A expressão não tem um fator de conversão interno. Para quantidade natural (y_i) e fração seca (f_i), use (x_i=f_i y_i). O preço por kg natural equivalente é (f_i c_i).

| Vetor auditado | Custo SciPy (USD/animal/dia) | Soma decimal independente | Soma − SciPy |
| --- | ---: | ---: | ---: |
| NASEM bruto | 3,3268631720457162 | 3,3268631720457159304 | −2,696×10⁻¹⁶ |
| NRC bruto, última tentativa falha | 3,9888671870128714 | 3,988867187012871245 | −1,55×10⁻¹⁶ |
| NRC automático bruto | 0,35934574532405195 | 0,3593457453240519682330072261 | +1,8233×10⁻¹⁷ |

A soma decimal usa as representações decimais dos dados registrados, multiplicando ingrediente por ingrediente. A dieta NASEM arredondada vale 3,32686342 USD por animal por dia. Com 76 animais durante a chamada, a valoração é 252,841620 USD no instante da formulação para esse curral. O relatório diário conta 77 lactantes no dia zero. A variação de população entre formulação e relatório explica a diferença entre os multiplicadores, e o total de 325,532334 do dia zero na Etapa 01 agrega todos os currais no horário do relatório. [Parcelas NASEM](etapa01b/custo-nasem.csv) · [Parcelas NRC](etapa01b/custo-nrc.csv)

Em uma simulação completa, `FeedManager.purchase_feed` usa quantidade comprada vezes preço e registra despesa no evento de compra. Dieta formulada, oferta aplicada, alimento realmente consumido e aquisição podem divergir por estoque, sobras e manejo. Custo do rebanho por dia requer somar os currais com a população do momento do indicador. Custo acumulado requer somar o mesmo indicador ao longo dos dias. Receita, estoque valorizado e despesas de aquisição têm fluxos próprios.
