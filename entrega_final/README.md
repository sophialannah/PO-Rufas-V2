# PO-RuFaS V2 — entrega acadêmica

**Sophia Lannah Beatriz Ferreira de Sousa e Anderson Alberto da Costa Silva.** Pesquisa comparativa da formulação de dietas em Pesquisa Operacional. O RuFaS aplica suas dietas nativas. O módulo acadêmico usa HiGHS para resolver LPs em uma estratégia sequencial, com restauração, região de confiança, validação e reparação. A dupla desenvolveu a estratégia e o protocolo observacional. O HiGHS e as equações do simulador são de seus respectivos projetos.

O RuFaS upstream, commit 1f133a85fda92f3642a8b61fc610f04617b27068, contém os 997 arquivos oficiais preservados. Permanecem aplicáveis os termos GPL-3.0 do simulador e os avisos de seus dados e dependências. [Projeto upstream](https://github.com/RuminantFarmSystems/RuFaS) · [GPL](../COPYING.txt) · [LGPL incluída no upstream](../COPYING.LESSER.txt).

- [Relatório em PDF](relatorio/RELATORIO.pdf) e [DOCX](relatorio/RELATORIO.docx).
- [Formulação matemática e exemplos](modelagem_matematica/MODELAGEM.md).
- [Apresentação em PDF](apresentacao/PO-RuFaS-V2.pdf) e [PPTX](apresentacao/PO-RuFaS-V2.pptx).
- [Roteiro de 5 minutos](apresentacao/roteiro_completo.md) e [perguntas e respostas](apresentacao/perguntas_e_respostas.md).
- [Análise de sensibilidade](ANALISE_DE_SENSIBILIDADE.md).
- [Instalação, terminal e GitHub](manual/EXECUCAO.md) e [guia de demonstração](manual/guia_demonstracao.md).
- [Mapa de evidências](evidencias/README.md) e [histórico](../docs/reconstrucao_v2/00_INDICE.md).

No freestall, o controle e o observador produziram CSVs idênticos em 1 e 7 dias. A janela longa capturou 15 problemas distintos, um HiGHS viável após reparo e zero pareceres oficiais positivos. O SLSQP custou menos no único par elegível com estoque. A pesquisa está apta como comparação integrada em modo observador. A aplicação efetiva requer avaliação adicional e permanece bloqueada.
