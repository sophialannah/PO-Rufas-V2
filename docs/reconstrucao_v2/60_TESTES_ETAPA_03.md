# Testes da Etapa 03

Os testes acadêmicos exercitam ótimo conhecido, restauração com custo crescente, escala e igualdades, certificado afim, transformação percentual, sondas unilaterais por ramo, manutenção de incumbente, arredondamento, limite de iterações, replay das capturas e exportação da CLI exclusiva. O teste de CLI reconstrói as candidatas de cada iteração e compara seus resíduos com os callbacks oficiais.

**45 testes acadêmicos passaram**, incluindo 14 da Etapa 03. Os dois avisos são do Trust-Constr na instância inviável já conhecida. O script de conferência validou os hashes, as cinco repetições por método e os contadores de exclusividade das 45 instâncias. [Log acadêmico](etapa03/pytest-academico.log) · [JUnit acadêmico](etapa03/pytest-academico.xml)

A suíte oficial completa em UTF-8 retornou **8.404 testes aprovados**, uma falha e sete avisos. A falha ocorre ao criar o link simbólico em Windows antes de testar o comportamento do RuFaS. A divergência E2E em freestall é um resultado preexistente da Etapa 01B e esta etapa, de instâncias isoladas, não reexecutou a simulação E2E. [Log oficial](etapa03/pytest-oficial.log) · [JUnit oficial](etapa03/pytest-oficial.xml)

A revisão base é `1f133a85fda92f3642a8b61fc610f04617b27068`, árvore `279a538373a99bb40a991a23efc6aa154f5345f8`. `git ls-files` contou 997 arquivos oficiais e `git diff --exit-code 1f133a85fda92f3642a8b61fc610f04617b27068 --` terminou com zero. [Preservação](etapa03/preservacao.txt)
