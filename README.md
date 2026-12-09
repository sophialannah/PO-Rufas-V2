# PO-RuFaS

**Pesquisa Operacional · Otimização de dietas em modo observador**

Sophia Lannah Beatriz Ferreira de Sousa e Anderson Alberto da Costa Silva

[![71 testes acadêmicos aprovados](https://img.shields.io/badge/testes%20acadêmicos-71%20aprovados-206450)](entrega_final/relatorio/RELATORIO.pdf)
[![440 testes oficiais pertinentes aprovados](https://img.shields.io/badge/testes%20oficiais%20pertinentes-440%20aprovados-206450)](entrega_final/relatorio/RELATORIO.pdf)
[![250 cenários de sensibilidade](https://img.shields.io/badge/sensibilidade-250%20cenários-345C82)](entrega_final/ANALISE_DE_SENSIBILIDADE.md)

O projeto compara SLSQP, Trust-Constr e programação linear sequencial com HiGHS para formular dietas sob as equações originais do RuFaS. **Parecer científico: apto para pesquisa comparativa integrada em modo observador. A aplicação efetiva de dietas alternativas permanece não apta.** [Parecer da Etapa 05B](docs/reconstrucao_v2/102_RELATORIO_FINAL_ETAPA_05B.md).

## Documentação para o professor

| Material | Conteúdo |
| --- | --- |
| **[Relatório consolidado para o professor](entrega_final/relatorio/PO_RuFaS_V2_Relatorio_Consolidado_Professor.pdf)** | Síntese para avaliação e defesa |
| [Relatório acadêmico completo em PDF](entrega_final/relatorio/RELATORIO.pdf) | Metodologia, resultados e discussão |
| [Formulação matemática](entrega_final/modelagem_matematica/MODELAGEM.md) | Equações, exemplos resolvidos e iteração real |
| [Análise de sensibilidade](entrega_final/ANALISE_DE_SENSIBILIDADE.md) | Preços, limites, estoque e marginais |
| [Apresentação em PDF](entrega_final/apresentacao/PO-RuFaS-V2.pdf) · [PPTX](entrega_final/apresentacao/PO-RuFaS-V2.pptx) | Defesa e slides de arguição |
| [Manual de execução](entrega_final/manual/EXECUCAO.md) · [Guia da demonstração](entrega_final/manual/guia_demonstracao.md) | Instalação, terminal e interface |
| [Evidências experimentais](entrega_final/evidencias/README.md) | Protocolos, capturas e resultados |

## Índice

- [Contexto, problema e objetivos](#contexto-problema-e-objetivos)
- [Arquitetura e tecnologias](#arquitetura-e-tecnologias)
- [Fundamentação matemática](#fundamentação-matemática)
- [Métodos e programação linear sequencial](#métodos-e-programação-linear-sequencial)
- [Modo observador e estoque](#modo-observador-e-estoque)
- [Metodologia e resultados](#metodologia-e-resultados)
- [Análise de sensibilidade](#análise-de-sensibilidade)
- [Testes automatizados](#testes-automatizados)
- [Interface Streamlit](#interface-streamlit)
- [Estrutura, instalação e execução](#estrutura-instalação-e-execução)
- [Conclusão, limitações e trabalhos futuros](#conclusão-limitações-e-trabalhos-futuros)
- [Preservação, referências e licenças](#preservação-referências-e-licenças)

## Contexto, problema e objetivos

A formulação de dietas para bovinos leiteiros combina decisões de custo com requisitos nutricionais e disponibilidade de ingredientes. O PO-RuFaS investiga esse problema com instâncias reais de um simulador de fazendas leiteiras, separando a solução matemática da avaliação nutricional e do atendimento pelo estoque.

**Pergunta de pesquisa.** Sob a mesma função objetivo e as mesmas restrições, como os métodos diferem em custo, viabilidade e tempo? Quais candidatas passam também no arredondamento, na conferência de estoque e no parecer nutricional?

**Objetivo geral.** Avaliar uma estratégia de programação linear sequencial no problema de formulação do RuFaS. Os objetivos específicos foram reproduzir a formulação nativa, comparar os três métodos em instâncias congeladas, verificar o processamento e avaliar as candidatas em um cenário dinâmico com estoque ativo.

## Arquitetura e tecnologias

Python coordena os experimentos. NumPy representa vetores e matrizes. SciPy disponibiliza SLSQP, Trust-Constr e HiGHS. Streamlit apresenta as evidências em JSON e CSV, e pytest verifica o código.

~~~mermaid
flowchart LR
    A["Rebanho e requisitos"] --> B["SLSQP nativo"]
    B --> C["Seleção nativa da dieta"]
    C --> D["Animais, compras e estoque"]
    B -->|"Cópia serializada"| E["Subprocesso acadêmico"]
    E --> F["Sequência de LPs com HiGHS"]
    F --> G["Validação, reparo e replay de estoque"]
    G --> H["Evidências e Streamlit"]
~~~

## Fundamentação matemática

O conjunto $I$ contém os ingredientes elegíveis do curral e $i$ identifica cada ingrediente.

| Símbolo | Grandeza | Unidade |
| --- | --- | --- |
| $x_i$ | Inclusão de matéria seca (MS) do ingrediente | kg MS/animal/dia |
| $c_i$ | Preço de compra por kg de matéria seca | USD/kg MS |
| $l_i,u_i$ | Limites inferior e superior de inclusão | kg MS/animal/dia |
| $D$ | Ingestão total, igual a $sum_{iin I}x_i$ | kg MS/animal/dia |

O objetivo é minimizar o custo da dieta em USD/animal/dia.

$$
min_{xinmathbb{R}^{lvert I
vert}} C(x)=sum_{iin I}c_ix_i,
qquad l_ile x_ile u_i.
$$

| Restrição | Estrutura |
| --- | --- |
| Inclusão e consumo | Caixa por ingrediente e banda $L_Dle Dle U_D$. São afins. |
| Minerais | Pisos de oferta absorvível de cálcio e fósforo, em g. São afins na instância congelada. |
| Fibra e gordura | FDN total de 25% a 45% da MS, FDN de forragem de ao menos 15% e gordura de até 7%. Multiplicar as razões por $D>0$ produz linhas equivalentes. |
| Proteína metabolizável | Piso na exigência corrente e teto de 1,5 vez a exigência inicial. A oferta é não linear. |
| Energia NRC | Pisos de manutenção e crescimento. Em lactantes há também pisos de lactação e energia total. |
| Energia NASEM | Piso de energia líquida total. A oferta é não linear. |

As funções de oferta, os critérios por categoria e os exemplos resolvidos estão na [modelagem completa](entrega_final/modelagem_matematica/MODELAGEM.md) e nas [equações do RuFaS](docs/reconstrucao_v2/07_MODELO_MATEMATICO_ORIGINAL.md).

## Métodos e programação linear sequencial

| Método | Papel |
| --- | --- |
| SLSQP | Referência nativa, baseada em programação quadrática sequencial |
| Trust-Constr | Comparador não linear com região de confiança |
| HiGHS-SLP | Simplex dual para cada subproblema linear construído pela estratégia acadêmica |

Para uma restrição $g(x)ge0$, a estratégia lineariza no ponto atual $x_k$ e limita o passo $d$.

$$
g(x_k+d)approx g(x_k)+J_kd,qquad lvert d_i
vertleDelta_k s_i.
$$

$J_k$ é a matriz de derivadas locais, $s_i$ é a escala do ingrediente e $Delta_k$ é o raio da região de confiança. Na **restauração de viabilidade**, folgas não negativas permitem buscar a redução da violação escalada. Na fase de custo, o LP propõe um passo para reduzir a função objetivo. As equações originais verificam cada candidata. O raio se adapta à qualidade das propostas e aos cruzamentos de ramo, como no desconto de TDN. O resultado do LP é uma proposta local de passo.

As inclusões são arredondadas para seis casas em kg MS. Um vetor próximo de um limite pode perder viabilidade. O reparo acadêmico procura movimentos coordenados na grade de $10^{-6}$ kg MS e reavalia o vetor completo. A dupla desenvolveu a estratégia sequencial, a restauração, o controle de confiança, a validação, o reparo e a integração observacional. O solver linear pertence ao projeto HiGHS e as equações científicas pertencem ao RuFaS. [Matriz e resíduos de uma iteração real](entrega_final/evidencias/iteracao-real.json).

## Modo observador e estoque

O observador captura o problema e o retorno nativo. O HiGHS trabalha sobre uma cópia serializada em subprocesso independente. Todas as dietas aplicadas, compras e movimentações são decididas pelo RuFaS.

O estoque é verificado após a formulação. O replay confronta o pedido agregado dos currais com o estoque diário por ingrediente e o limite autorizado de compra. Atendimento nesse replay indica que a candidata caberia na fotografia observada. [Validação dinâmica do estoque](docs/reconstrucao_v2/97_VALIDACAO_DINAMICA_CONTROLE_OBSERVADOR.md).

## Metodologia e resultados

O estudo compara os métodos com entradas comuns e avalia separadamente convergência, viabilidade matemática, arredondamento, estoque e parecer nutricional.

| Protocolo | Resultado |
| --- | --- |
| Etapa 03, 45 instâncias isoladas | 14 vetores brutos viáveis por método. Após arredondar: SLSQP 12, Trust-Constr 14 e HiGHS 11. No HiGHS houve 13 certificados por caixa e 18 falhas de restauração. |
| Etapa 05A, NRC | CSVs científicos idênticos byte a byte em 1, 3 e 7 dias. As janelas repetiram três formulações distintas. |
| Etapa 05B, NASEM com estoque ativo | CSVs científicos idênticos byte a byte em 1 e 7 dias. A janela maior registrou **15 problemas distintos** em três datas. |
| Estoque na Etapa 05B | Três reposições, 3.351,35 USD em compras e 22.565,445 kg MS baixados. Erro máximo de balanço inferior a $10^{-8}$ kg MS por ingrediente. |
| Candidatas HiGHS na Etapa 05B | 15 pedidos atendíveis, zero candidatas diretamente viáveis após arredondar, uma recuperada por reparo e zero aprovações nutricionais oficiais. |

[Comparação dos três métodos](docs/reconstrucao_v2/56_COMPARACAO_SLSQP_TRUST_CONSTR_HIGHS.md) · [Etapa 05A](docs/reconstrucao_v2/94_RELATORIO_FINAL_ETAPA_05A.md) · [Verificação da Etapa 05B](entrega_final/evidencias/verificacao-05b.json).

### Único par comparável após processamento e conferência de estoque

| Método | Custo (USD/animal/dia) | Aplicação |
| --- | ---: | --- |
| SLSQP | 3,38509748 | Dieta nativa aplicada |
| HiGHS reparado | 3,45900402 | Candidata hipotética |

Nesse par de lactação, o HiGHS reparado custou **0,07390654 USD/animal/dia a mais**, cerca de **2,18%**. O resultado se limita a esse par. [Comparação econômica dinâmica](docs/reconstrucao_v2/100_COMPARACAO_ECONOMICA_DINAMICA.md).

![Custo do único par comparável com estoque, em USD por animal por dia](entrega_final/evidencias/custo-observacional.png)

## Análise de sensibilidade

O campo `official` do CSV registra o diagnóstico com o avaliador oficial nas médias do curral e no contexto nutricional de referência. Viabilidade do cenário perturbado, replay individual e aprovação operacional são avaliações distintas.

A pesquisa executou **250 cenários**, com **750 saídas de solver** e **84 verificações operacionais de estoque**, a partir de dois problemas reais congelados, um NRC e outro NASEM. Preços e limites mudaram um por vez. O estoque foi avaliado em replay separado.

Na instância NASEM, o preço do ingrediente 44 teve o maior efeito observado no custo bruto nos três métodos. O Trust-Constr preservou mais vetores viáveis após arredondamento nas duas instâncias. As verificações dos marginais dizem respeito aos LPs locais no regime testado. [Análise completa](entrega_final/ANALISE_DE_SENSIBILIDADE.md) · [Dados em CSV](entrega_final/evidencias/sensibilidade/comparacao.csv).

![Diagrama tornado do custo bruto para SLSQP na instância NASEM de lactação](entrega_final/evidencias/sensibilidade/tornado-nasem-freestall-lactacao-SLSQP.png)

## Testes automatizados

| Execução arquivada | Resultado |
| --- | --- |
| Suíte acadêmica da entrega | **71 aprovados**, com dois avisos do Trust-Constr |
| Testes oficiais pertinentes da entrega | **440 aprovados** |
| Última suíte oficial completa | **8.404 aprovados**, uma falha ambiental de privilégio do Windows ao criar um link simbólico e sete avisos |

Os totais se referem a execuções distintas. [Relatório acadêmico](entrega_final/relatorio/RELATORIO.pdf) · [Ressalva ambiental](docs/reconstrucao_v2/60_TESTES_ETAPA_03.md).

## Interface Streamlit

A interface apresenta oito páginas: Visão geral, Modelo matemático, Exemplo didático, Instâncias reais, Evolução do algoritmo, Integração observacional, Comparação e conclusão e Análise de Sensibilidade. A navegação consulta evidências arquivadas. [Guia de demonstração](entrega_final/manual/guia_demonstracao.md).

<details>
<summary>Ver capturas reais das oito páginas</summary>

+![Streamlit: visao-geral](entrega_final/interface/capturas/visao-geral.png)

![Streamlit: modelo-matematico](entrega_final/interface/capturas/modelo-matematico.png)

![Streamlit: exemplo-didatico](entrega_final/interface/capturas/exemplo-didatico.png)

![Streamlit: instancias-reais](entrega_final/interface/capturas/instancias-reais.png)

![Streamlit: evolucao](entrega_final/interface/capturas/evolucao.png)

![Streamlit: integracao-observacional](entrega_final/interface/capturas/integracao-observacional.png)

![Streamlit: sensibilidade](entrega_final/interface/capturas/sensibilidade.png)

![Streamlit: comparacao](entrega_final/interface/capturas/comparacao.png)

</details>

## Estrutura, instalação e execução


| Diretório | Conteúdo |
| --- | --- |
| [RUFAS](RUFAS/) e [input](input/) | Simulador e entradas oficiais |
| [po_rufas_v2](po_rufas_v2/) | SLP, validação acadêmica e observador |
| [academic_tests](academic_tests/) | Testes acadêmicos |
| [Documentação técnica](docs/reconstrucao_v2/00_INDICE.md) | Protocolos, equações e evidências por etapa |
| [entrega_final](entrega_final/README.md) | Relatórios, apresentação, interface e evidências |

Com Python 3.12, abra o PowerShell na raiz:

~~~powershell
python -m venv .venv-academica
$p = '.venv-academica/Scripts/python.exe'
& $p -m pip install -e . -r entrega_final/requirements.txt
& $p -m streamlit run entrega_final/app.py --server.address 127.0.0.1
~~~

Para comparar os três métodos em uma instância isolada:

~~~powershell
& $p -X utf8 -m po_rufas_v2.etapa03 comparar --instancia nrc-automatico --repeticoes 1
~~~

## Conclusão, limitações e trabalhos futuros

O modo observador manteve as saídas científicas nativas nos cenários estudados. A política de aplicação exige viabilidade após processamento, estoque suficiente e parecer oficial positivo. Nenhuma candidata da validação dinâmica satisfez as três condições.

No ramo NASEM observado, os campos de oferta específica de manutenção e crescimento ficam zerados e são usados pelo avaliador. A regra de gordura exige margem zero e pode reprovar um teor abaixo do teto. Esses achados apontam questões para revisão nutricional especializada. Estudos futuros podem cobrir escassez real, substituições simultâneas e mais ciclos de reformulação antes de avaliar aplicação efetiva. [Diagnóstico nutricional](docs/reconstrucao_v2/99_DIAGNOSTICO_AVALIADOR_NUTRICIONAL.md).

## Preservação, referências e licenças

Durante a validação científica, **997 arquivos oficiais** foram preservados em relação ao commit **1f133a85fda92f3642a8b61fc610f04617b27068**. A alteração posterior do README da raiz é exclusivamente documental. O conteúdo anterior está preservado integralmente, byte a byte, no [README original do RuFaS](README_RUFAS_ORIGINAL.md). Os arquivos científicos oficiais permanecem íntegros.

- **RuFaS e comunidade de contribuidores.** Modelo científico, simulador e dados de referência. [Repositório oficial](https://github.com/RuminantFarmSystems/RuFaS) · [Commit de referência](https://github.com/RuminantFarmSystems/RuFaS/tree/1f133a85fda92f3642a8b61fc610f04617b27068).
- **NRC (2001) e NASEM (2021).** Requisitos nutricionais de bovinos leiteiros. [NRC](https://doi.org/10.17226/9825) · [NASEM](https://doi.org/10.17226/25806).
- **SciPy e HiGHS.** Métodos numéricos usados nos experimentos. [SciPy](https://docs.scipy.org/doc/scipy/reference/optimize.html) · [HiGHS](https://highs.dev/).
- **Licenças upstream.** [GPL](COPYING.txt) · [Texto LGPL incluído pelo upstream](COPYING.LESSER.txt).
