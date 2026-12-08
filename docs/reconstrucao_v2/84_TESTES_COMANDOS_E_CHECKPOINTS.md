# Testes, comandos e retomada

Na raiz do projeto, use o ambiente Python do RuFaS. A saída padrão fica em etapa04b/evidencias, separada da evidência da Etapa 04. Para uma rodada independente, atribua outro diretório a $out. Rodar novamente com o mesmo diretório retoma casos já escritos. O manifesto contém os hashes dos módulos, da captura e o orçamento da reparação.

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
$out = "docs/reconstrucao_v2/etapa04b/evidencias"
& $py -X utf8 -m po_rufas_v2.etapa04b tudo --saida $out
& $py -X utf8 -m po_rufas_v2.etapa04b operacional --saida $out
$lat = Get-Content -Raw -Encoding utf8 "$out/caso-freestall-dia0-curral3-2.json" | ConvertFrom-Json
$lat.rows | Select-Object method,reason,official_nutrition,@{n='USD/animal/dia';e={$_.processed.independent_cost}}
($lat.rows | Where-Object method -eq 'HiGHS-reparo').repair
($lat.rows | Where-Object method -eq 'HiGHS-reparo').nutrition | ConvertTo-Json -Depth 8
& $py -X utf8 -m docs.reconstrucao_v2.etapa04b.contexto
& $py -X utf8 -m docs.reconstrucao_v2.etapa04b.resumir --saida $out
Import-Csv "$out/comparacao.csv" | Group-Object method,processed,C
& $py -m pytest -q academic_tests
& $py -m pytest -q tests/test_biophysical/test_feed_storage tests/test_biophysical/test_animal/test_pen/test_pen.py tests/test_biophysical/test_animal/test_ration/test_ration_optimizer.py tests/test_biophysical/test_animal/test_nutrients/test_nutrition_evaluator.py
```

A execução operacional reproduz os nove candidatos e executa as duas variantes HiGHS em cada curral, incluindo a reparação na lactação. A série acadêmica inclui testes de raio, tempo, avaliações, domínio, discretização, restrições não lineares, parecer negativo ou indisponível e isolamento. Passaram 60 testes acadêmicos, com dois avisos do Trust-Constr já conhecidos, e 440 oficiais pertinentes. [Log acadêmico](etapa04b/testes-academicos.log) · [Log oficial](etapa04b/testes-oficiais.log) · [Acompanhamento](etapa04b/ACOMPANHAMENTO.md).
