# Integridade do RuFaS oficial

O diretório já continha uma clonagem com histórico e remoto oficial. A auditoria usou a branch `dev`, commit [1f133a85fda92f3642a8b61fc610f04617b27068](https://github.com/RuminantFarmSystems/RuFaS/commit/1f133a85fda92f3642a8b61fc610f04617b27068), árvore `279a538373a99bb40a991a23efc6aa154f5345f8`. Havia 997 arquivos rastreados e 35.018 commits alcançáveis por HEAD. `git rev-parse --is-shallow-repository` retornou `false`. O pacote declara 1.0.6. Nenhuma tag aponta para HEAD e `git describe --tags --always` retornou `v1.0.2-5603-g1f133a85f`. `origin/dev` e HEAD coincidiam.

- Código em `RUFAS/`, entrada principal em `main.py`, tarefas e validação de dados em `input/` e `RUFAS/input/`.
- `input/data/` contém clima, dados zootécnicos, genética, população inicial, ingredientes, preços, solo, cultura, manejo de dejetos e parâmetros econômicos conforme o cenário.
- `output/output_filters/` contém filtros oficiais. Os relatórios são gerados durante a execução.
- `DataCollectionApp/` e `helpful_scripts/` contêm ferramentas auxiliares. `tests/` contém testes Pytest. Os workflows em `.github/workflows/` também executam verificações e simulações E2E.
- `docs/scientific/animal.tex`, seu PDF e bibliografia descrevem nutrição, alimentação, manutenção e desenvolvimento do rebanho. A documentação Sphinx fica em `docs/_src/`.
- A distribuição declara GPL-3.0-only. A árvore inclui `COPYING.txt` e `COPYING.LESSER.txt`.
- O manifesto de execução lista matplotlib, NumPy, pandas, SciPy, typing_extensions, SALib, tqdm, DeepDiff, psutil e Numba. Os extras de desenvolvimento incluem Pytest e plugins, ferramentas de estilo e tipos, cobertura e Sphinx. Esses pacotes e o runtime Python são obtidos fora do Git.
- `git submodule status` e `git lfs ls-files` não listaram entradas. O exemplo curto usa arquivos presentes e dependências Python instaladas separadamente. As importações e versões estão no [registro de execução](04_INSTALACAO_E_TESTES.md).

Consulte [a documentação oficial](https://ruminantfarmsystems.github.io/RuFaS/) e [o repositório oficial](https://github.com/RuminantFarmSystems/RuFaS).

## Verificação independente do remoto

A consulta pública à API GitHub confirmou `refs/heads/dev` no mesmo commit e o mesmo SHA da árvore. A comparação recursiva por caminho, modo e ID de blob retornou 997 entradas em cada lado, sem diferenças e sem truncamento. Na primeira comparação textual, o Git escapou um caminho com acento e produziu duas linhas divergentes. Com `core.quotePath=false`, as representações coincidiram. `git fsck --full` terminou com código zero. `git diff --exit-code HEAD --` confirmou a árvore de trabalho rastreada. O `git ls-remote` no ambiente sem rede falhou ao conectar. A verificação independente usou a API pública.

Comandos locais principais: `git remote -v`, `git rev-parse HEAD 'HEAD^{tree}'`, `git symbolic-ref refs/remotes/origin/HEAD`, `git rev-list --count HEAD`, `git describe --tags --always`, `git tag --points-at HEAD`, `git ls-tree -r HEAD`, `git fsck --full`, `git submodule status` e `git lfs ls-files`. [Árvore pública verificada](https://api.github.com/repos/RuminantFarmSystems/RuFaS/git/trees/279a538373a99bb40a991a23efc6aa154f5345f8?recursive=1)
