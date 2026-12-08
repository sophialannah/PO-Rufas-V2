# Dicionário de variáveis e unidades

| Símbolo ou campo | Unidade | Origem |
| --- | --- | --- |
| `x_i`, `lower_limit`, `limit` | kg MS/animal/dia | Quantidade e limites de cada alimento |
| `D`, `D_req`, `D_0` | kg MS/animal/dia | Soma da dieta, exigência corrente, referência inicial de DMI |
| `c_i` | UM/kg MS | `purchase_cost`, copiado de `purchased_feed_cost` |
| `F(x)` | UM/animal/dia | Produto de preço por quantidade |
| `W` | kg/animal | Peso médio do curral |
| TDN, NDF, EE, CP, Ca, P, FA, amido, lignina e cinzas | percentual MS nos campos de composição | Banco de composição e classes `Feed`/`NASEMFeed` |
| DE, ME, NE por ingrediente | Mcal/kg MS | Composição e equações de oferta |
| NE do curral e requisitos de manutenção, atividade, crescimento, gestação e lactação | Mcal/animal/dia | Oferta somada por ingrediente e média de exigência |
| `P_m`, Ca e P absorvíveis | g/animal/dia | Oferta e requisitos nutricionais |
| `dRUP`, `N_A`, `N_B` | percentuais | Digestibilidade de RUP e frações proteicas |
| `delta`, `tau` | frações | Banda de DMI e tolerância de dieta definida |
| Estoque e compra | verificar unidade do campo exportado | `FeedManager` e mapas de unidades do `OutputManager` |

Conversões: uma concentração de \(p\)% da MS fornece \(10 p x_i\) gramas se \(x_i\) está em kg MS. Para uma quantidade \(y_i\) em matéria natural e fração seca \(f_i>0\), \(x_i=f_i y_i\), \(y_i=x_i/f_i\) e o preço equivalente por kg natural é \(c_i f_i\). Por exemplo, 10 kg naturais com 40% MS equivalem a 4 kg MS. “Por curral” requer multiplicar pelo número de animais efetivamente representados no dia ou intervalo.

O schema oficial identifica `purchased_feed_cost` em USD/kg MS. [Etapa 01B · Validação monetária e das unidades](20_VALIDACAO_FUNCAO_OBJETIVO.md)
