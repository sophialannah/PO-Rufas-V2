# Equivalência entre NRC e NASEM

| Ponto | NRC, Etapa 05A | NASEM, Etapas 04 e 05B |
|---|---|---|
| Configuração e instância capturada | NRC, animals_only | NASEM, full_farm freestall |
| Exigências | NRCRequirementsCalculator | NASEMRequirementsCalculator |
| Solver | NE_maintenance_and_activity_constraint e NE_growth_constraint. Lactantes também têm NE_lactation_constraint e NE_total_constraint | NASEM_net_energy_constraint. Oferta EL = 0,66 × EM total, comparada com total_energy_requirement |
| Oferta | EL de manutenção, crescimento e lactação calculadas separadamente | EL NASEM preenchida em lactation_energy. Campos de manutenção e crescimento recebem zero |
| Parecer | NutritionEvaluator e propriedade de aprovação comuns | Mesmo avaliador e mesma propriedade, consultando os campos específicos |

Animal.calculate_nutrition_requirements seleciona o calculador pelo padrão do animal. HerdManager configura o padrão do calculador de oferta. A fotografia do otimizador confirma o padrão e as restrições em cada tentativa. O replay define explicitamente o padrão ao reconstruir a oferta. A convergência das duas rotas no avaliador comum é a relação demonstrada. Nenhuma chamada cruzada entre calculadores de exigências foi identificada nestes casos.

No NRC, por exemplo, o curral em crescimento recebeu oferta nativa de 7,047234 Mcal de manutenção para exigência de 6,847407 Mcal. No NASEM, a oferta específica foi zero nos registros observados, inclusive no mesmo tipo de curral. O resíduo oficial é 0 − (manutenção + atividade). Para crescimento, é 0 − exigência de crescimento. A classificação depende do padrão e da categoria. O caminho NASEM usa peso, amido, CH₄ e N urinário na conversão para EM. O NRC usa o desconto de ingestão na energia digestível e converte EM em ofertas líquidas específicas. [Seleção de requisitos](../../RUFAS/biophysical/animal/animal.py#L2673) · [Oferta](../../RUFAS/biophysical/animal/nutrients/nutrition_supply_calculator.py#L85) · [Restrição](../../RUFAS/biophysical/animal/ration/ration_optimizer.py#L381).
