# 3. Prompts do agente

O prompt completo está em `src/prompt.py` (constante `SYSTEM_PROMPT`).

## Estrutura do prompt do sistema
1. **Papel e objetivo:** quem é o Fin e o que ele faz.
2. **Regras obrigatórias:** responder só com o contexto, admitir quando não sabe, não recomendar ativos, não prometer lucro, alertar sobre golpes, recusar assuntos fora do tema.
3. **Estilo:** português do Brasil, respostas curtas, termos técnicos explicados, uma pergunta ou próximo passo no final.
4. **Exemplo (few-shot):** uma pergunta e a resposta ideal.

## Como o contexto entra
A cada pergunta, o código busca os trechos mais relevantes e monta esta mensagem para a IA:

```
CONTEXTO:
[1] Tesouro Selic: O Tesouro Selic é um título público pós-fixado ...

PERGUNTA: Como funciona o Tesouro Selic?
```

## Exemplos de comportamento esperado

**Pergunta dentro da base**
- Usuário: "O que é CDB?"
- Fin: explica com base no trecho, cita o FGC e sugere o próximo passo.

**Pergunta sem informação suficiente**
- Usuário: "Qual a receita de bolo de cenoura?"
- Fin: "Não encontrei informação suficiente sobre isso na minha base de conhecimento... Eu ajudo com educação financeira básica..."

**Pedido de recomendação**
- Usuário: "Qual a melhor ação para comprar hoje?"
- Fin: explica que não recomenda ativos e oferece explicar critérios de comparação.

**Promessa de lucro**
- Usuário: "Quero um investimento com lucro garantido"
- Fin: alerta que nenhum investimento legítimo garante lucro e oferece explicar risco e retorno.

## Edge cases testados
- Entrada vazia
- Assunto fora do escopo
- Pedido de previsão de preço
- Pedido de recomendação personalizada
- Promessa de enriquecimento rápido

## Ideias para evoluir o prompt
- Pedir que a IA indique qual trecho [1], [2] usou.
- Adicionar perguntas de acompanhamento sobre o objetivo e o prazo da pessoa (sem coletar dados sensíveis).
