# Validação da dieta arredondada

O vetor bruto passa pelas equações oficiais com margem externa de 10⁻⁶ em kg MS, g, Mcal ou p.p. segundo a linha. Usamos as mesmas folgas de caixa e tolerâncias da Etapa 02. Cada componente então passa pelo arredondamento nativo de seis casas decimais. Para a saída e para cada candidata registrada, o teste compara o mapa produzido pela regra oficial com o vetor arredondado da telemetria. As funções originais são avaliadas novamente.

O resultado principal continua sendo o melhor vetor bruto viável. Seu parecer após arredondar fica em campo separado. Uma alternativa encontrada que sobreviva ao arredondamento é registrada separadamente, sem substituir o vetor principal durante a comparação. As etapas não incluem reparação após arredondamento.

Quando há contexto individual capturado e uma dieta física, calculamos a oferta por animal e reproduzimos o parecer agregado oficial. Quando falta contexto ou o vetor contém quantidades negativas ou consumo total nulo, o parecer fica indisponível. Isso é uma avaliação contrafactual para o SLP. Um parecer falso pode coexistir com viabilidade nos resíduos, como no critério oficial de gordura da [Etapa 02B](40_EQUIVALENCIA_AVALIACAO_NUTRICIONAL.md).

No NRC automático de referência, a candidata principal SLP vale 0,367697463989 USD/animal/dia. Seu arredondamento deixou a proteína metabolizável cerca de 0,000225046 g abaixo do piso. O traço conserva outra candidata bruta que também passa após arredondar. Esse registro permite avaliar o compromisso entre custo e robustez ao processamento sem alterar a classificação do vetor principal. [Instância e resíduos](etapa03/experimento/nrc-automatico.json)
