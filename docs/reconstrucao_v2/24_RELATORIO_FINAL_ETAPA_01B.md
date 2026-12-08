# Parecer final da Etapa 01B

**APTO COM RESSALVAS para iniciar o Experimento A da Etapa 02.** A árvore oficial permanece íntegra. Há três referências curtas sem alteração científica, três replays de instâncias reais e prova de que a captura preservou as saídas científicas dos cenários testados. O Experimento B continua condicionado ao aceite do A. A diferença E2E em dejetos limita conclusões integradas sobre o perfil freestall.

| Questão | Resultado |
| --- | --- |
| Arquivos ausentes | Na importação faltavam o workflow combinado, o utilitário de insumos de rebanho, dois textos de licença, o marcador `.keep` e o filtro CSV. O HEAD acadêmico recuperou as licenças com blobs diferentes. A matriz inclui os arquivos modificados. |
| Evidência de influência | Há um mecanismo comprovável de perda de exportação pelo filtro e de mudança de automação pelo workflow. A auditoria não isolou efeito desses arquivos no custo histórico. A composição NASEM difere apenas por quebra de linha. A revisão exata da importação segue indeterminada. |
| Formulação exata | Minimização de (c^\top x) em matéria seca com limites de inclusão e funções por padrão e categoria. O método original é SLSQP. |
| Lineares | Preço, inclusão, DMI, Ca e P são lineares ou afins em (x). |
| Não lineares | Energia NRC, energia NASEM e proteína metabolizável em geral. |
| Transformáveis exatamente | As quatro linhas percentuais de FDN, FDN da forragem e gordura são equivalentes a desigualdades afins sob DMI positiva. |
| HiGHS | Justificável para relaxações e subproblemas lineares, ou quando a equivalência integral for demonstrada. Uma PL local não preserva automaticamente a viabilidade original. |
| Padrão inicial | NRC automático, pela existência de instância nativa convergente e pela continuidade com o padrão histórico. NASEM deve seguir em trilha separada. |
| Custo | A soma decimal do vetor NASEM retornou 3,3268631720457159304 USD/animal/dia. A diferença da soma para o SciPy foi −2,696×10⁻¹⁶. |
| Reprodução isolada | NASEM e as duas instâncias NRC repetiram os vetores e resíduos capturados. O NRC automático e o NASEM convergiram. O NRC com dieta definida reproduziu a tentativa falha. |
| Testes executados | 8.404 passaram, um symlink falhou por privilégio e nenhum foi pulado na suíte UTF-8. Nos E2E oficiais, 11 domínios passaram e Manure em freestall divergiu. |
| Método alternativo | Comparar primeiro com um método de programação não linear que reutilize os callbacks originais, como `trust-constr` em regiões suficientemente regulares. Avaliar PL sequencial com HiGHS separadamente, com verificação original a cada candidata aceita. |
| Limitações restantes | A origem acadêmica exata é incerta. As referências NRC adaptadas têm condições distintas das do NASEM e do cenário acadêmico histórico. A captura de avaliação oficial é da dieta aplicada. O anexo apresenta os ramos implementados das exigências e 120 exemplos numéricos das funções observadas nas seis classes. Os ramos fora das referências ainda não têm exemplos executados correspondentes. |

O aceite do Experimento A requer viabilidade nos callbacks originais, clareza sobre arredondamento e registro independente de convergência, avaliação nutricional e dieta aplicada. A economia financeira não substitui esses critérios. [Protocolo](22_PROTOCOLO_COMPARACAO_CIENTIFICA.md) · [Testes](15_VALIDACAO_TESTES_E2E.md) · [Replay](19_INSTANCIA_MATEMATICA_REPRODUZIVEL.md)
