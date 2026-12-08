# Instância matemática reproduzível

O JSON NASEM registra a formulação real de lactação do dia 2013-01-01 no curral 3, com 76 animais no instante da chamada. Sete ingredientes, valores de composição, (x_0), limites efetivos, 11 funções e parâmetros estão incluídos. O replay reconstrói os tipos oficiais e chama o mesmo SciPy SLSQP. A execução isolada retornou exatamente o mesmo vetor, custo, status, iterações, número de avaliações e resíduos. O caso NRC retorna igualmente a última tentativa de lactação, com status 8 e violações de Ca e P. [Instância NASEM](etapa01b/instancia-nasem.json) · [Replay NASEM](etapa01b/replay-nasem.json) · [Instância NRC](etapa01b/instancia-nrc.json) · [Replay NRC](etapa01b/replay-nrc.json)

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
$dir = 'docs/reconstrucao_v2/etapa01b'
& $py -X utf8 "$dir/auditar.py" reproduzir "$dir/instancia-nasem.json" "$env:TEMP/replay-nasem.json"
```

Acrescente `--vetor '[1,2,3,4,5,6,7]'` para inspecionar uma candidata definida pelo usuário em kg MS. Esses números exemplificam o formato, sem alegação de viabilidade. A ordem é a de `feeds`. O avaliador exibe resíduos no sinal e nas unidades do código original. Resíduo indefinido aparece como nulo, e a candidata não é classificada como estritamente viável.

O NASEM terminou com status 0, cinco iterações e 40 avaliações da função. A margem energética bruta foi aproximadamente −7,68×10⁻¹¹ Mcal. A tolerância do SLSQP admite a solução como sucesso, enquanto a regra de auditoria estrita sinaliza a margem negativa. A dieta arredondada foi aplicada pelo RuFaS, com parecer posterior falso. São quatro fatos coexistentes e não equivalentes.

A terceira instância, da formulação automática NRC no curral 3, reproduziu status 0, 25 iterações e 151 avaliações da função. No vetor bruto, a margem de proteína inferior foi aproximadamente −9,23×10⁻¹¹ g, com DMI no teto e FDN próxima de 45%. O RuFaS aplicou a dieta e o avaliador posterior retornou falso. Repita o mesmo comando com os arquivos [NRC automático](etapa01b/instancia-nrc-automatico.json) e [replay automático NRC](etapa01b/replay-nrc-automatico.json).
