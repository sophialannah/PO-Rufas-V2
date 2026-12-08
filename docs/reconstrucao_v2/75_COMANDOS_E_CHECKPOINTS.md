# Comandos PowerShell e retomada

Execute na raiz com um Python do ambiente RuFaS. Os comandos abaixo foram conferidos com o ambiente temporário desta execução.

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
$v = '[0.2552795058626534,7.40788e-13,6.566493652883376,6.974e-13,26.81528582085755]'
& $py -m po_rufas_v2.etapa04 validar --instancia nrc-automatico --vetor $v
& $py -m po_rufas_v2.etapa04 reparar --instancia nrc-automatico --vetor $v
& $py -m po_rufas_v2.etapa04 estoque
$out = "docs/reconstrucao_v2/etapa04/execucao-$(Get-Date -Format 'yyyyMMdd-HHmmss-fff')"
& $py -m po_rufas_v2.etapa04 comparar --saida $out
& $py -m po_rufas_v2.etapa04 checkpoint --saida $out
Import-Csv "$out/comparacao.csv" | Format-Table method,processed_cost_usd_animal_day,operational,policy_A,policy_B,policy_C
Get-Content -Encoding utf8 "$out/sinteticos.json"
& $py -m pytest -q academic_tests
& $py -m pytest -q tests/test_biophysical/test_feed_storage tests/test_biophysical/test_animal/test_pen/test_pen.py tests/test_biophysical/test_animal/test_ration/test_ration_optimizer.py tests/test_biophysical/test_animal/test_nutrients/test_nutrition_evaluator.py
```

O comando estoque confere quantidade, compras e balanço por ingrediente. O arquivo de sintéticos expõe IDs, faltas de compra e saldos. A comparação exporta JSON e CSV automaticamente. Para retomar, use o mesmo diretório e a mesma configuração. O manifesto verifica hashes e parâmetros e os resultados por caso já finalizados são reaproveitados. A auditoria do arquivo histórico e as agregações são refeitas. [Acompanhamento](etapa04/ACOMPANHAMENTO.md).

Para reproduzir a captura em dois processos oficiais e usar o novo estado na comparação:

```powershell
$cap = "docs/reconstrucao_v2/etapa04/captura-$(Get-Date -Format 'yyyyMMdd-HHmmss-fff')"
& $py -m docs.reconstrucao_v2.etapa04.capturar --saida $cap
$out = "docs/reconstrucao_v2/etapa04/execucao-$(Get-Date -Format 'yyyyMMdd-HHmmss-fff')"
& $py -m po_rufas_v2.etapa04 comparar --captura "$cap/captura/estado.json" --saida $out
```
