# Relatório final da Etapa 02A para Sophia

**Parecer: APTO COM RESSALVAS para concluir o Experimento A.** O pacote acadêmico reproduz o SLSQP, executa Trust-Constr na mesma formulação e valida os vetores independentemente. A aprovação do ensaio não autoriza usar o Trust-Constr como substituto na simulação. Os arquivos oficiais permaneceram idênticos ao commit `1f133a85fda92f3642a8b61fc610f04617b27068`. O código novo está em `po_rufas_v2/`, os testes em `academic_tests/` e as evidências em `docs/reconstrucao_v2/etapa02a/`.

| Instância | SLSQP (USD/animal/dia) | Trust-Constr (USD/animal/dia) | Conclusão |
| --- | ---: | ---: | --- |
| NRC automático | 0,359345745324 | 0,938800501959 | Ambos brutos passam na margem externa. SLSQP tem custo 0,579454756635 menor. Após arredondar, o SLSQP ultrapassa por pouco a margem de DMI. |
| NRC com dieta definida | 3,988867187013 | 4,203848078824 | Ambos falharam. O máximo Ca possível na caixa fica 18,71 g abaixo do requisito. |
| NASEM | 3,326863172046 | 3,327117609948 | Ambos convergiram e passam na margem externa, inclusive após arredondar. SLSQP tem custo 0,000254437902 menor. |

Nenhum vetor obteve parecer nutricional representativo positivo. SLSQP foi mais rápido pela mediana das cinco repetições em todos os cenários. As duas diferenças de custo entre pares viáveis excederam 10⁻⁶ USD/animal/dia. No NRC automático há evidência de sensibilidade ao ponto inicial e de término Trust-Constr próximo à descontinuidade de TDN. Isso não sustenta uma alegação de múltiplos mínimos ou de ótimo global. HiGHS sequencial é justificável como estudo posterior de subproblemas, com teste dos vetores nas funções originais.

Passaram 20 testes acadêmicos e 8.404 oficiais. A falha de symlink do Windows continua registrada. A recomparação de arquivos E2E reproduziu a diferença preexistente em freestall. As conclusões científicas estão limitadas a três capturas de currais lactantes, à avaliação representativa com médias e ao ambiente executado. Uma estratégia de manejo precisa tratar o efeito do arredondamento e do parecer nutricional original antes de ser candidata a integração.

[Resultados e tempos](30_EXPERIMENTO_A_RESULTADOS.md) · [Convergência](31_ANALISE_DE_CONVERGENCIA.md) · [Comandos de terminal](34_COMANDOS_DE_EXECUCAO.md) · [Explicação para o professor](36_EXPLICACAO_MATEMATICA_PARA_PROFESSOR.md)
