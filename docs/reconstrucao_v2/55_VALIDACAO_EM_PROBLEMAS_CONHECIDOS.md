# Validação em problemas conhecidos

Os problemas pequenos foram executados antes de aceitar a rodada de instâncias reais. São propostas didáticas em uma ou duas dimensões.

| Problema | Resolução esperada e finalidade |
| --- | --- |
| Minimizar x, x ≥ 2, caixa [0,5], início 0,5 | Ótimo 2. Começa inviável e precisa aceitar aumento de custo enquanto restaura. |
| Minimizar x, x² ≥ 4, caixa [0,5], início 3 | Ótimo 2. Testa derivadas unilaterais e aproximações sucessivas. |
| Minimizar x, 1−(x−3)² ≥ 0, início 3 | Ótimo 2. Na partida, a derivada é zero, e o LP pode propor candidato inviável. O incumbent viável fica preservado. |
| x ≥ 6 em [0,5] | Máximo resíduo −1. Certificado afim antes do LP. |
| Igualdade x/1000−1=0 | x=1000. Testa escala e igualdade. |
| x+y=10, FDN (40x+10y)/(x+y) ≥25, custo 2x+y | Equivale a 15x−15y≥0. Ótimo (5,5), custo 15. |
| g(x)=x−1 abaixo de 2 e x+10 a partir de 2 | Derivada unilateral de 1 no ramo superior. Cruzamentos são julgados pelos valores reais. |
| 100(x−1,0000004)≥0 | O bruto 1,0000004 passa e o arredondado 1,000000 falha pela margem de 10⁻⁶. |
| Orçamento de um passo no caso x²≥4 | Candidata viável não recebe classificação de convergência só porque o orçamento acabou. |

As verificações de equivalência de linhas afins e percentuais usam também as três capturas reais. A execução acadêmica é descrita no [documento 60](60_TESTES_ETAPA_03.md).
