# Arquivos ausentes, modificados e proveniência

A referência histórica é o candidato `d471c742eadc2e37b76545d0d0f0d10b6c9ef763`, evidenciado pelo manifesto anual. A revisão desta reconstrução é `1f133a85fda92f3642a8b61fc610f04617b27068`. O candidato, a importação inicial e o HEAD acadêmico têm seus hashes completos e SHA-256 por arquivo no [CSV de divergências](etapa01b/arquivos-divergentes.csv). Células de hash vazias indicam caminho ausente no snapshot. A [matriz de finalidades, dependências e impactos](etapa01b/matriz-arquivos.md) identifica os 22 caminhos na união das divergências.

| Caminho ausente na importação | HEAD acadêmico |
| --- | --- |
| `.github/workflows/combined_format_lint_test_mypy.yml` | Ausente |
| `COPYING.LESSER.txt` | Presente, blob diferente |
| `COPYING.txt` | Presente, blob diferente |
| `helpful_scripts/herd_inputs_calculator/herd_inputs_calculator.py` | Ausente |
| `output/output_filters/.keep` | Ausente |
| `output/output_filters/_csv_all_variables.txt` | Ausente |

Os 22 commits alcançáveis pelas referências acadêmicas locais têm uma única raiz, `b297245960c5820c2d1d8d3d16c2cead456b3a2c`, sem pai upstream. O histórico completo por caminho está arquivado. O manifesto aponta um candidato temporal, mas as coincidências de conteúdo da Etapa 01 também ocorrem em revisões vizinhas. O remoto acadêmico aponta para a própria cópia. A identidade exata da origem permanece indeterminada. [Histórico local](etapa01b/historico-anterior.txt) · [Auditoria de proveniência anterior](02_COMPARACAO_PROJETO_ANTERIOR.md)

A ausência do filtro afeta a exportação e a do workflow afeta a automação. Nenhuma delas foi ligada causalmente ao custo histórico. As mudanças de avaliação, currais e estoque têm mecanismos plausíveis de efeito, mas seu impacto no custo permanece sem isolamento experimental. A Etapa 02 pode usar o commit V2 autenticado mesmo sem recuperar a origem acadêmica.

A conferência de conteúdo confirmou que a divergência do CSV NASEM era somente CRLF/LF. O cabeçalho e as 175 linhas de dados coincidem na importação e no HEAD. A mesma normalização torna idênticos, no HEAD, os dois textos de licença, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md` e os três testes `test_time.py`, `test_util.py`, `test_weather.py`. A classificação histórica “modificado” permanece correta por blob. [Comparação normalizada](etapa01b/conferencia-blobs.json)
