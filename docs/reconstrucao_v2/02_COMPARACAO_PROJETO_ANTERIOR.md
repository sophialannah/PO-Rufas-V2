# Comparação com o projeto anterior

O commit inicial acadêmico `b297245960c5820c2d1d8d3d16c2cead456b3a2c` não tem pai. A evidência histórica `evidencias/anual/auditoria_upstream.json` aponta para [d471c742eadc2e37b76545d0d0f0d10b6c9ef763](https://github.com/RuminantFarmSystems/RuFaS/commit/d471c742eadc2e37b76545d0d0f0d10b6c9ef763), ancestral da V2. A comparação independente confirma alta coincidência, incluindo a árvore científica `RUFAS/` inicial. O hash de origem exato permanece sem comprovação. `44b8d888e`, `4249d3625` e `675b5ebf5` também apresentam 974 coincidências com o inicial, e `675b5ebf5` tem cinco diferenças de presença, ante seis do candidato. O manifesto acadêmico e a data fornecem evidência circunstancial.

| Comparação com o candidato | Idênticos | Modificados | Ausentes |
| --- | ---: | ---: | ---: |
| Inicial acadêmico | 974 | 7 | 6 |
| HEAD acadêmico `04dfb3a3ca68cbd8bbd9af2eca077de3259b8796` | 965 | 18 | 4 |

No inicial faltavam as duas licenças em TXT, o workflow combinado de CI, `helpful_scripts/herd_inputs_calculator/herd_inputs_calculator.py`, `output/output_filters/.keep` e `output/output_filters/_csv_all_variables.txt`. As duas licenças aparecem no HEAD com blobs diferentes dos oficiais. O workflow, o auxiliar e os dois filtros continuam ausentes no HEAD comparado. A falta do filtro afeta a geração de relatórios, a do workflow afeta a automação de verificação e a do auxiliar afeta a preparação de insumos quando usada.

O inicial diverge em `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `README.md`, na composição `input/data/feed/NASEM_Comp_with_TDN.csv` e nos testes `test_time.py`, `test_util.py` e `test_weather.py`. A mudança no CSV pode afetar cenários NASEM que o referenciem. Em HEAD também divergem `.gitignore`, as licenças, `nutrition_data_structures.py`, `herd_manager.py`, `nutrition_evaluator.py`, `feed_manager.py`, `default.json` e três testes de nutrição/currais. Mudanças nesses módulos podem alterar avaliação, manejo e dedução de estoques. Estudos anteriores documentaram intervenções intencionais em minerais e estoque. A coincidência de um caminho com o candidato por si só não identifica a motivação da mudança.

O [inventário](03_INVENTARIO_ARQUIVOS.csv) inclui a união de caminhos do candidato, snapshot inicial, HEAD e itens locais enumerados pelo Git. SHA-256 das revisões incide nos bytes dos blobs. A coluna de disco incide nos bytes efetivos, portanto pode divergir por CRLF. Arquivos novos em `evidencias/` com extensões de saídas foram classificados por indício de formato. Caminhos sem evidência suficiente preservam origem não comprovada. O Git agrupa diretórios ignorados e, por isso, seus descendentes e hashes não foram inventariados individualmente. O status local anterior tinha alterações preexistentes, inclusive documentos, evidências, `experiments/annual.py` e `tests/test_annual.py`.

A tabela tem 1.861 caminhos. Entre os acrescidos no HEAD há 158 classificados como acadêmicos, 474 artefatos de geração presuntiva e 46 de origem não comprovada. O critério de ausência é em relação ao candidato indicado. Uma diferença entre esse candidato e a V2 pode ser uma mudança legítima do upstream. A comparação usa somente leituras no repositório anterior e hashes dos conteúdos em cada snapshot.

Complemento da Etapa 01B. O CSV de composição NASEM, os dois textos de licença e outros cinco arquivos coincidem após normalizar CRLF/LF. Os hashes de blob e as classificações históricas foram preservados. [Matriz nominal, efeitos e proveniência](14_ANALISE_ARQUIVOS_AUSENTES.md)
