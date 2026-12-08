# Arquitetura do HiGHS sequencial

`po_rufas_v2/slp.py` contém o algoritmo acadêmico. `from_rufas` lê um problema reconstruído de uma captura e `optimize` resolve LPs, consulta os resíduos oficiais e guarda o melhor vetor viável. O adaptador reutiliza a restauração de instâncias da Etapa 01B e a tolerância externa já fixada no Experimento A. O núcleo do simulador continua na árvore oficial.

`po_rufas_v2/etapa03.py` é a CLI isolada desta etapa. O comando `resolver --metodo HiGHS-SLP` executa somente o SLP, inclusive no aquecimento. `comparar` invoca os métodos separadamente e verifica o replay SLSQP. A prova automática de independência bloqueia a rota `minimize` usada pelos comparadores durante o teste do SLP.

O SciPy 1.18.1 inclui HiGHS 1.12.0 neste ambiente. Cada chamada usa `scipy.optimize.linprog(method="highs-ds")`, o modo simplex dual de HiGHS. As opções primal e dual do LP são 10⁻⁹. As unidades e a margem externa das funções originais conservam o protocolo anterior. [Estado inicial](etapa03/estado-inicial.txt) · [Configuração executada](etapa03/experimento/ambiente.json)
