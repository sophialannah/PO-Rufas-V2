# Arquitetura do RuFaS

| Camada | Fluxo verificado |
| --- | --- |
| Entrada | `main.py` chama `RUFAS.main.main`, que interpreta opções e chama `TaskManager.start`. As tarefas referenciam metadados que `InputManager` resolve e valida. |
| Inicialização | `SimulationEngine._setup_simulation_modules` instancia os módulos segundo `SimulationType`. Configuração, tempo, clima, animais, alimentos, lavouras e dejetos entram conforme o cenário. |
| Rebanho | `HerdManager` carrega a população inicial e mantém bezerros, novilhas e vacas. `allocate_animals_to_pens` agrupa por `AnimalCombination` e atributos do animal. |
| Planejamento | `_execute_feed_planning` e `_update_all_max_daily_feeds` conectam colheita, estoques projetados, alimentos compráveis e limites por ingrediente quando o módulo de alimentação está ativo. |
| Exigências | `NutritionRequirementsCalculator` calcula energia, ingestão, proteína e minerais conforme padrão e estado fisiológico. `Pen` determina as médias que entram em cada tentativa. |
| Formulação | `_execute_ration_planning` dispara a reformulação por data. `HerdManager.formulate_rations` identifica alimentos elegíveis e agrega pedido do intervalo. `Pen` trata bezerros por dieta definida e demais categorias pela otimização. |
| Atualização diária | `SimulationEngine._execute_daily_animal_operations` coordena manejo, alimentação e suprimento. Dieta formulada, alimento efetivamente consumido e compra são grandezas distintas. Os cálculos de crescimento, prenhez, parto e produção de leite integram as atualizações dos animais e os registros do rebanho. |
| Fazenda e economia | `_execute_full_farm_daily_simulation` encadeia campo, alimentação, animais e dejetos. `FeedManager` gere compras, processamento de perdas e estoque. O pós-processamento e o `OutputManager` emitem resultados conforme filtros. |

O modo `animals_only` segue `_execute_animals_only_daily_simulation`. Saldo de estoque e compras exigem atenção ao modo da simulação. O valor da solução do SLSQP é um custo de formulação por animal, enquanto a economia da fazenda envolve quantidades compradas e outros componentes.

### Chamadas que ligam dieta e estado animal

`Pen.average_nutrition_requirements` soma as exigências individuais e divide pela população do curral. `Animal.set_nutrition_requirements` chama `CalfRationManager` para bezerros ou os calculadores `NRCRequirementsCalculator` e `NASEMRequirementsCalculator` para adultos. O animal fornece dados fisiológicos e utiliza o suprimento anterior para DMI, FDN, TDN e densidade energética quando disponível. Isso acopla dias consecutivos, embora os requisitos sejam parâmetros fixos em cada chamada do solver.

Em `Animal`, `daily_milking_update` repassa a atualização ao módulo `MilkProduction`, `daily_growth_update` atualiza o crescimento e `daily_reproduction_update` processa o estado reprodutivo. `Nutrients.perform_daily_phosphorus_update` atualiza o balanço de fósforo do animal, que é distinto do callback de P absorvível da dieta. Em fazenda completa, `FeedManager.manage_ration_interval_purchases` dimensiona a compra do intervalo, `purchase_feed` e `_store_purchased_feed` registram a aquisição e `_deduct_feeds_from_inventory` deduz alimentos. Resultados de rebanho, dieta e avaliação passam por `AnimalModuleReporter`.
