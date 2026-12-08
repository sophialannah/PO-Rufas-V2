# Arquitetura do otimizador alternativo

O pacote `po_rufas_v2` fica ao lado de `RUFAS/`. O fluxo principal do simulador continua usando seus próprios arquivos. A interface `python -m po_rufas_v2` recebe uma instância congelada e executa o Experimento A sem carregar uma simulação de fazenda.

| Arquivo | Responsabilidade |
| --- | --- |
| `po_rufas_v2/experiment.py` | Instância, reconstrução oficial, SLSQP, Trust-Constr, validação e diagnósticos. |
| `po_rufas_v2/__main__.py` | CLI, aquecimento, alternância da ordem, métricas, exportação e resumo. |
| `academic_tests/test_experiment_02a.py` | Testes acadêmicos explícitos, independentes da suíte oficial. |
| `docs/reconstrucao_v2/etapa02a/` | Estado inicial, resultados, preservação das falhas, logs e tabelas. |

`Instance` guarda os bytes imutáveis da captura e calcula SHA-256. Cada chamada reconstrói `RationConfig`, alimentos, exigências e conjunto ordenado de callbacks via `auditar.restore` da Etapa 01B. Validação e arredondamento usam objetos reconstruídos separadamente. O padrão nutricional do avaliador é definido numa subclasse local do calculador oficial, com escopo daquela chamada. Isso evita sobrescrever o padrão de classe usado pelo simulador.

O [estado anterior à implementação](etapa02a/estado-inicial.txt) registra branch `dev`, commit `1f133a85fda92f3642a8b61fc610f04617b27068`, árvore oficial sem alterações rastreadas, artefatos anteriores e dependências. O ambiente executado usa Python 3.12.16, SciPy 1.18.1 e NumPy 2.2.0. O SLSQP original continua executável pelo simulador e pelo adaptador isolado. A auditoria não introduz integração diária ou anual.
