# Instâncias reais ampliadas

Foram capturados três cenários oficiais executados com o motor original, todos `animals_only` e com semente 42. A única mudança de janela nas entradas da Etapa 01B foi estender a data final de 2013:3 para 2013:121. Foram mantidos o intervalo original de 30 dias, a população inicial, as bibliotecas, os preços e as opções de formulação dos respectivos cenários. No NRC, continuam valendo as compatibilizações de alimentos já registradas na Etapa 01B.

| Cenário | Eventos de curral | Tentativas arquivadas | Instâncias novas comparadas |
| --- | ---: | ---: | ---: |
| NRC automático | 15 | 15 | 14 |
| NRC com dieta definida | 15 | 35 | 14 |
| NASEM | 15 | 23 | 14 |
| Total | 45 | 73 | 42 |

As datas observadas foram 01/01, 31/01, 02/03, 01/04 e 01/05 de 2013. Cada cenário acrescentou cinco instâncias GROWING, cinco CLOSE_UP e quatro LAC_COW. Os grupos de crescimento e close-up usam a lista sem o ingrediente 23 e com o 95. O grupo de lactação usa 23 e não usa 95. Na referência NASEM, aparecem também 301 e 302. Bezerros seguem outro caminho de dieta e não entram na comparação de SLSQP. O agrupamento GROWING_AND_CLOSE_UP não ocorreu nesse cenário.

O protocolo usa a última tentativa de cada evento de curral, inclusive falhas, para alinhar solução, decisão de fallback e contexto de avaliação. As tentativas intermediárias estão nas telemetrias, mas não contam como eventos independentes. A chave SHA-256 inclui os dados do problema e ignora apenas o vetor inicial. As três instâncias históricas de lactação coincidiram com problemas já congelados e foram excluídas da contagem de novas instâncias. O catálogo registra o critério para cada evento.

Cada cenário teve um controle executado sem instrumentação e uma execução instrumentada. Os CSVs científicos dos pares coincidiram byte a byte. As 42 instâncias representam categorias, datas, exigências e regimes de viabilidade diferentes, concentrados em uma fazenda de referência, três configurações e uma semente. Não sustentam uma generalização para todas as fazendas.

[Catálogo](etapa02b/catalogo.json) · [Hashes dos controles e quantidades](etapa02b/capturas-verificadas.json) · [Telemetria NRC automático](etapa02b/cenarios/nrc-automatico/captura/telemetria.json) · [Telemetria NRC definido](etapa02b/cenarios/nrc/captura/telemetria.json) · [Telemetria NASEM](etapa02b/cenarios/nasem/captura/telemetria.json)
