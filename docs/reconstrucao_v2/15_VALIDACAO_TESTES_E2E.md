# Validação de testes e regressão E2E

A suíte oficial rodou em Windows, Python 3.12.16, SciPy 1.18.1, NumPy 2.2.0, pandas 3.1.2 e pytest 9.2.0, usando as dependências registradas na Etapa 01. Com UTF-8, **8.404 aprovações, uma reprovação, zero pulados e sete avisos**, em 84,47 s. A divisão abaixo é por caminho do JUnit. Os testes de integração de componentes estão incluídos nas respectivas linhas. [Dependências](dependencias-executadas.txt) · [Log](etapa01b/pytest.log) · [JUnit](etapa01b/pytest.xml)

| Grupo | Aprovados | Reprovados | Pulados |
| --- | ---: | ---: | ---: |
| Ração e formulação | 150 | 0 | 0 |
| Suprimento, exigências e avaliador nutricional | 235 | 0 | 0 |
| Animais, currais, rebanho e demais testes animais | 1.922 | 0 | 0 |
| Gerenciamento de tarefas | 132 | 1 | 0 |
| Demais componentes | 5.965 | 0 | 0 |

A falha anterior de codificação desapareceu com UTF-8. Era uma dependência da codificação implícita do arquivo, pois CP1252 aceita o byte de teste 0xFF. O teste de symlink falha em `Path.symlink_to` com `WinError 1314` antes de chamar o comportamento sob teste. O primeiro reteste com acesso fora do sandbox colidiu com permissões de diretórios temporários do Pytest. O segundo, com bases próprias, confirmou o mesmo erro de privilégio Windows. A alternativa reproduzível é executar o teste em um ambiente com criação de links simbólicos permitida, como Linux, ou em Windows com privilégio concedido. [Reteste do symlink](etapa01b/symlink-basetemp.log)

A tarefa E2E oficial rodou os quatro perfis com semente 42. Todas as simulações encerraram com zero erros. Na comparação com os valores esperados, 11 domínios aplicáveis passaram e um falhou. Quatro células são inaplicáveis pelo perfil. O comparador de `freestall` registrou um item “adicionado” no índice 307 da série de sólidos voláteis na fase líquida do separador de rosca. A conferência posicional mostra que ambas as séries têm 366 valores. No índice 307, o esperado é 90,72450094261943 e o observado é 90,7244968884713. Há 30 diferenças exatas na série e a maior diferença absoluta é aproximadamente 4,05415×10⁻⁶. O comparador usa DeepDiff com `ignore_order=True` e filtra diferenças numéricas reportadas como alteração de valor. A classificação como item adicionado explica por que é importante preservar o resultado E2E e também ler a série original. A comparação do domínio Animal passou nos três perfis aplicáveis. A causa da diferença numérica em Manure e sua reprodução em outro ambiente seguem abertas. O processo retornou código zero, embora o resumo marque a falha. [Log E2E](etapa01b/e2e.log) · [Diferença estruturada](etapa01b/e2e-freestall-manure.json) · [Conferência posicional](etapa01b/e2e-freestall-manure-serie.json)

| Perfil | Animal | CropAndSoil | Manure | Feed |
| --- | --- | --- | --- | --- |
| freestall | Passou | Passou | Falhou | Passou |
| open_lot | Passou | Passou | Passou | Passou |
| field_and_feed | Inaplicável | Passou | Passou | Passou |
| animals_only | Passou | Inaplicável | Inaplicável | Inaplicável |

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
& $py -X utf8 -m pytest -q --tb=short --junitxml=docs/reconstrucao_v2/etapa01b/pytest.xml
& $py -X utf8 main.py -p input/metadata/end_to_end_testing_tm_metadata.json -o output/reconstrucao_v2_e2e -l output/reconstrucao_v2_e2e/logs -g -v errors
```

Foram executadas todas as tarefas do manifesto, incluindo as comparações de referência. A tarefa de atualização dos valores esperados e ensaios E2E com sementes adicionais não foram executados. Os arquivos de teste e valores esperados originais foram preservados.
