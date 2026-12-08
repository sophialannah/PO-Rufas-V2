# Comandos de execução em PowerShell

Execute a partir da raiz da V2. O ambiente existente usa as dependências fixadas na Etapa 01.

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
& $py -X utf8 -m po_rufas_v2 resolver --instancia nrc-automatico --metodo SLSQP --repeticoes 1
& $py -X utf8 -m po_rufas_v2 resolver --instancia nrc-automatico --metodo trust-constr --repeticoes 1
& $py -X utf8 -m po_rufas_v2 comparar --instancia nrc-automatico --repeticoes 5
& $py -X utf8 -m po_rufas_v2 comparar --instancia todas --repeticoes 5 --diagnosticos --saida "$env:TEMP/rufas-v2-experimento-a"
& $py -X utf8 -m po_rufas_v2 avaliar --instancia nrc-automatico --vetor '[1,7.900061820031135,4.149424235513452,9.3424839368252,5.077376758096564]'
& $py -X utf8 -m pytest -q academic_tests
& $py -X utf8 -m pytest -q --tb=short
```

O primeiro comando de cada comparação confirma o SLSQP arquivado. A CLI mostra custo, sucesso, status, viabilidade, parecer nutricional, iterações, mediana e máximos por unidade. `--saida` exporta JSON e CSV. Use um diretório novo para manter reexecuções distintas. A validação de um vetor arbitrário lê os ingredientes na ordem da instância. Os logs de [resolução SLSQP](etapa02a/cli-slsqp.log), [resolução Trust-Constr](etapa02a/cli-trust-constr.log) e [comparação completa](etapa02a/experimento.log) guardam os resultados do terminal.
