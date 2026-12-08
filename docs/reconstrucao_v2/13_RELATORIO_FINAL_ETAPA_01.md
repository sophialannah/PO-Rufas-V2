# Relatório final da Etapa 01 para Sophia

**Situação: pendente para iniciar a Etapa 02.** A árvore oficial foi autenticada e a referência curta executou sem erros. A revisão histórica exata permanece sem comprovação, a suíte registrou duas falhas ambientais no Windows e há lacunas na telemetria de cada tentativa do solver.

| Pergunta | Resposta |
| --- | --- |
| O RuFaS original está completo? | Sim para a árvore rastreada. Os 997 arquivos coincidem por caminho, modo e ID de blob com a árvore pública de `1f133a85fda92f3642a8b61fc610f04617b27068`. O Git passou na verificação de integridade. |
| Havia arquivos originais ausentes no anterior? | Em relação ao candidato histórico, seis caminhos faltavam na importação inicial e quatro permanecem ausentes no HEAD anterior. O candidato é compatível com a evidência, mas há outras revisões com o mesmo número de conteúdos coincidentes. |
| Quais arquivos foram modificados? | Sete no inicial e 18 no HEAD, incluindo composição NASEM, testes, validação nutricional, manejo de animais, estoque e metadados. As listas e hashes estão nos documentos 02 e 03. |
| As diferenças podem influenciar o resultado? | Sim. O arquivo de composição pode afetar cenários NASEM que o leem. Avaliação, tetos minerais, estratégia de inicialização e contabilização de estoque podem alterar aprovação, dieta e custo. A contribuição de cada fator ao custo anual ainda exige ensaio controlado. |
| Qual o modelo original? | Minimiza a soma de preço de compra por kg MS vezes a quantidade de cada ingrediente sujeita aos limites de inclusão e restrições de DMI, energia, proteína, fibra, gordura e minerais. SLSQP é o método chamado no código. |
| Quais restrições são não lineares? | Energia NRC e NASEM e proteína em geral. As razões de fibra e gordura admitem desigualdades lineares equivalentes para DMI positiva. |
| HiGHS pode resolver o mesmo problema diretamente como PL? | Somente se forem demonstradas condições que reduzam todas as não linearidades naquele domínio. Para o problema geral, PL sequencial com HiGHS emprega aproximações e exige checagem no modelo original. |
| Qual método usar como referência? | SLSQP, por executar o modelo nativo. A escolha de um método alternativo fica condicionada à robustez e à viabilidade verificadas nas mesmas instâncias. |
| Quais resultados foram obtidos? | A referência NASEM de três dias registrou 187 animais por dia, 9.659,505301 kg de leite e custo valorado da dieta de 325,532334 UM para o rebanho no dia zero. Os números anuais anteriores foram conferidos como evidência histórica. |
| O que falta para a aprovação? | Consolidar a proveniência da importação histórica ou aceitar a incerteza documentada, avaliar a suíte E2E e obter telemetria de resíduos/iterações, além de ampliar a conferência das equações que geram os requisitos por categoria e de toda a cadeia diária. |

A nova implementação deve aguardar a revisão da Etapa 01. Os resultados anuais controlados mostram uma diferença de 0,12493554% no custo estimado e incluem tetos minerais adicionais e ajustes no protocolo. Eles sustentam a comparação daquele cenário. Uma conclusão sobre superioridade matemática exige comparar os métodos no mesmo problema e avaliar os vetores obtidos nas funções originais.

[Parecer posterior da Etapa 01B](24_RELATORIO_FINAL_ETAPA_01B.md)
