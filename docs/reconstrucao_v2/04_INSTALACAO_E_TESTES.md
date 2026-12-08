# Instalação e testes

A execução usou Python 3.12.16 de 64 bits no Windows, conforme o Python 3.12 do CI e a faixa 3.12–3.13 do `pyproject.toml`. O ambiente virtual novo foi criado em `$env:TEMP/rufas-v2-1f133-env`, com pacotes próprios instalados por `pip install -e ".[dev]"`. O alias Python 3.12 disponível resolve para uma distribuição base independente armazenada na pasta `.venv-python` do projeto anterior. O novo venv não compartilhou os pacotes daquele projeto. `py -0p` falhou por indisponibilidade do launcher da Microsoft Store. A instalação prosseguiu pelo executável Python 3.12.

`pip check` retornou `No broken requirements found`. A instalação usou `pyproject.toml`. As restrições publicadas para 1.0.0 em `constraints-release.txt` divergem desta revisão, por exemplo nas versões de deepdiff, black e pytest. O [arquivo de dependências executadas](dependencias-executadas.txt) contém os pacotes externos resolvidos, incluindo NumPy 2.2.0, SciPy 1.18.1, pandas 3.1.2, Numba 0.68.1 e pytest 9.2.0. A versão editável do RuFaS se obtém do commit auditado.

```powershell
python3.12 -m venv "$env:TEMP/rufas-v2-1f133-env"
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
& $py -m pip install -c docs/reconstrucao_v2/dependencias-executadas.txt -e ".[dev]"
& $py -m pip check
& $py -m pytest -q --tb=short --junitxml=docs/reconstrucao_v2/testes.xml
& $py -X utf8 -m pytest -q tests/test_post_processing/test_file_manager.py -k load_filter_file_content_errors
```

A primeira invocação de Pytest ocorreu antes do fim da instalação e encontrou o módulo ausente. Após a instalação, a suíte oficial obteve **8.403 aprovações, 2 falhas e 7 avisos**, em 107,36 s.

| Falha na árvore oficial | Diagnóstico |
| --- | --- |
| `test_load_filter_file_content_errors[bad.txt-...]` | A codificação padrão CP1252 aceita o byte 0xFF usado no teste. Com `-X utf8`, os quatro casos selecionados passaram. |
| `test_prepare_e2e_output_directory_symbolic_link` | O Windows retornou `[WinError 1314]` na criação do symlink pelo próprio teste, antes da verificação do comportamento do RuFaS. |

Os sete avisos reportados pelo Pytest envolvem depreciações do pandas. As duas falhas ocorreram nos testes originais, sem alterações. Os módulos de ração, suprimento e avaliação foram exercitados pela suíte e pela referência NASEM. A suíte de regressão E2E oficial com várias sementes e perfis permanece fora da execução registrada. [Log da suíte](testes.log) · [JUnit XML](testes.xml) · [Reteste UTF-8](testes-utf8.log)

[Etapa 01B · Suíte completa em UTF-8 e resultados E2E](15_VALIDACAO_TESTES_E2E.md)
