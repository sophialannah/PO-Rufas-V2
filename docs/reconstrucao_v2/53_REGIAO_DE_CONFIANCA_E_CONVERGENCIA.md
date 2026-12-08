# Região de confiança, aceite e parada

O raio adimensional começa em 0,5, pode crescer até 4 e tem piso 10⁻⁷. Na restauração, a queda efetiva de violações deve ser positiva acima do limiar numérico e alcançar 10% da queda prevista quando ambas pertencem ao mesmo ramo, salvo ingresso na região viável. Na fase de custo, o passo precisa manter viabilidade externa e reduzir o custo mais que 10⁻⁶ USD/animal/dia. Como o objetivo é linear, sua variação prevista coincide com a calculada no ponto, salvo ajuste numérico registrado na projeção de caixa.

Uma rejeição reduz o raio à metade. Passo aceito com razão observado/previsto abaixo de 0,25 ou com mudança de ramo também reduz o raio. Se a razão for pelo menos 0,75 e o passo usar pelo menos 80% do raio, ele dobra até o teto. Em caso de LP inviável, o protocolo reduz o raio e pode terminar como estagnação ou falha de restauração.

Para rotular convergência local, o LP de custo precisa retornar candidata viável, ganho absoluto até 10⁻⁶ USD/animal/dia, passo escalado até 10⁻⁵, raio ao menos 10⁻³ e estimativas estáveis entre os dois passos. A iteração também precisa ter colunas disponíveis e nenhum sinal explícito de mudança de ramo na candidata ou nas sondas examinadas. A verificação é uma evidência local no modelo linearizado. Passo pequeno por si só não demonstra estacionariedade do problema original.

O limite é 60 iterações externas. O motivo de encerramento é independente da presença do melhor vetor bruto viável. O programa guarda o incumbente mesmo quando passos posteriores falham e registra separadamente a melhor candidata observada que também passa após arredondar. [Política executada](etapa03/experimento/ambiente.json)
