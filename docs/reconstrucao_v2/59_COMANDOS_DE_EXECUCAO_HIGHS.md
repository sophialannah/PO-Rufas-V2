# Comandos PowerShell

Na raiz da V2, use a mesma instalação Python da referência. A interface de terminal desta etapa complementa os comandos da Etapa 02.

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
& $py -X utf8 -m po_rufas_v2.etapa03 resolver --instancia nrc-automatico --metodo SLSQP --repeticoes 1
& $py -X utf8 -m po_rufas_v2.etapa03 resolver --instancia nrc-automatico --metodo trust-constr --repeticoes 1
& $py -X utf8 -m po_rufas_v2.etapa03 resolver --instancia nrc-automatico --metodo HiGHS-SLP --repeticoes 1 --iteracoes
& $py -X utf8 -m po_rufas_v2.etapa03 comparar --instancia nrc-automatico --repeticoes 1
& $py -X utf8 -m po_rufas_v2.etapa03 comparar --instancia todas --repeticoes 5 --saida "$env:TEMP/rufas-etapa03-nova"
& $py -X utf8 -m po_rufas_v2.etapa03 validar --instancia nrc-automatico --vetor '[0.25528,0,6.566494,0,26.815286]'
& $py -X utf8 -m pytest -q academic_tests
```

Escolha uma pasta nova para cada exportação. O resumo terminal informa custo bruto, viabilidade bruta e arredondada, parecer, convergência, mediana e iterações. O custo de vetor inviável fica identificado pelos indicadores de viabilidade. O comando de validação imprime os resíduos e as folgas originais por linha. [Terminal](etapa03/comparacao.log) · [Execução piloto](etapa03/piloto/resumo.csv)

Para conferir os resultados arquivados sem resolver novamente as instâncias:

```powershell
$lote = 'docs/reconstrucao_v2/etapa03/experimento'
& $py -X utf8 -m docs.reconstrucao_v2.etapa03.retomar $lote --verificar
```

Em uma execução interrompida, use o mesmo comando sem `--verificar`, depois de confirmar que o processo anterior terminou. O script confere o ambiente e o código, carrega os casos gravados e executa os restantes. [Log da retomada](etapa03/retomada.log) · [Acompanhamento](etapa03/ACOMPANHAMENTO.md)
