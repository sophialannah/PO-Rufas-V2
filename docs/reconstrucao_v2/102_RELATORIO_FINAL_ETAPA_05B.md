# Relatório final da Etapa 05B para Sophia

| Escopo | Parecer |
|---|---|
| Modo observador com estoque ativo no freestall estudado | **APTO** |
| Ampliação observacional a outros cenários | **APTO COM RESSALVAS** |
| Aplicação efetiva de dietas alternativas | **NÃO APTO** |
| Finalização como pesquisa comparativa integrada em modo observador | **APTO** |

1. O freestall completo foi executado com o cenário acadêmico de três dias de intervalo de formulação.
2. O FeedManager esteve ativo e registrou 124 colunas por janela.
3. Foram observadas três reposições por compra e sete baixas diárias na janela longa. As compras totalizaram 3.351,35 USD.
4. Os CSVs do controle e observador foram idênticos byte a byte nas duas janelas.
5. Foram simulados um e sete dias em janelas sobrepostas.
6. A janela longa capturou 15 tentativas em nove decisões de curral, distribuídas por três datas.
7. Os 15 problemas foram distintos pela assinatura matemática. As quatro tentativas da janela inicial estão incluídas.
8. As janelas da Etapa 05A repetiram a formulação inicial devido ao intervalo de 30 dias e ao cenário sem gatilho de insuficiência de estoque.
9. Zero HiGHS permaneceram viáveis diretamente após arredondar. Um ficou viável após reparo.
10. Os 15 pedidos hipotéticos eram atendíveis no estoque diário capturado, mas apenas um satisfazia também as restrições matemáticas após processamento e reparo.
11. Nenhuma candidata recebeu aprovação nutricional oficial.
12. Os casos NRC da Etapa 05A e os NASEM do freestall usaram ramos distintos de exigência, restrições e oferta. Compartilham o avaliador.
13. O NASEM zera ofertas específicas de manutenção e crescimento usadas no parecer. A gordura abaixo do teto tem margem positiva, mas o parecer exige zero.
14. É necessária revisão especializada para interpretar essas divergências e estabelecer um critério aceitável de aplicação.
15. O SLSQP apresentou o menor custo no único par elegível com estoque, 3,38509748 ante 3,45900402 USD/animal/dia.
16. O SLSQP teve a menor mediana, 0,0372 s ante 0,1607 s do HiGHS.
17. Passaram 68 testes acadêmicos e 440 oficiais pertinentes.
18. Os 997 arquivos oficiais ficaram intactos e o modo observador preserva o comportamento padrão do motor.
19. Os comandos de execução, consulta e retomada estão no documento 101.
20. Recomenda-se o **caminho C**, encerramento como comparação científica integrada em modo observador.

O caminho A permanece bloqueado pela política estrita. O caminho B, compatibilidade com a seleção nativa, permanece hipótese para revisão técnica e autorização específica, porque compatibilidade com seleção e fallback não certifica adequação nutricional. A aplicação real também exigiria evidência com falta de estoque, perdas e substituições simultâneas. A rodada termina com sete dias e todas as dietas aplicadas foram nativas. [Comandos](101_TESTES_COMANDOS_E_CHECKPOINTS.md) · [Estoque e equivalência](97_VALIDACAO_DINAMICA_CONTROLE_OBSERVADOR.md) · [Parecer nutricional](99_DIAGNOSTICO_AVALIADOR_NUTRICIONAL.md).
