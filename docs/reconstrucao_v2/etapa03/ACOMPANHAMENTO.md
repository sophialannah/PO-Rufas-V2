# Acompanhamento da Etapa 03

Retomada em 8 de dezembro de 2026. O ponto de partida contém o núcleo SLP em `po_rufas_v2/slp.py`, 11 testes iniciais e a execução oficial registrada em `pytest-oficial.log`. A referência SLSQP das três instâncias foi confirmada antes da implementação.

- Implementação existente: linhas afins e percentuais, diferenças unilaterais por ramo de TDN, LP elástico, região adaptativa, melhor candidata viável e telemetria interna.
- Trabalho de retomada: revisar critérios de aceitação, reaproveitar o replay nutricional, expor CLI e exportações, comparar 45 problemas e documentar resultados.
- Limites da fase: ensaios isolados e árvore oficial intacta. Experimento B permanece separado.

## Implementação consolidada nesta retomada

- Núcleo revisado com critério explícito de passo pequeno, auditoria do arredondamento e melhor vetor com arredondamento viável guardado à parte.
- Os testes pequenos passaram e o piloto integrou as três rotas isoladas. A política do SLP foi congelada antes de percorrer as 42 instâncias reservadas. A validação inclui replay individual do parecer agregado quando o contexto está disponível.
- A rodada principal usa cinco medições depois de aquecer cada método. Resultados individuais aparecem em `experimento/` e o progresso em `comparacao.log`. O estado dos arquivos Git e a suíte oficial completa estão preservados na pasta da etapa.

## Retomada de uma rodada interrompida

Confirme pelo log que o processo antigo terminou. Na raiz da V2, execute `python -X utf8 -m docs.reconstrucao_v2.etapa03.retomar docs/reconstrucao_v2/etapa03/experimento` com o Python da referência. O script verifica ambiente, código e hashes e resolve somente casos ausentes. A opção `--verificar` é somente leitura e exige todos os arquivos. Separe a interpretação de tempo por rodada se houver interrupção ou mudança de carga.

Na retomada mais recente, foram encontrados 22 casos completos e 23 pendentes. O processo original havia terminado. O lote foi retomado pelo script acima e usa `retomada.log`, preservando `comparacao.log` da sessão inicial. As cinco repetições continuam sendo executadas na mesma ordem rotativa dentro de cada caso.

## Encerramento

Os 45 casos e cinco medições por método foram concluídos e verificados. Os agregados, diagnósticos e traços estão em `experimento/`. Os comandos individuais e a validação foram exercitados. A suíte acadêmica passou em 45 testes e a oficial em 8.404, com a falha ambiental conhecida. Os documentos 48 a 62 e o índice estão atualizados. O [parecer final](../62_RELATORIO_FINAL_ETAPA_03.md) condiciona qualquer integração a uma etapa posterior.
