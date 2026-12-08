# Fluxo de otimização

```mermaid
flowchart TD
  A["main → TaskManager → InputManager"] --> B["SimulationEngine inicializa módulos e rebanho"]
  B --> C{"Data alcançou próxima reformulação?"}
  C -->|Sim| D["HerdManager agrupa animais e seleciona alimentos por curral"]
  D --> E{"Curral povoado?"}
  E -->|Sim| F{"Bezerros?"}
  F -->|Sim| G["Dieta definida para bezerros"]
  F -->|Demais categorias| H["Pen calcula requisitos médios e chama RationOptimizer"]
  H --> I["SLSQP e tratamento do resultado"]
  E -->|Vazio| J["Ignorar curral"]
  I --> K["Agregar pedidos por intervalo e comprar quando aplicável"]
  G --> K
  J --> K
  C -->|Ainda não| L["Operações diárias com dieta vigente"]
  K --> L
  L --> M["Suprimento, consumo, rebanho, registros e avanço da data"]
  M --> C
```

`SimulationEngine._is_time_to_reformulate_ration` compara a data atual à próxima data. A primeira formulação está agendada na inicialização e a próxima data avança pelo intervalo configurado, 30 dias em `example_freestall_animal.json`. Há caminho adicional para falta de alimento em `_execute_daily_animal_operations`. O método `HerdManager.end_ration_interval` existe, mas a pesquisa por chamadas no código desta revisão não encontrou uso pelo fluxo principal.

`Pen.formulate_optimized_ration` chama `_attempt_formulation`, que delega a `RationOptimizer.attempt_optimization`. `RationOptimizer` ordena ingredientes por ID, aproveita a dieta anterior ordenada excluindo `status` e `objective`, ou inicia com `[1, 10U_2, …, 10U_n]` com sorteios uniformes. O vetor inicial é truncado nos limites por ingrediente. Em sucesso, a ração é arredondada a seis casas.

A chamada a `scipy.optimize.minimize` especifica `method="SLSQP"` e delega opções numéricas à versão instalada do SciPy. `is_constraint_violated` usa resíduo estritamente negativo para sinalizar desigualdades no diagnóstico e `np.isclose` para o ramo genérico de igualdades. O caminho de sucesso considera `solution.success`. A auditoria independente da dieta arredondada pode gerar contagem diferente.

Em falha, o código registra as restrições e a dieta tentada. Apenas lactação repete nessa rotina. Dietas definidas pelo usuário podem tentar DMI maior dentro da banda sob condições específicas. Outros caminhos de lactação ajustam a produção para reformular conforme as opções do cenário. O guard usa `num_attempts > maximum_ration_reformulation_attempts`. Ao encerrar sem sucesso, o código aplica a dieta definida pelo usuário ou conserva a dieta anterior. Sem dieta anterior no modo automático, lança erro.

A versão SciPy 1.18.1 instalada implementa os padrões `ftol=1e-6` e `maxiter=100` em `scipy.optimize._slsqp_py._minimize_slsqp`. O RuFaS também não passa `jac`. A tolerância de convergência do solver e a tolerância de inclusão na dieta definida são parâmetros distintos.
