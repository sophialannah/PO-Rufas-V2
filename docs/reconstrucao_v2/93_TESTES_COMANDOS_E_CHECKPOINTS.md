# Testes, comandos e checkpoints

Na raiz do projeto, use o Python do ambiente RuFaS. Os comandos abaixo consultam e retomam o conjunto consolidado. Para uma nova execução, use outro diretório para $out, mantendo-o igual nos três horizontes. O protocolo gera CSV, JSON, logs, entradas, hashes e checkpoints automaticamente.

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
$out = "docs/reconstrucao_v2/etapa05a/evidencias"
& $py -X utf8 -m po_rufas_v2.etapa05a controle --dias 1 --saida $out
& $py -X utf8 -m po_rufas_v2.etapa05a protocolo --dias 1 --saida $out
& $py -X utf8 -m po_rufas_v2.etapa05a comparar --dias 1 --saida $out
& $py -X utf8 -m po_rufas_v2.etapa05a protocolo --dias 3 --saida $out
& $py -X utf8 -m po_rufas_v2.etapa05a protocolo --dias 7 --saida $out
Import-Csv "$out/1d/comparacao.csv" | Format-Table pen,native_applied_usd_animal_day,highs_processed_usd_animal_day,highs_repaired_usd_animal_day
$caso = Get-Content -Raw -Encoding utf8 "$out/1d/grupo-000-tentativa-00-resultado.json" | ConvertFrom-Json
$caso.highs.diagnostic.criteria | ConvertTo-Json -Depth 6
$caso.highs.rounded.residuals | Format-Table name,unit,residual,violation,tolerance
& $py -X utf8 -m docs.reconstrucao_v2.etapa05a.analisar
& $py -m pytest -q academic_tests
& $py -m pytest -q tests/test_biophysical/test_feed_storage tests/test_biophysical/test_animal/test_pen/test_pen.py tests/test_biophysical/test_animal/test_ration/test_ration_optimizer.py tests/test_biophysical/test_animal/test_nutrients/test_nutrition_evaluator.py
```

Passaram 64 testes acadêmicos, com dois avisos preexistentes do Trust-Constr, e 440 testes oficiais pertinentes. Revisaram-se, entre outros, equivalência, bloqueio da expansão, separação do resultado nativo, falhas e timeout do subprocesso, aleatoriedade do processo que despacha e independência do SLP. A retomada de sete dias preservou os nove arquivos de resultado. Após correção exclusiva da exibição do subcomando comparar, o hash do módulo foi atualizado nos manifestos comparando o hash anterior à versão que difere apenas nessa chamada de saída. Os resultados e relatórios científicos permaneceram intactos. [Testes acadêmicos](etapa05a/testes-academicos.log) · [Testes oficiais](etapa05a/testes-oficiais.log).
