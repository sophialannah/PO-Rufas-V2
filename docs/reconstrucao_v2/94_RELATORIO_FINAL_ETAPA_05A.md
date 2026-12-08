# Relatório final da Etapa 05A para Sophia

| Escopo | Parecer |
|---|---|
| Validade científica do modo observador para o NRC automático estudado | **APTO** |
| Ampliação observacional em cenário controlado, incluindo estoque ativo e novas reformulações | **APTO COM RESSALVAS** |
| Integração com aplicação de dietas alternativas | **NÃO APTO** |

1. O modo observador foi implementado como execução opt-in com replay em subprocesso.
2. A captura foi na chamada minimize do RationOptimizer.attempt_optimization, sob Pen._attempt_formulation.
3. Os 997 arquivos científicos oficiais permanecem inalterados.
4. Nos três horizontes, controle e observador produziram CSVs idênticos byte a byte.
5. As janelas foram de um, três e sete dias.
6. Houve três tentativas por janela, nove observações e três problemas distintos.
7. As três candidatas HiGHS de cada janela eram viáveis no bruto.
8. Duas passaram diretamente ao arredondar.
9. Uma por janela foi recuperada pelo reparo, sempre a mesma instância de lactação.
10. Nenhuma recebeu parecer oficial positivo.
11. No freestall NASEM anterior, o campo de manutenção é zero, enquanto o avaliador subtrai manutenção mais atividade.
12. O mesmo mecanismo afeta o campo de crescimento em dois currais do freestall, sob os três métodos.
13. NASEM usa energia líquida total no solver e o avaliador também consulta campos específicos. NRC pode divergir pelo contexto individual, processamento ou tolerância. A gordura usa teto na formulação e exige margem zero no parecer.
14. Entre os brutos comparáveis, houve empate numérico em crescimento e menor custo SLSQP no pré-parto e lactação. Após processamento, apenas crescimento e pré-parto foram pareados.
15. O SLSQP teve menor tempo mediano nas três janelas desta amostra.
16. Passaram 64 testes acadêmicos e 440 oficiais pertinentes.
17. O HiGHS exclusivo manteve zero chamadas a SLSQP e Trust-Constr.
18. O cenário de animais não exercita estoque ativo. As janelas repetem a formulação inicial. As avaliações alternativas são contrafactuais e os tempos são de uma amostra pequena.
19. O documento de comandos contém execução, conferência, inspeção de resíduos, exportação e retomada.
20. A aplicação de dietas precisa de parecer nutricional operacional justificável, repetição com estoque e compras ativos, novas formulações e confirmação do isolamento e da equivalência nesses cenários. O resultado desta etapa limita-se à observação.

[Comandos e checkpoints](93_TESTES_COMANDOS_E_CHECKPOINTS.md) · [Evidência consolidada](etapa05a/evidencias/consolidado.json) · [Equivalência das saídas](87_EQUIVALENCIA_CONTROLE_OBSERVADOR.md).
