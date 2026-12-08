# Relatório final da Etapa 04B para Sophia

**Experimentação em modo observador: APTO COM RESSALVAS.** Autorizar somente um ensaio curto, isolado e com verificação da equivalência das saídas nativas. O contrato isolado foi testado. O modo observador permanece desativado.

**Integração com aplicação de dietas: NÃO APTO.** A reparação resolveu a perda de viabilidade de lactação, mas a política estrita continuou sem candidatos autorizados.

1. Seis rejeições matemáticas vieram de vetores já inviáveis no bruto. Teto de PM, pisos de ingredientes e piso de MS explicam os resíduos. A sétima veio da perda de viabilidade da PM ao arredondar o HiGHS de lactação.
2. A dieta de lactação foi recuperada em cinco passos de 1 mg de MS na grade aplicada. O resultado obedeceu às equações e aos limites originais.
3. Foi acrescentada a seleção da melhor candidata da trajetória HiGHS que permanece viável ao arredondar e uma reparação discreta limitada, com movimentos coordenados. O núcleo da trajetória permaneceu o de referência.
4. Nos 45 históricos, as duas variantes elevaram de 11 para 14 os vetores HiGHS processados viáveis. No freestall, cada variante recuperou a lactação e os dois outros currais continuaram sem candidata viável.
5. O avaliador rejeitou margem positiva sob o teto de gordura, além de registrar déficits de energia e desvios de PM e MS.
6. A gordura contribuiu nas nove rejeições de referência. Também ocorreram outros critérios em todas as nove.
7. O replay identificou déficits de manutenção nos nove casos e de crescimento em seis. A inferência vale para as equações e os contextos analisados, sem comprovação de efeito zootécnico real.
8. Recomenda-se B como filtro matemático inicial, conferência obrigatória de estoque e política C como regra de liberação. Parecer negativo ou indisponível bloqueia e segue à revisão.
9. O reparo de lactação custou mais 0,00000030 USD/animal/dia do que seu vetor processado rejeitado. Entre as alternativas matematicamente comparáveis com estoque, o SLSQP ficou com o menor custo local. Nenhuma dieta pôde ser comparada como liberada estritamente.
10. Passaram 60 testes acadêmicos e 440 oficiais pertinentes.
11. Os 997 arquivos oficiais continuam idênticos ao HEAD de referência.
12. O HiGHS exclusivo permaneceu independente, com seleção a partir da própria trajetória e reparo que usa somente os callbacks.
13. O ensaio observacional isolado recebe parecer favorável com ressalvas, sujeito à revisão e ao controle de efeitos.
14. A aplicação real de dietas alternativas continua bloqueada.
15. Permanecem pareceres negativos, dois currais sem solução matemática encontrada, ausência de capturas reais de falta de estoque e necessidade de validação do isolamento durante um futuro ensaio controlado.

A rodada usou 48 instâncias e 240 avaliações, com 45 casos retrospectivos e três de desenvolvimento operacional. A busca discreta tem poda e orçamento e a seleção robusta depende dos candidatos visitados. Nenhum resultado foi apresentado como prova global de ótimo. [Validação final](82_VALIDACAO_COMPARATIVA_FINAL.md) · [Modo observador](83_ESPECIFICACAO_MODO_OBSERVADOR.md) · [Comandos e retomada](84_TESTES_COMANDOS_E_CHECKPOINTS.md).
