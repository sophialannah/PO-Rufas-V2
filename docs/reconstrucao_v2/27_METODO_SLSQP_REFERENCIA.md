# SLSQP de referência

SLSQP resolve uma sequência de subproblemas quadráticos locais a partir de uma aproximação da função lagrangiana e de restrições localmente linearizadas. O adaptador chama `minimize` com a função objetivo original, `RationConfig` em `args`, limites e dicionários de restrições originais. Usa o vetor inicial da captura e conserva as opções implícitas da versão SciPy 1.18.1, incluindo `ftol=1e-6` e `maxiter=100`.

Antes da comparação, a CLI confirma as referências de todas as instâncias solicitadas. Ela verifica vetor, custo e resíduos com as tolerâncias da auditoria, além de status, mensagem e contagens de iterações e avaliações. O teste é repetido para cada medição SLSQP. Os custos conferidos foram 0,35934574532405195 USD/animal/dia no NRC automático, 3,9888671870128714 no NRC com dieta definida, cujo vetor é inviável, e 3,3268631720457162 no NASEM.

Uma primeira tentativa de fixar variáveis de paralelismo em um thread alterou `nit` e `nfev` do NRC com dieta definida. A comparação foi interrompida pela verificação antes de produzir o experimento. A execução válida manteve o ambiente da captura e confirmou todos os campos monitorados. [Interrupção registrada](etapa02a/referencia-threads-1.log) · [Experimento válido](etapa02a/experimento.log)
