# Equações e ramificações implementadas

Os blocos usam notação executável em Python. Foram extraídos por análise sintática do commit oficial, com a expressão aritmética e os ramos preservados. O link após cada cabeçalho aponta para a função original, incluindo referências, parâmetros e unidades descritos no código.

## nrc_requirements_calculator.py

### NRCRequirementsCalculator.calculate_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L16). 

```python
maintenance_requirement, conceptus_weight, calf_birth_weight = cls._calculate_maintenance_energy_requirements(body_weight, mature_body_weight, day_of_pregnancy, body_condition_score_5, previous_temperature, animal_type)
growth_requirement, average_daily_gain, shrunk_body_weight = cls._calculate_growth_energy_requirements(body_weight, mature_body_weight, conceptus_weight, animal_type, parity, calving_interval, average_daily_gain_heifer)
pregnancy_requirement = cls._calculate_pregnancy_energy_requirements(day_of_pregnancy, calf_birth_weight)
lactation_requirement = cls._calculate_lactation_energy_requirements(animal_type, milk_fat, milk_true_protein, milk_lactose, milk_production)
dry_matter_intake = cls._calculate_dry_matter_intake(animal_type, body_weight, day_of_pregnancy, days_in_milk, milk_production, milk_fat, net_energy_diet_concentration, days_born)
protein_requirement = cls._calculate_protein_requirement(body_weight, conceptus_weight, day_of_pregnancy, animal_type, milk_production, milk_true_protein, calf_birth_weight, growth_requirement, average_daily_gain, shrunk_body_weight, dry_matter_intake, TDN_fraction)
calcium_requirement = cls._calculate_calcium_requirement(body_weight, mature_body_weight, day_of_pregnancy, animal_type, average_daily_gain, milk_production)
phosphorus_requirement = cls._calculate_phosphorus_requirement(body_weight, mature_body_weight, day_of_pregnancy, milk_production, animal_type, average_daily_gain, dry_matter_intake)
activity_requirement = cls._calculate_activity_energy_requirements(body_weight, housing, distance)
essential_amino_acids = EssentialAminoAcidRequirements(histidine=0.0, isoleucine=0.0, leucine=0.0, lysine=0.0, methionine=0.0, phenylalanine=0.0, threonine=0.0, thryptophan=0.0, valine=0.0)
return NutritionRequirements(maintenance_energy=maintenance_requirement, growth_energy=growth_requirement, pregnancy_energy=pregnancy_requirement, lactation_energy=lactation_requirement, metabolizable_protein=protein_requirement, calcium=calcium_requirement, phosphorus=phosphorus_requirement, process_based_phosphorus=process_based_phosphorus_requirement, dry_matter=dry_matter_intake, activity_energy=activity_requirement, essential_amino_acids=essential_amino_acids)
```

### NRCRequirementsCalculator._calculate_maintenance_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L172). [AN.NRC.1] [AN.NRC.2] [AN.NRC.3] [AN.NRC.4] [AN.NRC.5] [AN.NRC.6] [AN.NRC.7]

```python
calf_birth_weight = mature_body_weight * 0.06275 if day_of_pregnancy else 0.0
conceptus_weight = 0.0
if day_of_pregnancy and day_of_pregnancy > 190:
    conceptus_weight = (18 + (day_of_pregnancy - 190) * 0.665) * (calf_birth_weight / 45)
if animal_type in [AnimalType.LAC_COW, AnimalType.DRY_COW]:
    net_energy_maintenance = 0.08 * (body_weight - conceptus_weight) ** 0.75
elif animal_type in [AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III]:
    body_condition_score_9 = (body_condition_score_5 - 1) * 2 + 1
    net_energy_maintenance = (body_weight - conceptus_weight) ** 0.75 * (0.086 * (0.8 + (body_condition_score_9 - 1) * 0.05)) + 0.0007 * (20 - previous_temperature)
return (net_energy_maintenance, conceptus_weight, calf_birth_weight)
```

### NRCRequirementsCalculator._calculate_growth_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L239). [AN.NRC.13], [AN.NRC.14], [AN.NRC.15], [AN.NRC.16], [AN.NRC.17], [AN.NRC.18], [AN.NRC.19] [AN.NRC.20], [AN.NRC.21], [AN.NRC.22], [AN.NRC.23], [AN.NRC.24]

```python
mature_shrunk_body_weight = 0.96 * mature_body_weight
shrunk_body_weight = 0.96 * body_weight
equivalent_shrunk_body_weight = (shrunk_body_weight - conceptus_weight) * (478 / mature_shrunk_body_weight)
if animal_type in [AnimalType.LAC_COW, AnimalType.DRY_COW]:
    if parity == 1 and calving_interval != 0:
        average_daily_gain = (0.92 - 0.82) * mature_shrunk_body_weight / calving_interval
    elif parity == 2 and calving_interval != 0:
        average_daily_gain = (1 - 0.92) * mature_shrunk_body_weight / calving_interval
    else:
        average_daily_gain = 0.0
elif animal_type in [AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III]:
    average_daily_gain = max(average_daily_gain_heifer, 0.0)
equivalent_empty_gain = 0.956 * average_daily_gain
equivalent_shrunk_body_weight = 0.891 * equivalent_shrunk_body_weight
net_energy_growth = 0.0635 * equivalent_shrunk_body_weight ** 0.75 * equivalent_empty_gain ** 1.097
return (net_energy_growth, average_daily_gain, equivalent_shrunk_body_weight)
```

### NRCRequirementsCalculator._calculate_pregnancy_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L309). [AN.NRC.25], [AN.NRC.26]

```python
if day_of_pregnancy is None:
    metabolizable_energy_pregnancy_req = 0.0
elif day_of_pregnancy > 190:
    metabolizable_energy_pregnancy_req = (2 * 0.00159 * day_of_pregnancy - 0.0352) * (calf_birth_weight / (45 * 0.14))
else:
    metabolizable_energy_pregnancy_req = 0.0
net_energy_pregnancy = metabolizable_energy_pregnancy_req * 0.64
return net_energy_pregnancy
```

### NRCRequirementsCalculator._calculate_protein_requirement

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L350). [AN.NRC.29], [AN.NRC.31], [AN.NRC.32],[AN.NRC.33], [AN.NRC.34],[AN.NRC.35], [AN.NRC.36], [AN.NRC.37],[AN.NRC.38]

```python
bacteria_estimate = dry_matter_intake_estimate * GeneralConstants.KG_TO_GRAMS * TDN_conc * 0.13
maintenance = 0.3 * (body_weight - conceptus_weight) ** 0.6 + 4.1 * (body_weight - conceptus_weight) ** 0.5 + (dry_matter_intake_estimate * GeneralConstants.KG_TO_GRAMS * 0.03 - 0.5 * (bacteria_estimate / 0.8 - bacteria_estimate)) + 0.4 * 11.8 * dry_matter_intake_estimate / 0.67
if average_daily_gain == 0:
    net_growth = 0.0
else:
    net_growth = average_daily_gain * (268 - 29.4 * (net_energy_growth / average_daily_gain))
if equivalent_shrunk_body_weight <= 478:
    metabolizable_to_net_efficiency = (83.4 - 0.114 * equivalent_shrunk_body_weight) / 100
else:
    metabolizable_to_net_efficiency = 0.28908
metabolizable_growth = net_growth / metabolizable_to_net_efficiency
if day_of_pregnancy is None:
    pregnancy = 0.0
elif day_of_pregnancy > 190:
    pregnancy = (0.69 * day_of_pregnancy - 69.2) * (calf_birth_weight / (45 * 0.33))
else:
    pregnancy = 0.0
if animal_type in [AnimalType.LAC_COW]:
    lactation = milk_production * (milk_true_protein / 100) * (GeneralConstants.KG_TO_GRAMS / 0.67)
if animal_type in [AnimalType.LAC_COW]:
    metabolizable_protein_requirement = maintenance + metabolizable_growth + pregnancy + lactation
elif animal_type in [AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III, AnimalType.DRY_COW]:
    metabolizable_protein_requirement = maintenance + metabolizable_growth + pregnancy
return float(metabolizable_protein_requirement)
```

### NRCRequirementsCalculator._calculate_calcium_requirement

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L461). [AN.NRC.39],[AN.NRC.41], [AN.NRC.43], [AN.NRC.45],[AN.NRC.47], [AN.NRC.49]

```python
if animal_type in [AnimalType.LAC_COW]:
    maintenance = 0.031 * body_weight + 0.08 * (body_weight / 100)
elif animal_type in [AnimalType.DRY_COW]:
    maintenance = 0.0154 * body_weight + 0.08 * (body_weight / 100)
elif animal_type in [AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III]:
    maintenance = 0.0154 * body_weight + 0.08 * (body_weight / 100)
growth = 9.83 * mature_body_weight ** 0.22 * body_weight ** (-0.22) * (average_daily_gain / 0.96)
if day_of_pregnancy is None:
    pregnancy = 0.0
elif day_of_pregnancy > 190:
    pregnancy = 0.02456 * exp((0.05581 - 7e-05 * day_of_pregnancy) * day_of_pregnancy) - 0.02456 * exp((0.05581 - 7e-05 * (day_of_pregnancy - 1)) * (day_of_pregnancy - 1))
else:
    pregnancy = 0.0
if animal_type in [AnimalType.LAC_COW]:
    lactation = 1.22 * milk_production
    calcium_requirement: float = maintenance + growth + pregnancy + lactation
elif animal_type in [AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III, AnimalType.DRY_COW]:
    calcium_requirement = maintenance + growth + pregnancy
return calcium_requirement
```

### NRCRequirementsCalculator._calculate_phosphorus_requirement

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L527). [AN.NRC.42], [AN.NRC.44], [AN.NRC.46],[AN.NRC.48], [AN.NRC.50]

```python
growth: float = (1.2 + 4.635 * mature_body_weight ** 0.22 * body_weight ** (-0.22)) * (average_daily_gain / 0.96)
if day_of_pregnancy is None:
    pregnancy: float = 0.0
elif day_of_pregnancy > 190:
    pregnancy = 0.02743 * exp((0.05527 - 7.5e-05 * day_of_pregnancy) * day_of_pregnancy) - 0.02743 * exp((0.05527 - 7.5e-05 * (day_of_pregnancy - 1)) * (day_of_pregnancy - 1))
else:
    pregnancy = 0.0
if animal_type in [AnimalType.LAC_COW]:
    maintenance: float = 1 * dry_matter_intake_estimate + 0.002 * body_weight
    lactation: float = 0.9 * milk_production
    phosphorus_requirement: float = growth + pregnancy + lactation + maintenance
elif animal_type in [AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III, AnimalType.DRY_COW]:
    maintenance = 0.8 * dry_matter_intake_estimate + 0.002 * body_weight
    phosphorus_requirement = growth + pregnancy + maintenance
return phosphorus_requirement
```

### NRCRequirementsCalculator._calculate_dry_matter_intake

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L591). [AN.NRC.51], [AN.NRC.52], [AN.NRC.53], [AN.NRC.54], [AN.NRC.55]

```python
if net_energy_diet_concentration < 1.0:
    DivFact = 0.95
else:
    DivFact = net_energy_diet_concentration
if animal_type in [AnimalType.LAC_COW]:
    fat_corrected_milk_kg = 0.4 * milk_production + 15 * milk_fat * (milk_production / 100)
    dry_matter_intake_estimate: float = (0.372 * fat_corrected_milk_kg + 0.0968 * body_weight ** 0.75) * (1 - exp(-0.192 * (days_in_milk / 7 + 3.67)))
elif animal_type in [AnimalType.DRY_COW]:
    dry_matter_intake_estimate = (1.97 - 0.75 * exp(0.16 * (day_of_pregnancy - 280))) / 100 * body_weight
else:
    if days_born and days_born > 365:
        value_to_use = 0.1128
    else:
        value_to_use = 0.0869
    dry_matter_intake_estimate = body_weight ** 0.75 * (0.2435 * DivFact - 0.0466 * DivFact ** 2 - value_to_use) / DivFact
    if day_of_pregnancy and day_of_pregnancy >= 210:
        adjustment_factor = 1 + (210 - day_of_pregnancy) * 0.0025
        dry_matter_intake_estimate -= adjustment_factor
return max(dry_matter_intake_estimate, AnimalModuleConstants.MINIMUM_DAILY_DMI_RATIO * body_weight, AnimalModuleConstants.MINIMUM_DMI)
```

### NRCRequirementsCalculator._calculate_activity_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nrc_requirements_calculator.py#L672). [AN.NRC.8],[AN.NRC.9], [AN.NRC.10], [AN.NRC.11], [AN.NRC.12]

```python
distance_km = distance * GeneralConstants.M_TO_KM
if housing == 'Grazing':
    net_energy_activity1: float = 0.0012 * body_weight
else:
    net_energy_activity1 = 0.0
net_energy_activity: float = distance_km * 0.00045 * body_weight + net_energy_activity1
return net_energy_activity
```

## nasem_requirements_calculator.py

### NASEMRequirementsCalculator.calculate_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L20). 

```python
maintenance_requirement, gravid_uterine_weight, uterine_weight = cls._calculate_maintenance_energy_requirements(body_weight, mature_body_weight, day_of_pregnancy, days_in_milk)
growth_requirement, average_daily_gain, frame_weight_gain = cls._calculate_growth_energy_requirements(body_weight, mature_body_weight, average_daily_gain_heifer, animal_type, parity, calving_interval)
pregnancy_requirement, gravid_uterine_weight_gain = cls._calculate_pregnancy_energy_requirements(lactating, day_of_pregnancy, days_in_milk, gravid_uterine_weight, uterine_weight)
lactation_requirement = cls._calculate_lactation_energy_requirements(animal_type, milk_fat, milk_true_protein, milk_lactose, milk_production)
dry_matter_intake = cls._calculate_dry_matter_intake(body_weight, mature_body_weight, days_in_milk, lactating, lactation_requirement, parity, body_condition_score_5, ndf_percentage)
protein_requirement = cls._calculate_protein_requirement(lactating, body_weight, frame_weight_gain, tissue_weight_change, gravid_uterine_weight_gain, dry_matter_intake, milk_true_protein, milk_production, ndf_percentage)
calcium_requirement = cls._calculate_calcium_requirement(body_weight, mature_body_weight, day_of_pregnancy, average_daily_gain, dry_matter_intake, milk_true_protein, milk_production, parity)
phosphorus_requirement = cls._calculate_phosphorus_requirement(body_weight, mature_body_weight, animal_type, day_of_pregnancy, average_daily_gain, dry_matter_intake, milk_true_protein, milk_production, parity)
activity_requirement = cls._calculate_activity_energy_requirements(body_weight, housing, distance)
essential_amino_acids = AMINO_ACID_CALCULATOR.calculate_essential_amino_acid_requirements(animal_type=animal_type, lactating=lactating, body_weight=body_weight, frame_weight_gain=frame_weight_gain, gravid_uterine_weight_gain=gravid_uterine_weight_gain, dry_matter_intake_estimate=dry_matter_intake, milk_true_protein=milk_true_protein, milk_production=milk_production, NDF_conc=ndf_percentage)
return NutritionRequirements(maintenance_energy=maintenance_requirement, growth_energy=growth_requirement, pregnancy_energy=pregnancy_requirement, lactation_energy=lactation_requirement, metabolizable_protein=protein_requirement, calcium=calcium_requirement, phosphorus=phosphorus_requirement, process_based_phosphorus=process_based_phosphorus_requirement, dry_matter=dry_matter_intake, activity_energy=activity_requirement, essential_amino_acids=essential_amino_acids)
```

### NASEMRequirementsCalculator._calculate_maintenance_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L175). [AN.NSM.1], [AN.NSM.2], [AN.NSM.3], [AN.NSM.4], [AN.NSM.5]

```python
if day_of_pregnancy is None:
    net_energy_maintenance = 0.1 * body_weight ** 0.75
    gravid_uterine_weight = 0.0
    uterine_weight = 0.0
else:
    calf_birth_weight = mature_body_weight * 0.06275
    gravid_uterine_weight = calf_birth_weight * 1.825 * exp(-(0.0243 - 2.45e-05 * day_of_pregnancy) * (280 - day_of_pregnancy))
    if days_in_milk is None:
        days_in_milk = 0
    uterine_weight = (calf_birth_weight * 0.2288 - 0.204) * exp(-0.2 * days_in_milk) + 0.204
    net_energy_maintenance = 0.1 * (body_weight - gravid_uterine_weight - uterine_weight) ** 0.75
return (net_energy_maintenance, gravid_uterine_weight, uterine_weight)
```

### NASEMRequirementsCalculator._calculate_growth_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L233). [AN.NSM.11], [AN.NSM.12], [AN.NSM.13], [AN.NSM.14], [AN.NSM.15], [AN.NSM.16], [AN.NSM.17]

```python
MSBW = 0.96 * mature_body_weight
if animal_type in [AnimalType.LAC_COW, AnimalType.DRY_COW]:
    if parity == 1 and calving_interval != 0:
        average_daily_gain = (0.92 - 0.82) * MSBW / calving_interval
    elif parity == 2 and calving_interval != 0:
        average_daily_gain = (1 - 0.92) * MSBW / calving_interval
    else:
        average_daily_gain = 0.0
elif animal_type in [AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III]:
    average_daily_gain = max(average_daily_gain_heifer, 0.0)
else:
    average_daily_gain = 0.0
EBG = 0.85 * average_daily_gain
if average_daily_gain == 0:
    average_daily_gain = 1e-05
FatADG = (0.067 + 0.375 * (body_weight / mature_body_weight)) * EBG / average_daily_gain
ProtADG = (0.201 - 0.081 * (body_weight / mature_body_weight)) * EBG / average_daily_gain
frame_weight_gain = FatADG + ProtADG
REFADG = 9.4 * FatADG + 5.55 * ProtADG
net_energy_growth = REFADG / 0.61
return (net_energy_growth, average_daily_gain, frame_weight_gain)
```

### NASEMRequirementsCalculator._calculate_pregnancy_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L307). [AN.NSM.18], [AN.NSM.19], [AN.NSM.20]

```python
if day_of_pregnancy is not None:
    gravid_uterine_weight_gain = (0.0243 - 2.45e-05 * day_of_pregnancy) * gravid_uterine_weight
elif lactating and days_in_milk < 100:
    gravid_uterine_weight_gain = -0.2 * days_in_milk * (uterine_weight - 0.204)
else:
    gravid_uterine_weight_gain = 0.0
if gravid_uterine_weight_gain > 0:
    net_energy_pregnancy = gravid_uterine_weight_gain * (0.882 / 0.14) * 0.66
else:
    net_energy_pregnancy = gravid_uterine_weight_gain * (0.882 / 0.14)
return (net_energy_pregnancy, gravid_uterine_weight_gain)
```

### NASEMRequirementsCalculator._calculate_protein_requirement

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L368). [AN.NSM.23],[AN.NSM.24],[AN.NSM.25],[AN.NSM.26],[AN.NSM.27], [AN.NSM.28],[AN.NSM.29],[AN.NSM.30],[AN.NSM.31], [AN.NSM.36], [AN.NSM.37], [AN.NSM.38], [AN.NSM.39]

```python
scurf_net_protein_req: float = 0.2 * body_weight ** 0.6 * 0.85
endogenous_urine_protein_req: float = 53 * UserConstants.NITROGEN_TO_PROTEIN * body_weight * 0.001
metabolic_fecal_crude_protein_req: float = (11.62 + 0.134 * NDF_conc) * dry_matter_intake_estimate
net_metabolic_fecal_crude_protein_req: float = metabolic_fecal_crude_protein_req * 0.73
frame_growth_net_req: float = frame_weight_gain * 0.11 * 0.86
tissue_growth_net_req: float = tissue_weight_change * 0.08 * 0.86
gestation_net_protein_req: float = gravid_uterine_weight_gain * 125
milk_net_protein_req: float = milk_true_protein * GeneralConstants.PERCENTAGE_TO_FRACTION * milk_production * GeneralConstants.KG_TO_GRAMS
target_efficiencies_metabolic_protein: float = 0.69
if lactating:
    metabolizable_protein_requirement: float = (scurf_net_protein_req + net_metabolic_fecal_crude_protein_req + milk_net_protein_req + frame_growth_net_req + tissue_growth_net_req) / target_efficiencies_metabolic_protein
else:
    metabolizable_protein_requirement = (scurf_net_protein_req + net_metabolic_fecal_crude_protein_req) / target_efficiencies_metabolic_protein + (frame_growth_net_req + tissue_growth_net_req) / 0.4
gestation_denominator = 0.33 if gestation_net_protein_req > 0.0 else 1.0
metabolizable_protein_requirement += gestation_net_protein_req / gestation_denominator + endogenous_urine_protein_req
return metabolizable_protein_requirement
```

### NASEMRequirementsCalculator._calculate_calcium_requirement

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L467). [AN.NSM.40], [AN.NSM.42], [AN.NSM.44], [AN.NSM.46], [AN.NSM.48]

```python
maintenance_req: float = 0.9 * dry_matter_intake_estimate
if parity <= 2:
    growth_req: float = 9.83 * mature_body_weight ** (-0.22) * body_weight ** (-0.22) * average_daily_gain
else:
    growth_req = 0.0
if day_of_pregnancy is None:
    pregnancy_req: float = 0.0
else:
    pregnancy_req = 0.02456 * exp((0.05581 - 7e-05 * day_of_pregnancy) * day_of_pregnancy) - 0.02456 * exp((0.05581 - 7e-05 * (day_of_pregnancy - 1)) * (day_of_pregnancy - 1)) * (body_weight / 715)
lactation_req: float = (0.295 + 0.239 * milk_true_protein) * milk_production
calcium_requirement: float = maintenance_req + growth_req + pregnancy_req + lactation_req
return max(calcium_requirement, AnimalModuleConstants.MINIMUM_CALCIUM)
```

### NASEMRequirementsCalculator._calculate_phosphorus_requirement

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L536). [AN.NSM.41], [AN.NSM.43], [AN.NSM.45], [AN.NSM.47], [AN.NSM.49]

```python
if animal_type in [AnimalType.LAC_COW]:
    maintenance_req: float = dry_matter_intake_estimate + 0.0006 * body_weight
elif animal_type in [AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III, AnimalType.DRY_COW]:
    maintenance_req = 0.8 * dry_matter_intake_estimate + 0.0006 * body_weight
else:
    maintenance_req = 0.0
if parity <= 2:
    growth_req: float = (1.2 + 4.635 * mature_body_weight ** 0.22 * body_weight ** (-0.22)) * average_daily_gain
else:
    growth_req = 0.0
if day_of_pregnancy is None or day_of_pregnancy < 190:
    pregnancy_req: float = 0.0
else:
    pregnancy_req = (0.02743 * exp((0.05527 - 7.5e-05 * day_of_pregnancy) * day_of_pregnancy) - 0.02743 * exp((0.05527 - 7.5e-05 * (day_of_pregnancy - 1)) * (day_of_pregnancy - 1))) * body_weight / 715
lactation_req = milk_production * (0.49 + 0.13 * milk_true_protein)
phosphorus_requirement: float = maintenance_req + growth_req + pregnancy_req + lactation_req
return max(phosphorus_requirement, AnimalModuleConstants.MINIMUM_PHOSPHORUS)
```

### NASEMRequirementsCalculator._calculate_dry_matter_intake

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L619). [AN.NSM.50],[AN.NSM.51]

```python
if lactating:
    parity_adjustment_factor = 1 if parity > 1 else 0
    dry_matter_intake_estimate = (3.7 + parity_adjustment_factor * 5.7 + 0.305 * net_energy_lactation + 0.022 * body_weight + (-0.689 - 1.87 * parity_adjustment_factor) * body_condition_score_5) * (1 - (0.212 + parity_adjustment_factor * 0.136) * exp(-0.053 * days_in_milk))
else:
    dry_matter_intake_estimate = 0.0226 * mature_body_weight * (1 - exp(-1.47 * (body_weight / mature_body_weight))) - 0.082 * (NDF_conc - (23.1 + 56 * (body_weight / mature_body_weight) - 30.6 * (body_weight / mature_body_weight) ** 2.0))
return float(max(dry_matter_intake_estimate, AnimalModuleConstants.MINIMUM_DAILY_DMI_RATIO * body_weight, AnimalModuleConstants.MINIMUM_DMI))
```

### NASEMRequirementsCalculator._calculate_activity_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nasem_requirements_calculator.py#L702). [AN.NSM.6]. [AN.NSM.7], [AN.NSM.8], [AN.NSM.9], [AN.NSM.10]

```python
distance_km = distance * GeneralConstants.M_TO_KM
if housing == 'Barn':
    net_energy_activity = distance_km * 0.00035 * body_weight
elif housing == 'Grazing':
    nonpasturekgDMI: float = 1.0
    net_energy_activity = distance_km * body_weight * 0.75 * (600 - 12 * nonpasturekgDMI) / 600
else:
    net_energy_activity = 0.0
return net_energy_activity
```

## nutrition_requirements_calculator.py

### NutritionRequirementsCalculator._calculate_lactation_energy_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_requirements_calculator.py#L10). [AN.NRC.27] [AN.NRC.28] [AN.NSM.21] [AN.NSM.22]

```python
if animal_type in [AnimalType.LAC_COW]:
    milk_energy_Mcal_per_kg = 0.0929 * milk_fat + 0.0547 / 0.93 * milk_true_protein + 0.0395 * milk_lactose
    net_energy_lactation = milk_energy_Mcal_per_kg * milk_production
else:
    net_energy_lactation = 0.0
return net_energy_lactation
```

## calf_ration_manager.py

### CalfRationManager.calculate_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/calf_ration_manager.py#L43). 

```python
whole_milk_intake = animal_intake['whole_milk_intake']
milk_replacer_intake = animal_intake['milk_replacer_intake']
starter_intake = animal_intake['starter_intake']
me_intake = animal_intake['me_intake']
milk_crude_protein_intake = animal_intake['milk_cp_intake']
starter_crude_protein_intake = animal_intake['starter_cp_intake']
cp_intake = animal_intake['cp_intake']
apparent_digestible_protein_intake = animal_intake['adp_intake']
milk_me_proportion = animal_intake['milk_me_proportion']
starter_me_proportion = animal_intake['starter_me_proportion']
milk_proportion = animal_intake['milk_proportion']
starter_proportion = animal_intake['starter_proportion']
t_factor = 0.0
if days_born <= 60:
    if temp < -30:
        t_factor = 1.34
    elif temp < 15:
        t_factor = -0.0272 * temp + 0.4751
elif temp < -30:
    t_factor = 1.07
elif temp <= 5:
    t_factor = -0.0271 * temp + 0.2002
maintenance_net_energy = 0.086 * body_weight ** 0.75 * (1 + t_factor)
maintenance_metabolizable_energy = maintenance_net_energy / (0.86 * milk_proportion + 0.75 * starter_proportion)
biological_value = 0.8 * milk_crude_protein_intake / cp_intake + 0.7 * starter_crude_protein_intake / cp_intake
endogenous_urine_n_loss = 0.0002 * body_weight ** 0.75 * GeneralConstants.KG_TO_GRAMS
metabolic_fecal_n = (0.0019 * (whole_milk_intake + milk_replacer_intake) + 0.0033 * starter_intake) * GeneralConstants.KG_TO_GRAMS
maintentenance_apparent_digestible_protein = 6.25 * (1 / biological_value * (endogenous_urine_n_loss + metabolic_fecal_n) - metabolic_fecal_n)
growth_metabolizable_energy = me_intake - maintenance_metabolizable_energy
growth_net_energy = growth_metabolizable_energy * (0.69 * milk_me_proportion + 0.57 * starter_me_proportion)
energy_allowable_gain = 0
if growth_net_energy >= 0:
    energy_allowable_gain = exp(0.833 * log(1.19 * growth_net_energy / (0.69 * body_weight ** 0.355)))
apparent_digestible_protein_allowable_gain = (apparent_digestible_protein_intake - maintentenance_apparent_digestible_protein) * biological_value / 0.188 * GeneralConstants.GRAMS_TO_KG
live_weight_change = min(energy_allowable_gain, apparent_digestible_protein_allowable_gain)
nutrient_requirements = {'ne_maint': maintenance_net_energy, 'me_maint': maintenance_metabolizable_energy, 'biological_value': biological_value, 'endo_urine_N': endogenous_urine_n_loss, 'meta_fecal_N': metabolic_fecal_n, 'adp_maint': maintentenance_apparent_digestible_protein, 'me_gain': growth_metabolizable_energy, 'ne_gain': growth_net_energy, 'energy_allow_gain': energy_allowable_gain, 'adp_allow_gain': apparent_digestible_protein_allowable_gain, 'live_weight_change': live_weight_change}
return nutrient_requirements
```

### CalfRationManager.calculate_intake

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/calf_ration_manager.py#L146). 

```python
whole_milk = next((feed for feed in available_feeds if feed.rufas_id == WHOLE_MILK_ID), None)
milk_replacer = next((feed for feed in available_feeds if feed.rufas_id == MILK_REPLACER_ID), None)
starter = next((feed for feed in available_feeds if feed.rufas_id == STARTER_ID))
wean_start = wean_day - wean_length - 1
milk_reduct = round(0.5 * wean_length)
wean_fraction = 1 - milk_reduct / (wean_length + 1)
if (is_standard_nasem := (nutrient_standard == NutrientStandard.NASEM)):
    starter_digestible_energy = starter.DE_Base
else:
    starter_digestible_energy = starter.DE
if cls.milk_type == CalfMilkType.WHOLE:
    whole_milk_digestible_energy = whole_milk.DE_Base if is_standard_nasem is True else whole_milk.DE
    whole_milk_intake = 0.1 * birth_weight * whole_milk.DM * GeneralConstants.PERCENTAGE_TO_FRACTION
    whole_milk_metabolizable_energy = 0.96 * whole_milk_digestible_energy
    whole_milk_crude_protein = whole_milk.CP
    milk_replacer_intake, milk_replacer_metabolizable_energy, milk_replacer_crude_protein = (0.0, 0.0, 0.0)
    milk_intake_wean = whole_milk_intake * wean_fraction
else:
    whole_milk_intake, whole_milk_metabolizable_energy, whole_milk_crude_protein = (0.0, 0.0, 0.0)
    milk_replacer_digestible_energy = milk_replacer.DE_Base if is_standard_nasem is True else milk_replacer.DE
    milk_replacer_intake = 0.1 * birth_weight * milk_replacer.DM * GeneralConstants.PERCENTAGE_TO_FRACTION
    milk_replacer_metabolizable_energy = 0.96 * milk_replacer_digestible_energy
    milk_replacer_crude_protein = milk_replacer.CP
    milk_intake_wean = milk_replacer_intake * wean_fraction
if body_weight <= 50.0:
    starter_intake = 0.01
elif 50.0 < body_weight <= 69.365:
    starter_intake = -0.24783 + 0.0049567 * body_weight
else:
    starter_intake = -6.2263 + 0.091145 * body_weight
dry_matter_intake = whole_milk_intake + milk_replacer_intake + starter_intake
starter_metabolizable_energy = 1.01 * starter_digestible_energy - 0.45 + 0.0046 * (starter_digestible_energy - 3)
milk_me_intake = whole_milk_metabolizable_energy * whole_milk_intake + milk_replacer_metabolizable_energy * milk_replacer_intake
starter_me_intake = starter_metabolizable_energy * starter_intake
me_intake = milk_me_intake + starter_me_intake
milk_me_proportion = milk_me_intake / me_intake
starter_me_proportion = starter_me_intake / me_intake
milk_cp_intake = GeneralConstants.PERCENTAGE_TO_FRACTION * (whole_milk_crude_protein * whole_milk_intake + milk_replacer_crude_protein * milk_replacer_intake)
starter_cp_intake = GeneralConstants.PERCENTAGE_TO_FRACTION * starter.CP * starter_intake
total_cp_intake = milk_cp_intake + starter_cp_intake
adp_intake = (0.93 * milk_cp_intake / total_cp_intake + 0.75 * starter_cp_intake / total_cp_intake) * GeneralConstants.KG_TO_GRAMS
milk_proportion = (whole_milk_intake + milk_replacer_intake) / dry_matter_intake
starter_proportion = starter_intake / dry_matter_intake
animal_intake = {'whole_milk_intake': whole_milk_intake, 'milk_replacer_intake': milk_replacer_intake, 'starter_intake': starter_intake, 'wean_start': wean_start, 'milk_reduction': milk_reduct, 'milk_intake_wean': milk_intake_wean, 'dry_matter_intake': dry_matter_intake, 'me_intake': me_intake, 'milk_cp_intake': milk_cp_intake, 'starter_cp_intake': starter_cp_intake, 'cp_intake': total_cp_intake, 'adp_intake': adp_intake, 'milk_me_proportion': milk_me_proportion, 'starter_me_proportion': starter_me_proportion, 'milk_proportion': milk_proportion, 'starter_proportion': starter_proportion}
return animal_intake
```

## amino_acid.py

### AminoAcidCalculator.calculate_essential_amino_acid_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/amino_acid.py#L172). 

```python
total_amino_acid_requirements: EssentialAminoAcidRequirements = EssentialAminoAcidRequirements(histidine=0.0, isoleucine=0.0, leucine=0.0, lysine=0.0, methionine=0.0, phenylalanine=0.0, threonine=0.0, thryptophan=0.0, valine=0.0)
if animal_type in [AnimalType.CALF, AnimalType.HEIFER_I, AnimalType.HEIFER_II, AnimalType.HEIFER_III]:
    return total_amino_acid_requirements
NPscurf: float = 0.2 * body_weight ** 0.6 * 0.85
CPMFP: float = (11.62 + 0.134 * NDF_conc) * dry_matter_intake_estimate
NPMFP: float = CPMFP * 0.73
NPGrowth: float = frame_weight_gain * 0.11 * 0.86
NPGest: float = gravid_uterine_weight_gain * 125
NPMilk: float = milk_true_protein / 100 * milk_production * GeneralConstants.KG_TO_GRAMS
target_efficiency_gest: float = 0.33
target_efficiency_growth: float = 0.4
for amino_acid in asdict(total_amino_acid_requirements).keys():
    net_AA_scurf: float = self._calculate_scurf(amino_acid, NPscurf)
    net_AA_End_Urine: float = self._calculate_endogenous_urinary_excretion(amino_acid, body_weight)
    net_AA_MFP: float = self._calculate_metabolic_fecal_protein(amino_acid, NPMFP)
    net_AA_Growth: float = self._calculate_growth(amino_acid, NPGrowth)
    net_AA_Gest: float = self._calculate_pregnancy(amino_acid, NPGest)
    if lactating:
        net_AA_Milk: float = self._calculate_lactation(amino_acid, NPMilk)
        amino_acid_value = float((net_AA_scurf + net_AA_MFP + net_AA_Growth + net_AA_Milk) / ESSENTIAL_AMINO_ACID_TARGET_EFFICIENCIES[amino_acid] + net_AA_Gest / target_efficiency_gest + net_AA_End_Urine)
        setattr(total_amino_acid_requirements, amino_acid, amino_acid_value)
    else:
        amino_acid_value = float((net_AA_scurf + net_AA_MFP) / ESSENTIAL_AMINO_ACID_TARGET_EFFICIENCIES[amino_acid] + net_AA_Growth / target_efficiency_growth + net_AA_Gest / target_efficiency_gest + net_AA_End_Urine)
        setattr(total_amino_acid_requirements, amino_acid, amino_acid_value)
return total_amino_acid_requirements
```

### AminoAcidCalculator._calculate_scurf

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/amino_acid.py#L291). 

```python
return NPscurf * AMINO_ACID_COMPOSITION[amino_acid]['scurf'] / 100
```

### AminoAcidCalculator._calculate_endogenous_urinary_excretion

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/amino_acid.py#L309). 

```python
return 0.01 * 6.25 * body_weight * AMINO_ACID_COMPOSITION[amino_acid]['whole_empty_body'] / 100
```

### AminoAcidCalculator._calculate_metabolic_fecal_protein

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/amino_acid.py#L327). 

```python
return NPMFP * AMINO_ACID_COMPOSITION[amino_acid]['metabolic_fecal'] / 100
```

### AminoAcidCalculator._calculate_growth

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/amino_acid.py#L345). 

```python
return NPGrowth * AMINO_ACID_COMPOSITION[amino_acid]['whole_empty_body'] / 100
```

### AminoAcidCalculator._calculate_pregnancy

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/amino_acid.py#L363). 

```python
return NPGest * AMINO_ACID_COMPOSITION[amino_acid]['whole_empty_body'] / 100
```

### AminoAcidCalculator._calculate_lactation

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/ration/amino_acid.py#L381). 

```python
return NPMilk * AMINO_ACID_COMPOSITION[amino_acid]['milk'] / 100
```

## nutrition_evaluator.py

### NutritionEvaluator.evaluate_nutrition_supply

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L14). 

```python
heifer_energy_nutrition_checkers = {'maintenance': cls._calculate_activity_maintenance_energy_supplied, 'growth': cls._calculate_growth_energy_supplied, 'calcium': cls._calculate_calcium_supplied, 'phosphorus': cls._calculate_phosphorus_supplied, 'protein': cls._calculate_protein_supplied, 'ndf_supplied': cls._calculate_neutral_detergent_fiber_supplied, 'forage_ndf_supplied': cls._calculate_forage_neutral_detergent_fiber_supplied, 'fat_supplied': cls._calculate_fat_supplied, 'dry_matter': cls._calculate_dry_matter_intake}
cow_energy_nutrition_checkers = heifer_energy_nutrition_checkers | {'total_energy': cls._calculate_total_energy_supplied, 'lactation': cls._calculate_lactation_energy_supplied}
checkers = cow_energy_nutrition_checkers if is_cow else heifer_energy_nutrition_checkers
results = {name: method(requirements, supply) for name, method in checkers.items()}
evaluation = NutritionEvaluationResults(total_energy=results.get('total_energy'), maintenance_energy=results['maintenance'], lactation_energy=results.get('lactation'), growth_energy=results['growth'], calcium=results['calcium'], phosphorus=results['phosphorus'], metabolizable_protein=results['protein'], ndf_percent=results['ndf_supplied'], forage_ndf_percent=results['forage_ndf_supplied'], fat_percent=results['fat_supplied'], dry_matter=results['dry_matter'])
is_valid_ration = evaluation.is_valid_cow_ration if is_cow else evaluation.is_valid_heifer_ration
return (is_valid_ration, evaluation)
```

### NutritionEvaluator._calculate_total_energy_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L77). 

```python
energy_supplied: float = max(supply.maintenance_energy, supply.lactation_energy, supply.growth_energy)
return energy_supplied - requirements.total_energy_requirement
```

### NutritionEvaluator._calculate_activity_maintenance_energy_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L99). 

```python
energy_requirement = requirements.activity_energy + requirements.maintenance_energy
return supply.maintenance_energy - energy_requirement
```

### NutritionEvaluator._calculate_lactation_energy_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L123). 

```python
energy_requirement = requirements.lactation_energy + requirements.pregnancy_energy
return supply.lactation_energy - energy_requirement
```

### NutritionEvaluator._calculate_growth_energy_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L147). 

```python
return supply.growth_energy - requirements.growth_energy
```

### NutritionEvaluator._calculate_calcium_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L167). 

```python
return supply.calcium - requirements.calcium
```

### NutritionEvaluator._calculate_phosphorus_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L187). 

```python
requirement = max(requirements.phosphorus, requirements.process_based_phosphorus)
return supply.phosphorus - requirement
```

### NutritionEvaluator._calculate_protein_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L209). 

```python
upper_protein_limit = requirements.metabolizable_protein * AnimalModuleConstants.PROTEIN_UPPER_LIMIT_FACTOR
if supply.metabolizable_protein < requirements.metabolizable_protein:
    return supply.metabolizable_protein - requirements.metabolizable_protein
elif supply.metabolizable_protein > upper_protein_limit:
    return supply.metabolizable_protein - upper_protein_limit
else:
    return 0.0
```

### NutritionEvaluator._calculate_neutral_detergent_fiber_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L236). 

```python
if supply.dry_matter == 0.0:
    return 0.0
ndf_percentage = supply.ndf_supply / supply.dry_matter * GeneralConstants.FRACTION_TO_PERCENTAGE
if ndf_percentage < AnimalModuleConstants.MINIMUM_RATION_NDF:
    return ndf_percentage - AnimalModuleConstants.MINIMUM_RATION_NDF
elif ndf_percentage > AnimalModuleConstants.MAXIMUM_RATION_NDF:
    return ndf_percentage - AnimalModuleConstants.MAXIMUM_RATION_NDF
else:
    return 0.0
```

### NutritionEvaluator._calculate_forage_neutral_detergent_fiber_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L266). 

```python
if supply.dry_matter == 0.0:
    return 0.0
forage_ndf_percentage = supply.forage_ndf_supply / supply.dry_matter * GeneralConstants.FRACTION_TO_PERCENTAGE
return forage_ndf_percentage - AnimalModuleConstants.MINIMUM_RATION_FORAGE_NDF
```

### NutritionEvaluator._calculate_fat_supplied

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L293). 

```python
if supply.dry_matter == 0.0:
    return 0.0
fat_percentage = supply.fat_supply / supply.dry_matter * GeneralConstants.FRACTION_TO_PERCENTAGE
return AnimalModuleConstants.MAXIMUM_RATION_FAT - fat_percentage
```

### NutritionEvaluator._calculate_dry_matter_intake

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrition_evaluator.py#L317). 

```python
lower_dry_matter_limit = requirements.dry_matter * (1.0 - AnimalModuleConstants.DMI_CONSTRAINT_FRACTION)
upper_dry_matter_limit = requirements.dry_matter * (1.0 + AnimalModuleConstants.DMI_CONSTRAINT_FRACTION)
if supply.dry_matter < lower_dry_matter_limit:
    return supply.dry_matter - lower_dry_matter_limit
elif supply.dry_matter > upper_dry_matter_limit:
    return supply.dry_matter - upper_dry_matter_limit
else:
    return 0.0
```

## nutrients.py

### Nutrients.perform_daily_phosphorus_update

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L36). 

```python
self._calculate_phosphorus_requirements(nutrients_inputs)
self._calculate_total_animal_phosphorus()
```

### Nutrients.set_dry_matter_intake

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L41). 

```python
self._dry_matter_intake = dry_matter_intake
```

### Nutrients.set_phosphorus_intake

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L45). 

```python
self.phosphorus_intake = phosphorus_intake
```

### Nutrients._calculate_total_animal_phosphorus

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L49). 

```python
self.phosphorus_excess_in_diet = max(self.phosphorus_intake - self.phosphorus_requirement, 0)
previous_phosphorus_reserves = self.phosphorus_reserves
if self.phosphorus_intake < self.phosphorus_requirement:
    self.phosphorus_reserves = self.phosphorus_intake - self.phosphorus_requirement + self.phosphorus_reserves
elif self.phosphorus_intake >= self.phosphorus_requirement and self.phosphorus_reserves < 0:
    self.phosphorus_reserves = 0.7 * self.phosphorus_excess_in_diet + self.phosphorus_reserves
else:
    self.phosphorus_reserves = 0.0
self.total_phosphorus_in_animal = self.total_phosphorus_in_animal + self.phosphorus_for_gestation + self.phosphorus_for_growth + (self.phosphorus_reserves - previous_phosphorus_reserves)
```

### Nutrients._calculate_phosphorus_requirements

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L76). 

```python
self.phosphorus_endogenous_loss = self._calculate_phosphorus_endogenous_loss(nutrients_inputs)
urine_production_phosphorus = 2e-06 * nutrients_inputs.body_weight * GeneralConstants.KG_TO_GRAMS
self.phosphorus_for_growth = self._calculate_phosphorus_for_growth(nutrients_inputs)
self.phosphorus_for_gestation = self._calculate_gestational_phosphorus(nutrients_inputs)
self.phosphorus_for_gestation_required_for_calf += self.phosphorus_for_gestation
milk_phosphorus = self._calculate_milk_phosphorus(nutrients_inputs)
absorbed_phosphorus = self._calculate_absorbed_phosphorus(nutrients_inputs, milk_phosphorus, urine_production_phosphorus)
self.phosphorus_requirement = self._calculate_animal_phosphorus_requirement(nutrients_inputs, absorbed_phosphorus)
```

### Nutrients._calculate_phosphorus_endogenous_loss

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L97). 

```python
if not nutrients_inputs.animal_type.is_cow:
    return 0.0008 * self._dry_matter_intake * GeneralConstants.KG_TO_GRAMS
else:
    return 0.001 * self._dry_matter_intake * GeneralConstants.KG_TO_GRAMS
```

### Nutrients._calculate_phosphorus_for_growth

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L110). 

```python
if not nutrients_inputs.animal_type.is_cow or nutrients_inputs.body_weight < nutrients_inputs.mature_body_weight:
    return float((0.0012 + 0.004635 * nutrients_inputs.mature_body_weight ** 0.22 * nutrients_inputs.body_weight ** (-0.22)) * nutrients_inputs.daily_growth / 0.96 * GeneralConstants.KG_TO_GRAMS)
else:
    return 0.0
```

### Nutrients._calculate_gestational_phosphorus

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L134). 

```python
if nutrients_inputs.days_in_pregnancy >= 190:
    exp_1 = (0.05527 - 7.5e-05 * nutrients_inputs.days_in_pregnancy) * nutrients_inputs.days_in_pregnancy
    exp_2 = (0.05527 - 7.5e-05 * (nutrients_inputs.days_in_pregnancy - 1)) * (nutrients_inputs.days_in_pregnancy - 1)
    return (2.743e-05 * math.exp(exp_1) - 2.743e-05 * math.exp(exp_2)) * GeneralConstants.KG_TO_GRAMS
else:
    return 0.0
```

### Nutrients._calculate_milk_phosphorus

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L151). 

```python
if nutrients_inputs.is_milking:
    return 0.0009 * nutrients_inputs.daily_milk_produced * GeneralConstants.KG_TO_GRAMS
else:
    return 0.0
```

### Nutrients._calculate_absorbed_phosphorus

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L164). 

```python
if nutrients_inputs.animal_type.is_cow:
    return urine_production_phosphorus + self.phosphorus_endogenous_loss + self.phosphorus_for_growth + self.phosphorus_for_gestation + milk_phosphorus
elif nutrients_inputs.animal_type in [AnimalType.HEIFER_II, AnimalType.HEIFER_III]:
    return urine_production_phosphorus + self.phosphorus_endogenous_loss + self.phosphorus_for_growth + self.phosphorus_for_gestation
else:
    return urine_production_phosphorus + self.phosphorus_endogenous_loss + self.phosphorus_for_growth
```

### Nutrients._calculate_animal_phosphorus_requirement

[Código oficial e referências](https://github.com/RuminantFarmSystems/RuFaS/blob/1f133a85fda92f3642a8b61fc610f04617b27068/RUFAS/biophysical/animal/nutrients/nutrients.py#L195). 

```python
if nutrients_inputs.animal_type.is_cow and nutrients_inputs.is_milking:
    return absorbed_phosphorus / (1.86696 - 5.01238 * self.ration_phosphorus_concentration + 5.12286 * self.ration_phosphorus_concentration ** 2)
elif nutrients_inputs.animal_type == AnimalType.CALF:
    return absorbed_phosphorus / 0.9
else:
    return absorbed_phosphorus / 0.664
```
