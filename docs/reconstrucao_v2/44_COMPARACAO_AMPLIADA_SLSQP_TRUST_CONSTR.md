# Comparação ampliada

Foram usados os mesmos vetores iniciais, limites, preços, composições, requisitos e callbacks para ambos os métodos em cada uma das instâncias. O protocolo fez um aquecimento por método e cinco repetições medidas, alternando a ordem. O replay SLSQP foi confrontado com a tentativa final observada na simulação antes de aceitar a comparação. Nenhum parâmetro científico foi modificado.

As tabelas distinguem sucesso, viabilidade bruta, viabilidade após arredondamento a seis casas e disponibilidade de parecer no contexto individual. As comparações de custo usam exclusivamente os pares viáveis na representação declarada. O custo da dieta nativa selecionada ou aplicada aparece em colunas separadas. O Trust-Constr permaneceu fora do simulador. Seus pareceres são avaliações contrafactuais.

O resumo por instância mostra resíduos máximos por unidade e mediana do solver. O arquivo por categoria também agrega tempo e dispersão. Os resultados completos preservam os vetores, oferta representativa, limites, iterações, avisos e status de cada repetição, além dos resíduos dos vetores brutos, arredondados e da dieta aplicada.

No NRC automático, 12 dos 14 problemas tiveram duas soluções brutas viáveis. Trust-Constr teve menor custo em oito e SLSQP em quatro, usando a margem econômica de 10⁻⁶ USD/animal/dia. A maior vantagem do Trust-Constr foi 0,0007352114 USD/animal/dia. Depois de arredondar, restaram 11 pares viáveis, com sete menores custos Trust-Constr e quatro SLSQP. A mediana das medianas de solver nesse cenário foi 0,03255 s para SLSQP e 0,08864 s para Trust-Constr. Assim, o NRC automático da Etapa 02A e os 14 casos novos observam comportamentos distintos sob a mesma formulação geral.

| Cenário | Instâncias | Método | Convergiu | Viável bruto | Viável arredondado | Mediana das medianas do solver |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| NRC automático | 14 | SLSQP | 12 | 12 | 11 | 0,03255 s |
| NRC automático | 14 | Trust-Constr | 12 | 12 | 12 | 0,08864 s |
| NRC com dieta definida | 14 | SLSQP | 0 | 0 | 0 | 0,11171 s |
| NRC com dieta definida | 14 | Trust-Constr | 0 | 0 | 0 | 4,35361 s |
| NASEM | 14 | SLSQP | 0 | 0 | 0 | 0,07165 s |
| NASEM | 14 | Trust-Constr | 0 | 0 | 0 | 5,61983 s |

Quatro das novas instâncias NRC com dieta definida têm certificado de inviabilidade por cálcio. Nos demais problemas sem solução, não foi encontrado vetor viável e a auditoria não demonstrou inviabilidade. O caso NASEM viável da Etapa 02A continua válido e foi excluído da contagem de instâncias novas.

Das 42 seleções nativas, 12 foram soluções do SLSQP, 28 foram dietas declaradas e duas retiveram dieta anterior. Reproduzimos os 40 pareceres das chamadas que aplicaram dieta, com zero aprovações e diferença de replay de no máximo 4,55×10⁻¹³ no valor de cada campo, nas unidades originais. Foram reavaliadas também 74 candidatas arredondadas com quantidades físicas e contexto individual disponível, 40 de SLSQP e 34 de Trust-Constr. Nenhuma recebeu aprovação. Quatro candidatas pertenciam a eventos sem nova aplicação observada e seis vetores Trust-Constr não tinham quantidades físicas válidas. Todos esses casos permanecem no registro matemático.

[Resumo por instância](etapa02b/resumo.csv) · [Estatísticas por categoria](etapa02b/agregados.csv) · [Comparações de custo](etapa02b/agregados.json) · [Pareceres contrafactuais](etapa02b/pareceres-candidatas.json) · [Resultados completos](etapa02b/resultados.json)
