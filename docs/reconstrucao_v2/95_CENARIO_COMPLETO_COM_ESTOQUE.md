# Cenário completo com estoque

O exemplo oficial freestall fornece a configuração full_farm, padrão NASEM, seed habilitada e Dane County, Wisconsin, código FIPS 55025. O tipo full_farm mantém os módulos de animais, alimentos, lavoura e dejetos ativos. Os arquivos de referência são [configuração](../../input/data/config/example_freestall_config.json), [metadados](../../input/metadata/example_freestall_dairy_metadata.json), [tarefas](../../input/data/tasks/example_freestall_task.json) e [animais](../../input/data/animal/example_freestall_animal.json).

O cenário acadêmico mantém a data inicial 2013-01-01, restringe a data final a um ou sete dias inclusivos e define ration.formulation_interval de 30 para três dias na cópia do JSON animal. Preserva user_input=true, ingredientes, preços, clima, população e regras científicas. Cada execução usa um processo e PYTHONHASHSEED=0. O controle usa main.py e o observador só é acionado pelo protocolo acadêmico. A execução do HiGHS ocorre depois da nativa, sobre JSON isolado.

Os arquivos de configuração efetivos de cada braço e os hashes estão junto aos resultados. O estoque no instante das formulações e no pedido diário foi capturado em pontos distintos. [Configuração de sete dias](etapa05b/resultados/7d/controle/config.json) · [Estoque antes e depois da formulação](etapa05b/resultados/7d/captura/estoque-formulacao.json).
