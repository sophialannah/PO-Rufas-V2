# Relatório final da Etapa 04 para Sophia

**Parecer científico: NÃO APTO para iniciar o Experimento B.** A validação isolada foi concluída. Entre os nove candidatos com estoque conferido, dois passaram nas restrições matemáticas aplicadas e nenhum recebeu parecer original positivo. A regra de revisão recomendada para os pareceres negativos precisa ser aprovada e exercitada antes da integração.

1. O estoque diário soma os lotes ativos por ingrediente em kg MS. A baixa usa primeiro os lotes produzidos na fazenda em FIFO e depois o estoque comprado.
2. O solver da revisão auditada usa os limites configurados e requisitos da formulação. A disponibilidade efetiva é controlada nas rotinas de compra e atendimento.
3. O simulador pode comprar no intervalo de reformulação e suprir o déficit diário dentro do limite autorizado.
4. O teor MS/100 multiplica a massa natural. Divide-se massa seca pela fração para retornar à massa natural. Uma tonelada equivale a 1.000 kg.
5. Três resultados HiGHS históricos cruzaram o piso de proteína metabolizável depois de arredondar a seis casas em kg MS.
6. As três dietas HiGHS e as duas SLSQP históricas foram reparadas. O novo HiGHS no curral de lactação excedeu o alcance da busca testada.
7. As cinco dietas reparadas voltaram a passar em todos os callbacks e limites originais na tolerância de validação.
8. Os ajustes mudaram o custo entre −0,00000001 e +0,00000010 USD/animal/dia.
9. Gordura ocorreu nos 123 pareceres históricos disponíveis. Outros desvios coincidiram em MS, FDN, PM, minerais e energia.
10. Recomenda-se B como filtro matemático, com barreira de estoque e revisão dos pareceres negativos ou indisponíveis antes de liberar qualquer aplicação.
11. Uma solução viável sem convergência pode ser examinada pelo filtro B, com status e limite devidamente registrados.
12. HiGHS exclusivo emite e preserva a falha. Um fallback original futuro exige opção explícita e registro de sua origem.
13. Os 13 certificados foram confirmados no domínio respectivo, oito para P e cinco para Ca. As falhas de restauração ficam registradas separadamente.
14. Foram avaliadas quatro transações diárias e três instâncias reais de formulação compartilhadas pelos três métodos, além de sete cenários sintéticos.
15. As quatro transações e o balanço acumulado foram confirmados por ingrediente, com erro absoluto inferior a 10⁻⁸ kg MS.
16. Entre os candidatos com estoque e viabilidade matemática na lactação, SLSQP ficou em 3,38509748 USD/animal/dia e Trust-Constr em 3,38516374. Pelo critério integral, o conjunto aceito ficou vazio.
17. Passaram 57 testes acadêmicos e 440 oficiais pertinentes.
18. O HEAD segue em 1f133a85fda92f3642a8b61fc610f04617b27068, com 997 arquivos oficiais rastreados e sem diferenças no conteúdo oficial.
19. A substituição futura se encaixa na chamada attempt_optimization de Pen._attempt_formulation, com verificação coletiva de estoque antes da mutação diária.
20. A preparação documental e experimental está concluída. O Experimento B continua pendente de revisão.

As conclusões vêm de quatro dias em um cenário, três problemas reais de formulação e uma execução de cada método por caso. Estoque próprio, insuficiência e limites foram examinados isoladamente. A amostra não sustenta generalização sobre custos, tempos ou confiabilidade em outras categorias e estações. [Comparação](etapa04/evidencias/comparacao.csv) · [Resumo estruturado](etapa04/evidencias/resumo.json) · [Acompanhamento](etapa04/ACOMPANHAMENTO.md).
