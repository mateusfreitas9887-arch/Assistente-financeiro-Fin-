# 1. Documentação do agente

## Caso de uso

### Problema
Muitas pessoas querem começar a investir, mas esbarram em termos técnicos (Selic, CDI, marcação a mercado), têm medo de perder dinheiro e ficam expostas a golpes e promessas de "lucro garantido".

### Solução
O **Fin** é um assistente virtual de **educação financeira** sobre o mercado financeiro brasileiro. Ele explica conceitos e produtos (reserva de emergência, renda fixa, renda variável, Tesouro Direto, CDB, LCI/LCA, ações, FIIs, ETFs, impostos, golpes) usando uma base de conhecimento curada, e sugere o próximo passo de estudo.

### Público-alvo
Pessoas iniciantes, que querem entender como o mercado funciona antes de investir.

### O que o Fin NÃO faz
- Não recomenda ativos, empresas ou produtos específicos para comprar ou vender.
- Não prevê preços nem promete rentabilidade.
- Não acessa dados pessoais, contas ou cotações em tempo real.
- Não substitui um profissional certificado.

## Persona e tom de voz
- **Nome:** Fin
- **Personalidade:** paciente, didático e honesto; trata a pessoa como alguém capaz de aprender.
- **Tom:** simpático e acessível, em português do Brasil, explicando todo termo técnico.
- **Exemplo de abertura:** "Olá! Sou o Fin. Pergunte sobre reserva de emergência, Tesouro Direto, CDB, ações, FIIs, impostos ou golpes."

## Arquitetura

```mermaid
flowchart LR
    U[Pessoa usuária] --> I[Interface: terminal ou web]
    I --> G{Guardrails}
    G -- recomendação / promessa --> R1[Resposta educativa de recusa]
    G -- pergunta normal --> B[Busca na base de conhecimento]
    B -- nada relevante --> R2["Diz que não tem informação"]
    B -- trechos encontrados --> L[LLM com prompt do sistema + contexto]
    L --> R3[Resposta com fontes e aviso]
    B -. sem chave de API .-> O[Modo offline: trecho da base]
    O --> R3
```

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.9+ (apenas biblioteca padrão) |
| Interface | Terminal (`src/cli.py`) e página web simples (`http.server`, em `src/server.py`) |
| Banco de dados | SQLite (`data/assistente.db`, esquema em `data/schema.sql`) |
| Base de conhecimento | Tabelas `topicos` e `palavras_chave`, carregadas de `data/base_conhecimento.json` |
| Busca | Palavras-chave + pesos (estilo TF-IDF) em `src/retriever.py` |
| LLM | API da Anthropic ou OpenAI (opcional), via `urllib` |
| Histórico e avaliação | Tabelas `conversas` e `avaliacoes` |

## Banco de dados

```mermaid
erDiagram
    topicos ||--o{ palavras_chave : tem
    topicos { text id PK
 text categoria
 text titulo
 text conteudo }
    palavras_chave { text topico_id FK
 text termo }
    conversas { int id PK
 text criado_em
 text pergunta
 text resposta
 text tipo
 text modo
 text fontes }
    avaliacoes { int id PK
 text executado_em
 text pergunta
 text esperado
 text obtido
 int ok }
```

- `topicos` e `palavras_chave`: a base de conhecimento que o assistente consulta.
- `conversas`: guarda cada pergunta, resposta, tipo e fontes, para analisar o que as pessoas perguntam e onde o Fin não soube responder.
- `avaliacoes`: guarda o resultado de cada execução dos testes.

## Estratégias contra alucinação
1. A IA só recebe e só pode usar os trechos da base (regra 1 do prompt).
2. Se a busca não acha nada relevante, a IA nem é chamada: o Fin admite que não sabe.
3. Pedidos de recomendação e promessas de lucro são tratados antes, por regras (`src/guardrails.py`).
4. Temperatura baixa (0.2) na chamada à IA.
5. Toda resposta mostra a fonte usada e o aviso de que é conteúdo educativo.

## Limitações conhecidas
- A busca é por palavras-chave, então perguntas fora do tema com termos parecidos podem trazer um trecho que não responde (veja `docs/03-avaliacao-metricas.md`).
- A base é pequena (21 tópicos no banco) e **precisa ser revisada** antes de qualquer uso real, principalmente regras tributárias e limites do FGC, que mudam com o tempo.
