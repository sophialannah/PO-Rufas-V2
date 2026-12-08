# Comparação econômica observacional

| Curral | SLSQP bruto | Nativa aplicada | HiGHS bruto | HiGHS processado | HiGHS reparado |
|---|---:|---:|---:|---:|---:|
| Crescimento | 0,051855761 | 0,05185577 | 0,051855761 | 0,05185576 | — |
| Pré-parto | 0,104386666 | 0,10438666 | 0,813764793 | 0,81376483 | — |
| Lactação | 0,359345745 | 0,35934580 | 0,367697464 | 0,36769743 | 0,36769752 |

Valores em USD/animal/dia. Nos pares brutos, o HiGHS empatou numericamente em crescimento. O SLSQP custou menos no pré-parto por 0,70937813 USD (+679,57% para HiGHS) e na lactação por 0,00835172 USD (+2,324%). Após processamento, o primeiro par manteve equivalência econômica prática. No pré-parto, o HiGHS ficou +0,70937817 USD (+679,57%). O SLSQP de lactação perdeu viabilidade no arredondamento, então esse par fica excluído na comparação processada registrada. O reparo do HiGHS elevou seu próprio custo de lactação em 0,00000009 USD/animal/dia. Estoque indisponível e pareceres negativos deixam vazios os conjuntos de comparação operacional e estrita.

As medianas locais por janela ficaram entre 0,0807 e 0,0834 s para a chamada SLSQP e entre 0,2655 e 0,3189 s para o solver HiGHS. São apenas três problemas repetidos. A medição exclui inicialização do subprocesso e diagnóstico de aplicação. O custo HiGHS é hipotético, e os indicadores de leite e crescimento observados pertencem exclusivamente ao motor nativo. [Valores por tentativa](etapa05a/evidencias/1d/comparacao.csv).
