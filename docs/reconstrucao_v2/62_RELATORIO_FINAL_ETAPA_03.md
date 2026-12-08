# Parecer final da Etapa 03 para Sophia

**APTO COM RESSALVAS para preparar o protocolo de integração.** A substituição em operação continua condicionada ao teste de estoque, à política de aceitação após arredondamento e ao tratamento do parecer nutricional negativo.

Foi implementado um algoritmo acadêmico SLP exclusivo, separado do motor oficial. Ele minimiza o custo original em USD/animal/dia, utiliza HiGHS em subproblemas lineares e avalia as candidatas nos callbacks nutricionais originais. O método não usa as soluções dos comparadores para iniciar ou terminar a busca.

O LP elástico usa folgas normalizadas para restaurar a viabilidade. Depois, a fase de custo só aceita ganho com a candidata verificada. As derivadas unilaterais permanecem na assinatura local de TDN e os cruzamentos demandam avaliação integral. O raio adapta-se ao resultado observado. Uma saída viável pode ser preservada após estagnação ou fim de orçamento. A classificação local exige também um pequeno passo previsto, ganho baixo, raio suficiente e derivadas estáveis. Esse protocolo não certifica o ótimo global.

A árvore oficial permanece idêntica ao commit de referência. O material da etapa está em `po_rufas_v2/slp.py`, `po_rufas_v2/etapa03.py`, `academic_tests/test_slp.py` e `docs/reconstrucao_v2/etapa03/`. O Experimento B permanece separado. Qualquer plano de integração deve validar atendimento de estoque e definir critérios operacionais para dietas arredondadas e parecer negativo.

Nos 45 problemas distintos, cada método obteve 14 vetores brutos viáveis. Depois de arredondar, foram 12 para SLSQP, 14 para Trust-Constr e 11 para SLP. O SLP registrou nove convergências locais e cinco dietas brutas viáveis sem convergência demonstrada. Os demais casos foram 13 certificados de inviabilidade e 18 falhas de restauração. Os resultados finais com parecer disponível tiveram zero aprovações em todos os métodos.

No NRC automático inicial, os custos brutos foram 0,359345745324 para SLSQP, 0,938800501959 para Trust-Constr e 0,367697463989 para SLP, em USD/animal/dia. No corpus completo, o SLP custou menos que o SLSQP em oito dos 14 pares brutos considerados viáveis pela margem comum e custou mais em quatro. Duas diferenças ficaram na faixa de equivalência. O SLSQP teve a menor mediana agregada de tempo de solver. No SLP exclusivo, as chamadas aos dois comparadores foram zero.

Passaram 45 testes acadêmicos e 8.404 testes oficiais. A falha oficial de privilégio do symlink no Windows permanece documentada. Os 997 arquivos oficiais foram comparados e ficaram intactos.

[Resultados científicos](56_COMPARACAO_SLSQP_TRUST_CONSTR_HIGHS.md) · [Comandos](59_COMANDOS_DE_EXECUCAO_HIGHS.md) · [Explicação para o professor](61_EXPLICACAO_MATEMATICA_PARA_PROFESSOR.md) · [Acompanhamento](etapa03/ACOMPANHAMENTO.md)
