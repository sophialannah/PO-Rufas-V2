# Testes e reprodução da Etapa 02B

Os testes acadêmicos exercitam preservação de vetor bruto, arredondamento original e zeros retidos, conversão MS/MN, violação de DMI, replay nutricional individual agregado, prova de Ca, cruzamento do limiar TDN, equivalência do CSV científico e integridade de todas as instâncias e comparações arquivadas. A execução anterior do Pytest oficial completo continua documentada na Etapa 02A, com 8.404 casos aprovados e uma falha de privilégio de symlink no Windows. A Etapa 02B executa os módulos oficiais pertinentes ao percurso da dieta, sem editar a suíte.

**Resultado observado.** A suíte acadêmica passou em 31 testes, com dois avisos conhecidos do Trust-Constr no caso inviável. Os três módulos oficiais pertinentes passaram em 540 testes. A falha de symlink e a divergência E2E em freestall das etapas anteriores ficaram fora desse recorte. Os três controles científicos desta etapa coincidiram com as respectivas capturas. [Log acadêmico](etapa02b/pytest-academico.log) · [JUnit acadêmico](etapa02b/pytest-academico.xml) · [Log oficial](etapa02b/pytest-oficial-pertinente.log) · [JUnit oficial](etapa02b/pytest-oficial-pertinente.xml)

Para reproduzir a captura em uma pasta nova, execute a partir da raiz da V2. Os três comandos usam a referência científica oficial, com uma janela de 121 dias, e geram um CSV de controle e outro de captura para cada configuração.

```powershell
$py = "$env:TEMP/rufas-v2-1f133-env/Scripts/python.exe"
$saida = "$env:TEMP/rufas-02b-replay"
foreach ($cenario in 'nrc-automatico', 'nrc', 'nasem') {
    & $py -X utf8 -m docs.reconstrucao_v2.etapa02b.cenarios $cenario --saida "$saida/cenarios"
}
& $py -X utf8 -m po_rufas_v2.validation_02b --saida $saida --repeticoes 5
& $py -X utf8 -m docs.reconstrucao_v2.etapa02b.consolidar --saida $saida
& $py -X utf8 -m pytest -q academic_tests
& $py -X utf8 -m pytest -q tests/test_biophysical/test_animal/test_ration tests/test_biophysical/test_animal/test_nutrients tests/test_biophysical/test_animal/test_pen
```

A consolidação publicada foi gerada com `python -X utf8 -m docs.reconstrucao_v2.etapa02b.consolidar` sobre as evidências na pasta padrão da documentação. O módulo de reexecução usa Python, NumPy e SciPy registrados no JSON de resultados. Os hashes de cada entrada e cada instância estão nos arquivos estruturados.
