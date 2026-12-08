# Telemetria isolada

`auditar.py` instala wrappers em processos de auditoria para a data de reformulação, a chamada do curral e a função `minimize` importada pelo RuFaS. O wrapper encaminha os mesmos objetos de função objetivo, vetor inicial, limites, restrições e argumentos. Devolve o próprio `OptimizeResult` à chamada original. As avaliações adicionais de resíduos são calculadas após o encerramento, com os parâmetros reconstituídos. O capturador é para os cenários de um trabalhador usados nesta auditoria.

O JSON guarda data, dia, curral, população na formulação, padrão, categoria, ordem dos ingredientes, composição, preço, exigências, caixa de inclusão, tolerâncias observadas, vetor inicial, (x) bruto, resultado SciPy, mensagens, iterações, avaliações e tempo. Resíduos e folgas são registrados antes e depois de arredondar. `strictly_feasible` exige desigualdades e folgas não negativas em valores finitos. Um resíduo negativo de arredondamento aparece como tal. A palavra “aprovado” corresponde ao avaliador do RuFaS para a dieta aplicada ao curral, que pode ser uma dieta definida ou anterior. Tentativas rejeitadas têm resíduos, mas o RuFaS não calcula para elas a mesma avaliação oficial da dieta aplicada. Status 8 e 9 estão preservados, com ordem e mensagem.

NRC e NASEM produziram CSVs byte a byte idênticos entre execução normal e execução instrumentada. O NASEM igualou também o SHA-256 da referência da Etapa 01. A comparação cobre toda a saída científica desses dois cenários e não implica garantia para qualquer configuração futura. [Resumo da equivalência](etapa01b/verificacao.json) · [Telemetria NRC](etapa01b/nrc-captura-validado/telemetria.json) · [Telemetria NASEM](etapa01b/nasem-captura-validado/telemetria.json)

O cenário NRC automático também produziu CSV idêntico entre captura e controle. Seu SHA-256 é `5224909a4b17d5c37b360c11fc48873de7a7f5c055234152969a1b8c1db8adba`. O [verificador](etapa01b/verificar.py) confere os hashes das entradas, a igualdade dos CSVs e os três resultados e resíduos de replay.

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
& $py -X utf8 docs/reconstrucao_v2/etapa01b/referencias.py --sufixo=-nova
& $py -X utf8 docs/reconstrucao_v2/etapa01b/referencias.py --padrao NRC --automatica --sufixo=-auto-nova
& $py -X utf8 docs/reconstrucao_v2/etapa01b/verificar.py
```
