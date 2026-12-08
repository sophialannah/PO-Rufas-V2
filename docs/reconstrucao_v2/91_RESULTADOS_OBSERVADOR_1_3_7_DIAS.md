# Resultados de 1, 3 e 7 dias

| Janela | Otimizações | Problemas distintos | HiGHS bruto | Viáveis ao arredondar | Recuperados | Pareceres positivos |
|---|---:|---:|---:|---:|---:|---:|
| 1 dia | 3 | 3 | 3 | 2 | 1 | 0 |
| 3 dias | 3 | 3 | 3 | 2 | 1 | 0 |
| 7 dias | 3 | 3 | 3 | 2 | 1 | 0 |

As janelas repetem as mesmas três instâncias do dia 2013-01-01. Os currais de crescimento, pré-parto e lactação tinham 82, 20 e 76 animais na formulação. O intervalo configurado de 30 dias e a ausência de gatilho por falta de alimentação fizeram com que os dias adicionais medissem continuidade e interferência, sem novas otimizações. O curral de bezerros recebe manejo próprio. O motor agenda formulação por intervalo e também pode reformular ao repor alimentação insuficiente quando o módulo de estoque está ativo.

Em cada janela houve uma convergência HiGHS e duas paradas pelo limite, ambas com candidata bruta viável. Uma delas passou direto após arredondamento e a outra passou após reparo. Houve zero falhas de restauração, zero certificados de inviabilidade e zero erros ou timeouts de processo alternativo. Estoque não avaliável nesse cenário. [Consolidado](etapa05a/evidencias/consolidado.json).
