# Testes, comandos e checkpoints

A partir da raiz, use o Python do ambiente RuFaS. O protocolo escreve capturas, CSV nativo, resultados por tentativa, balanço, arquivos de configuração e hashes em uma saída própria. Para uma execução independente, escolha uma nova pasta e use a mesma em ambas as janelas. Os comandos abaixo foram exercitados na série consolidada.

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
$out = 'docs/reconstrucao_v2/etapa05b/resultados'
& $py -X utf8 -m docs.reconstrucao_v2.etapa05b.dinamica controle --dias 1 --saida $out
& $py -X utf8 -m docs.reconstrucao_v2.etapa05b.dinamica protocolo --dias 1 --saida $out
& $py -X utf8 -m docs.reconstrucao_v2.etapa05b.dinamica protocolo --dias 7 --saida $out
& $py -X utf8 -m docs.reconstrucao_v2.etapa05b.dinamica comparar --dias 7 --saida $out
& $py -X utf8 -m docs.reconstrucao_v2.etapa05b.nutricao --saida $out
Import-Csv "$out/7d/comparacao.csv" | Group-Object signature
Import-Csv "$out/7d/comparacao.csv" | Format-Table date,pen,native_applied_usd_animal_day,highs_hypothetical_usd_pen_day,highs_final_viable,highs_stock,highs_official
$bal = Get-Content -Raw -Encoding utf8 "$out/7d/estoque.json" | ConvertFrom-Json
$bal.ledger.PSObject.Properties | Select-Object Name,Value
& $py -m pytest -q academic_tests
& $py -m pytest -q tests/test_biophysical/test_feed_storage tests/test_biophysical/test_animal/test_pen/test_pen.py tests/test_biophysical/test_animal/test_ration/test_ration_optimizer.py tests/test_biophysical/test_animal/test_nutrients/test_nutrition_evaluator.py
```

Passaram 68 testes acadêmicos e 440 oficiais pertinentes. Os dois avisos acadêmicos de SciPy/Trust-Constr já ocorriam na série anterior. A retomada manteve os 19 resultados de tentativa, incluindo as quatro repetições do primeiro dia na janela maior, e conferiu o manifesto. Dois lançamentos preparatórios falharam na leitura do gerenciador de tarefas porque o arquivo de tarefas fora gravado sob o mesmo nome do gerenciador. Os dois logs foram preservados. O lançamento final corrigiu os caminhos e usou um destino próprio. [Log acadêmico](etapa05b/testes-academicos.log) · [Log oficial](etapa05b/testes-oficiais.log) · [Retomada](etapa05b/retomada.log).
