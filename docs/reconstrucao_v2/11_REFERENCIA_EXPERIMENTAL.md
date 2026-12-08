# Referência experimental original

Execução NASEM `animals_only`, semente 42 e commit `1f133a85fda92f3642a8b61fc610f04617b27068`, derivada de `example_animals_only_task.json` e `example_animals_only_metadata.json`. A janela foi reduzida para 2013:1 a 2013:3 em uma cópia de configuração. As diferenças restantes são caminhos de relatórios e verbosidade. Entradas científicas, preços, intervalo de formulação de 30 dias, populações e solver são os do cenário oficial. [Configuração usada](referencia/config.json) · [Metadados](referencia/simulacao.json) · [SHA-256 das entradas](referencia/entradas.sha256)

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
$run = 'output/reconstrucao_v2_referencia'
New-Item -ItemType Directory -Force "$run/output_filters"
Copy-Item output/output_filters/_csv_all_variables.txt "$run/output_filters/csv_all_variables.txt"
& $py main.py -p docs/reconstrucao_v2/referencia/gerenciador.json -o $run -l "$run/logs" -g -v logs
```

A primeira execução curta já terminou com código zero, mas o filtro foi posto no diretório passado pela CLI e a tarefa continuou referenciando os filtros padrão. A segunda execução declarou explicitamente os diretórios na cópia da tarefa e produziu o CSV completo. O código de saída foi zero e o log confirma `Simulation completed`. Foram 21,60 s de parede e 0,637 s no cronômetro interno do motor. O validador animal identificou 1.344.166 elementos válidos, zero inválidos e nove ajustados pelo próprio validador. A tarefa registrou zero erros e 179 avisos, incluindo campos opcionais ausentes e valores tratados pelos validadores. [Log final](referencia/execucao-com-filtro.log) · [Avisos](referencia/warnings.json) · [CSV oficial](referencia/saida-oficial.csv)

| Dia de simulação | Bezerros no curral | Crescimento | Close-up | Lactação | Total | Leite (kg) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 9 | 82 | 19 | 77 | 187 | 3.202,688900 |
| 1 | 9 | 82 | 18 | 78 | 187 | 3.228,715102 |
| 2 | 8 | 83 | 18 | 78 | 187 | 3.228,101298 |

Leite acumulado de 9.659,505301 kg. Os grupos por curral podem abranger mais de uma classe zootécnica; o CSV também contém o detalhamento por categoria animal. A saída inclui exigências médias, composição nutricional, dieta por animal, quantidades de MS e avaliação da dieta. A [extração de dietas e preços](referencia/dietas-e-precos.csv) usa as quantidades reportadas na primeira formulação e os preços da tabela oficial.

| Curral, dia 0 | Dieta valorada (UM/animal/dia) | Dieta valorada (UM/curral/dia) |
| --- | ---: | ---: |
| Bezerros | 0,300000 | 2,700000 |
| Crescimento | 0,628596 | 51,544888 |
| Close-up | 0,795735 | 15,118962 |
| Lactação | 3,326863 | 256,168483 |
| Rebanho | | 325,532334 |

O total é uma valoração da dieta aplicada conforme as quantidades por animal e o tamanho reportado dos currais no dia zero. A simulação `animals_only` não configura o fluxo completo de estoque e compra. O CSV registra `protein_constraint_upper` como restrição violada na primeira tentativa dos currais 1 e 2. O simulador continuou com as dietas definidas para esses grupos. Lactação e bezerros não tiveram falha registrada no sumário de tentativas. O `NutritionEvaluator` exporta critérios de avaliação que podem divergir das restrições do SLSQP, inclusive a seleção de equações de energia.

A saída padrão não fornece o vetor bruto completo, resíduos de todos os callbacks no solver, `status`, `nit`, `message` e tempo por chamada em todas as tentativas. Uma instrumentação futura poderá observar o retorno de `RationOptimizer.attempt_optimization` e registrar o `RationConfig`, os callbacks ativos, o vetor inicial, os limites e o vetor bruto, depois avaliar cada callback nos vetores bruto e arredondado. Também deve identificar quando a dieta aplicada resulta do caminho alternativo.

[Etapa 01B · Referências em ambos os padrões](17_COMPARACAO_NRC_NASEM.md) · [Capturas e teste de equivalência](18_TELEMETRIA_OTIMIZACAO_ORIGINAL.md)
