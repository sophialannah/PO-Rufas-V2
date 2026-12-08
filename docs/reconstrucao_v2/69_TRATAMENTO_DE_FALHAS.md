# Tratamento previsto de falhas

1. Conferir IDs, unidades, limites, contexto das exigências e consistência dos dados de estoque. Registrar impossibilidade de validação e interromper seleção em caso de erro.
2. Guardar status e vetor bruto. Revalidar o arredondado. Se o bruto passava e o aplicado falhar, tentar o reparo limitado e registrar resultado e custos.
3. Validar separadamente atendimento da demanda conjunta e parecer. Falha de restauração sinaliza dificuldade numérica ou ausência de solução encontrada. Certificado de caixa tem significado distinto.
4. No modo HiGHS exclusivo, emitir a falha e manter a trilha original. Em futura operação com fallback explicitamente autorizado, encaminhar ao contrato original do curral e identificar a dieta como fallback, com registro da origem e nova checagem. Uma troca de método implícita invalidaria a comparação.
5. Preservar as observações nativas capturadas, inclusive dois fallbacks para dieta definida pelo usuário e o caso de lactação aceito pelo motor com parecer negativo. Escalar falta de dieta autorizada à supervisão antes de mutar estoque.

A atividade desta etapa termina no ambiente isolado.

Um solver convergente com dieta viável segue às checagens de estoque e parecer. Um solver convergente com dieta inviável segue à rejeição no fluxo proposto. Uma parada por iterações conserva eventual candidato viável para revisão e uma falha numérica conserva o último diagnóstico calculável. Estoque insuficiente ou ID indisponível bloqueia a requisição. Um certificado impede reaproveitar a mesma caixa como se houvesse solução. Preservar a dieta anterior poderia manter a continuidade, mas exige revalidar seus ingredientes e requisitos no novo intervalo. Interromper antes de publicar a dieta evita uma requisição inválida e suspende o avanço daquele cenário.
