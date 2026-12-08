# Referências oficiais NRC e NASEM

`NutrientStandard` declara NRC e NASEM. A chave `nutrient_standard` da configuração seleciona a calculadora de exigências e o catálogo usado por `AvailableFeedsBuilder`. Os IDs da lista global e das dietas de cada grupo precisam existir na biblioteca selecionada. Os limites de energia NRC são separados em manutenção/atividade e crescimento, e, na lactação, total e lactação/gestação. O NASEM usa uma energia líquida agregada em ambos os grupos. Os callbacks comuns de DMI, proteína, fibra, gordura e minerais são mantidos. O SLSQP resolve ambos os padrões. O pós-processamento nutricional verifica as ofertas geradas no padrão escolhido e aplica critérios próprios.

A primeira tentativa de trocar só o padrão rejeitou os IDs 301 e 302, que constam no cenário Midwest NASEM e não existem no catálogo NRC. Para a referência NRC, uma cópia do cenário omite apenas esses IDs incompatíveis, e as participações dos ingredientes retidos são multiplicadas por 100 dividido pela soma retida, preservando as proporções relativas. Preços, limites físicos intrínsecos dos ingredientes retidos, tolerâncias, população inicial e código científico foram preservados. Esta adaptação altera a dieta disponível. [Falha documentada](etapa01b/nrc-controle/execucao.log) · [Cópia NRC](etapa01b/nrc-controle-validado/feed.json)

| Referência, semente 42, três dias | NRC compatível | NASEM original |
| --- | ---: | ---: |
| Tentativas | 7 | 3 |
| Sucesso do solver | 0 | 1 |
| Currais adultos com dieta definida aplicada como fallback | 3 | 2 |
| Leite exportado (kg) | 9.525,180861 | 9.659,505301 |

Esses resultados pertencem a cenários separados. O NRC com dieta definida rodou até o fim porque a estratégia configurada permite uma dieta alternativa quando a formulação falha. Uma terceira referência habilitou a formulação automática nativa em uma cópia da entrada animal NRC, com `ration.user_input=false`. Ela preservou preços, composição e tolerâncias. As três chamadas NRC convergiram e suas dietas foram selecionadas. A saída de captura igualou a saída de controle byte a byte. O leite exportado somou 9.659,505301 kg. Essa formulação usa limites efetivos diferentes da referência com dieta definida. [Controle automático NRC](etapa01b/nrc-controle-automatico/saida.csv) · [Telemetria](etapa01b/nrc-captura-automatico/telemetria.json)

Use NRC automático inicialmente para a comparação de métodos voltada à pergunta histórica do professor, pois há uma instância convergente e o padrão é o mesmo do trabalho anterior. Use NASEM em uma trilha independente para verificar generalidade. As duas referências NRC são da V2 e usam entradas compatibilizadas. [Controle NRC](etapa01b/nrc-controle-validado/saida.csv) · [Controle NASEM](etapa01b/nasem-controle-validado/saida.csv)
