# Caminhos divergentes e impacto

| Caminho desde a raiz | Inicial | HEAD | Classificação | Função, dependência e participação | Commits acadêmicos |
| --- | --- | --- | --- | --- | --- |
| `.github/workflows/combined_format_lint_test_mypy.yml` | Original ausente | Original ausente | Relevante apenas para testes | CI oficial. Depende do GitHub Actions e do ambiente Python. Executa verificações de código e testes, fora do cálculo nutricional. | ausente no histórico |
| `.gitignore` | Original idêntico | Original modificado | Documentação ou configuração | Regras do Git para artefatos e dados locais. Afeta visibilidade e importação de arquivos. | d13ef5d, 385423f, b297245 |
| `CODE_OF_CONDUCT.md` | Original modificado | Original modificado | Documentação ou configuração | Código de conduta. Aplicável a colaboradores. | b297245 |
| `CONTRIBUTING.md` | Original modificado | Original modificado | Documentação ou configuração | Instruções para desenvolvimento, testes e documentação. | b297245 |
| `COPYING.LESSER.txt` | Original ausente | Original modificado | Sem impacto científico identificado | Termos complementares da LGPL. Relevante para licenciamento e distribuição. | d13ef5d |
| `COPYING.txt` | Original ausente | Original modificado | Sem impacto científico identificado | Termos da GPL. Relevante para licenciamento e distribuição. | d13ef5d |
| `README.md` | Original modificado | Original modificado | Documentação ou configuração | Instalação, entradas e orientações de uso. Afeta comandos escolhidos pelo operador. | b4e7c9f, d13ef5d, a02aa54, 23c4fd2, b297245 |
| `RUFAS/biophysical/animal/data_types/nutrition_data_structures.py` | Original idêntico | Original modificado | Relevante para a simulação | Classes de exigência, oferta e avaliação compartilhadas por Animal, Pen e solver. A versão acadêmica muda a interpretação do parecer no pacote de validação mineral. | 5bb6775, b297245 |
| `RUFAS/biophysical/animal/herd_manager.py` | Original idêntico | Original modificado | Crítico para a otimização | Agrupamento, ingredientes elegíveis e disparo do Pen. O commit acadêmico de integração anual modifica o gerenciamento do curral. | d13ef5d, b297245 |
| `RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py` | Original idêntico | Original modificado | Relevante para a simulação | Avalia oferta versus exigências após aplicação da dieta. O commit acadêmico de validação mineral altera os critérios de parecer. | 5bb6775, b297245 |
| `RUFAS/biophysical/feed_storage/feed_manager.py` | Original idêntico | Original modificado | Relevante para a simulação | Compra, estoque, ingestão disponível e registros econômicos. Depende do inventário e classes de armazenamento. | d13ef5d, b297245 |
| `RUFAS/input/metadata/properties/default.json` | Original idêntico | Original modificado | Documentação ou configuração | Schema de validação e preenchimento de entrada. Pode afetar a validade e os valores de parâmetros enviados ao motor. | d13ef5d, b297245 |
| `helpful_scripts/herd_inputs_calculator/herd_inputs_calculator.py` | Original ausente | Original ausente | Documentação ou configuração | Utilitário independente de preparo de insumos de rebanho. O motor lê dados já preparados. A influência depende de seu uso na geração dos insumos. | ausente no histórico |
| `input/data/feed/NASEM_Comp_with_TDN.csv` | Original modificado | Original modificado | Sem impacto científico identificado | Tabela de composição NASEM. Cabeçalho e 175 linhas conferidos após normalizar CRLF/LF, sem alteração de coeficientes. | b297245 |
| `output/output_filters/.keep` | Original ausente | Original ausente | Sem impacto científico identificado | Marcador do diretório de filtros usado no Git. | ausente no histórico |
| `output/output_filters/_csv_all_variables.txt` | Original ausente | Original ausente | Documentação ou configuração | Filtro que solicita exportação de variáveis ao pós-processador. Afeta cobertura dos relatórios. | ausente no histórico |
| `tests/test_biophysical/test_animal/test_data_types/test_nutrition_data_structures.py` | Original idêntico | Original modificado | Relevante apenas para testes | Testa classes de exigências e avaliação nutricional via Pytest. | 5bb6775, b297245 |
| `tests/test_biophysical/test_animal/test_herd_manager/test_herd_manager_pen_management.py` | Original idêntico | Original modificado | Relevante apenas para testes | Testa alocação de animais e controle de currais via Pytest. | d13ef5d, b297245 |
| `tests/test_biophysical/test_animal/test_nutrients/test_nutrition_evaluator.py` | Original idêntico | Original modificado | Relevante apenas para testes | Testa o parecer nutricional via Pytest. | 5bb6775, b297245 |
| `tests/test_time.py` | Original modificado | Original modificado | Relevante apenas para testes | Testa o componente de calendário e evolução de tempo via Pytest. | b297245 |
| `tests/test_util.py` | Original modificado | Original modificado | Relevante apenas para testes | Testa utilidades de transformação de dados via Pytest. | b297245 |
| `tests/test_weather.py` | Original modificado | Original modificado | Relevante apenas para testes | Testa o módulo de clima via Pytest. | b297245 |
