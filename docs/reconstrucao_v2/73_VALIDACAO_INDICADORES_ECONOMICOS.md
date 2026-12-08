# Indicadores econômicos

O objetivo original é C = Σ pᵢxᵢ, com pᵢ em USD/kg MS e xᵢ em kg MS/animal/dia. As quantidades são variáveis limitadas por ingrediente e pelos callbacks nutricionais. O curral custa NₚCₚ por dia e o rebanho soma esses custos, ou equivalentemente Σ pᵢQᵢ. Com 2 kg MS a 0,30 e 1 kg MS a 0,20, obtém-se 0,80 USD/animal/dia. Dez animais geram 8 USD/dia. Um segundo curral com cinco nas mesmas condições adiciona 4 USD/dia.

Para o caixa de compra diária, o déficit é max(0, Qᵢ − Sᵢ), sujeito ao limite autorizado. Exemplo sintético com 2 kg MS próprios, 1 kg comprado, preço 2 USD/kg MS e pedido de 2,5 kg MS: debita 2 kg próprios e 0,5 kg comprados. A baixa vale 5 USD ao preço de reposição, a compra diária custa 0 USD e o saldo vale 1 USD. Para pedido de 5 kg, a compra acrescenta 2 kg e custa 4 USD. As grandezas de valorização são indicadores acadêmicos, enquanto as massas e o mecanismo de compra seguem o contrato original.

Na lactação, SLSQP teve o menor custo entre as duas alternativas matematicamente viáveis com estoque, 284,34818832 USD/curral/dia, frente a 284,35375416 de Trust-Constr, para 84 animais. Nenhuma alternativa passou no critério integral. O custo de um vetor rejeitado serve ao diagnóstico, sem representar economia aplicável. [Valores por execução](etapa04/evidencias/comparacao.csv).

Na trajetória original, as baixas diárias valoradas aos preços de compra foram de 351,00, 353,91, 356,84 e 356,84 USD para o rebanho. A soma com precisão integral é 1.418,59 USD nos quatro dias. A valorização do estoque ao final foi de 10.690,89 USD. As compras diárias somaram 0 USD. A compra de programação do intervalo é um movimento separado. [Valores diários e estoque](etapa04/evidencias/transacoes-replay.json).
