# Acompanhamento da Etapa 04

Concluídos: verificação da base, mapeamento de contratos, captura do controle e da execução observada, reavaliação histórica, reparo discreto, reprodução de estoques, comparação de métodos, testes, CLI e documentos 63–77. Implementação em po_rufas_v2/operational.py e po_rufas_v2/etapa04.py, com captura em capturar.py e testes em academic_tests/test_operational.py.

As pastas freestall e freestall-lotes guardam as primeiras tentativas. freestall-validado contém a captura usada na análise. As comparações intermediárias foram mantidas. O conjunto final está em evidencias, com três checkpoints de formulação, manifesto, CSV, cinco reparos históricos, 13 certificados, quatro transações e sete ensaios sintéticos. Os logs ficam neste diretório.

A captura final tem diferenças de ordem das colunas do CSV em relação ao controle. O cotejo por cabeçalho com mesma população de linhas confirmou os valores. O novo caso HiGHS de lactação mantém registro explícito do reparo não encontrado. Passaram 57 testes acadêmicos e 440 oficiais pertinentes.

Nenhuma execução restante no escopo isolado. A próxima decisão é a revisão dos critérios nutricionais de aceitação e do parecer antes de autorizar o Experimento B. Para reprodução, reutilize o manifesto e as entradas correspondentes. Use um diretório novo ao mudar código, captura ou repetições. [Comandos](../75_COMANDOS_E_CHECKPOINTS.md) · [Parecer final](../77_RELATORIO_FINAL_ETAPA_04.md).
