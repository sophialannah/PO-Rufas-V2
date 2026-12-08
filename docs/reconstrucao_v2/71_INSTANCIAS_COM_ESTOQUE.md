# Instâncias reais e sintéticas

O exemplo oficial freestall foi executado nos quatro dias a partir de 1 de julho de 2013. A execução de controle e a execução observada produziram os mesmos valores para 2.138 colunas e 405 linhas de dados quando alinhadas por nome de coluna. A ordem das colunas e o SHA dos CSVs diferem. O registro contém dietas e populações no momento do pedido, estoque por origem e lotes, preços, tetos de compra e movimentos.

Foram reexecutadas quatro transações diárias, com demandas de 3.253,3648 a 3.288,8845 kg MS por dia. As quatro foram atendidas sem compras diárias. A compra no intervalo forneceu 112.241,0865347206 kg MS. O exemplo usa estoque comprado e naquele período não exercitou colheita, baixa de estoque próprio ou degradação.

Os sete ensaios sintéticos cobrem estoque suficiente, compra no limite, insuficiência, zero comprável, zero não comprável, ID ausente e tolerância de dedução. Servem para exercitar as fronteiras do contrato isolado. [Captura](etapa04/freestall-validado/captura/estado.json) · [Equivalência](etapa04/freestall-validado/equivalencia.json) · [Ensaios sintéticos](etapa04/evidencias/sinteticos.json).
