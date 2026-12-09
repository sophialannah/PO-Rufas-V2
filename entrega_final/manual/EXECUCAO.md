# Execução em PowerShell

Use Python 3.12 instalado localmente e um PowerShell na raiz do repositório. O comando de bootstrap deve ser o executável real do Python da sua instalação, acessível pelo PATH. Em um ambiente Windows com launcher funcional também se pode usar py -3.12.

```powershell
python -m venv .venv-academica
$p = '.venv-academica/Scripts/python.exe'
& $p -m pip install -e . -r entrega_final/requirements.txt
& $p -m pip check

& $p -X utf8 -m docs.reconstrucao_v2.etapa05b.dinamica controle --dias 1 --saida .venv-academica/repro-nativa
& $p -X utf8 -m po_rufas_v2.etapa03 resolver --instancia nrc-automatico --metodo SLSQP --repeticoes 1
& $p -X utf8 -m po_rufas_v2.etapa03 resolver --instancia nrc-automatico --metodo trust-constr --repeticoes 1
& $p -X utf8 -m po_rufas_v2.etapa03 resolver --instancia nrc-automatico --metodo HiGHS-SLP --repeticoes 1
& $p -X utf8 -m po_rufas_v2.etapa03 comparar --instancia nrc-automatico --repeticoes 1

& $p -X utf8 -m docs.reconstrucao_v2.etapa05b.dinamica comparar --dias 7
Import-Csv docs/reconstrucao_v2/etapa05b/resultados/7d/comparacao.csv | Format-Table date,pen,highs_final_viable,highs_stock,highs_official
& $p -X utf8 -m entrega_final.sensibilidade
& $p -X utf8 -m entrega_final.consolidar
& $p -X utf8 -m entrega_final.gerar_documentos
& $p -X utf8 -m entrega_final.verificar_texto

& $p -m pytest -q academic_tests
& $p -m pytest -q tests/test_biophysical/test_feed_storage tests/test_biophysical/test_animal/test_pen/test_pen.py tests/test_biophysical/test_animal/test_ration/test_ration_optimizer.py tests/test_biophysical/test_animal/test_nutrients/test_nutrition_evaluator.py
& $p -m streamlit run entrega_final/app.py --server.address 127.0.0.1
```

O manifesto da sensibilidade reaproveita cada cenário compatível. Use --saida com um caminho novo quando alterar dados ou código. O consolidado e a interface leem a série oficial da entrega em entrega_final/evidencias/sensibilidade. As janelas observacionais são anteriores e a interface somente consulta suas saídas. O ambiente local foi criado e verificado com Python 3.12, NumPy 2.2.0 e SciPy 1.18.1.

Os documentos são gerados a partir de fontes UTF-8. A verificação lê os PDFs página a página e inspeciona o texto do DOCX e do PPTX. O PDF consolidado do professor tem diagramação própria e não é sobrescrito pelo gerador geral. O módulo de reparo pode restaurar a edição que contém os caracteres perdidos.

## Publicação acadêmica

O remoto academic aponta para o repositório da dupla. O remoto origin aponta para o upstream oficial. Consulte a lista de arquivos antes de preparar o commit.

```powershell
git remote get-url --push academic
git status --short
git add -- .gitignore README.md entrega_final
git diff --cached --stat
git commit -m "docs: aplica correções finais da auditoria acadêmica"
git push academic HEAD:main
```
