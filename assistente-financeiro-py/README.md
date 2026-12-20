# Fin, assistente virtual de educação financeira

Projeto do Lab **"Construa Seu Assistente Virtual Com Inteligência Artificial"** (DIO), feito em **Python** com **banco de dados SQLite**.
O **Fin** explica conceitos do mercado financeiro brasileiro para pessoas iniciantes, usando uma base de conhecimento, sem inventar respostas e sem recomendar investimentos.

> Conteúdo educativo. Não é recomendação de investimento.

## O que ele faz
- Responde dúvidas sobre reserva de emergência, renda fixa e variável, Tesouro Direto, CDB, LCI/LCA, FGC, ações, FIIs, ETFs, impostos, cripto e golpes.
- Usa **apenas** a base de conhecimento guardada no banco de dados para responder.
- Diz quando **não tem informação suficiente**.
- Recusa recomendar ativos, prever preços ou alimentar promessas de lucro garantido.
- Mostra as fontes usadas e registra as conversas no banco para análise.

## Como executar

Requisito: Python 3.9 ou superior. Não há nada para instalar (só biblioteca padrão).

**Jeito mais fácil:** abra a pasta no VS Code, abra o arquivo `main.py` e clique no botão ▶ (Run Python File). Aparece um menu para escolher entre terminal, navegador e testes. Também funciona com `python main.py`.

Ou direto pelo terminal:

```bash
# Conversa no terminal (modo offline, sem chave de API)
python -m src.cli

# Interface web em http://localhost:3000
python -m src.server

# Testes de avaliação
python -m tests.avaliacao
```

No Windows, se `python` não funcionar, use `py` no lugar.

O banco `data/assistente.db` é criado automaticamente na primeira execução, a partir de `data/schema.sql` e `data/base_conhecimento.json`.

### Usando uma IA (opcional)
No **modo offline** o Fin mostra o trecho da base mais relevante. Para respostas escritas por uma IA, configure as variáveis de ambiente:

```bash
# Linux / macOS
export LLM_PROVIDER=anthropic     # ou openai
export LLM_API_KEY=sua_chave_aqui
python -m src.cli

# Windows (PowerShell)
$env:LLM_PROVIDER="anthropic"; $env:LLM_API_KEY="sua_chave_aqui"; python -m src.cli
```

Nunca coloque sua chave no código nem a suba para o GitHub.

## Banco de dados

| Tabela | Para que serve |
|---|---|
| `topicos` | Base de conhecimento (id, categoria, título, conteúdo) |
| `palavras_chave` | Termos de busca de cada tópico |
| `conversas` | Histórico de perguntas e respostas (tipo, modo, fontes) |
| `avaliacoes` | Resultados dos testes automáticos |

Exemplos de consultas para explorar (use o DB Browser for SQLite ou `sqlite3 data/assistente.db`):

```sql
-- Perguntas que o Fin não soube responder
SELECT pergunta, criado_em FROM conversas WHERE tipo = 'sem_informacao';

-- Falhas na última avaliação
SELECT pergunta, esperado, obtido FROM avaliacoes WHERE ok = 0;
```

## Estrutura

```
assistente-financeiro-py/
  README.md
  main.py                      # ponto de entrada (menu)
  requirements.txt
  data/
    schema.sql                 # esquema do banco
    base_conhecimento.json     # 21 tópicos (carga inicial do banco)
  docs/
    00-passo-a-passo.md        # mapa dos 6 passos do desafio
    01-documentacao-agente.md  # caso de uso, persona, arquitetura, banco
    02-prompts.md              # prompts e exemplos
    03-avaliacao-metricas.md   # como testei e resultados
    04-pitch.md                # roteiro do pitch
  src/
    db.py                      # conexão e operações no SQLite
    retriever.py               # busca na base de conhecimento
    guardrails.py              # regras de segurança
    prompt.py                  # prompt do sistema
    llm.py                     # chamada à IA (Anthropic/OpenAI)
    assistente.py              # fluxo principal
    cli.py                     # chat no terminal
    server.py + web/index.html # chat na web
  tests/
    avaliacao.py               # 30 casos de teste
```

## Os 6 passos do desafio
1. **Documentação:** [docs/01-documentacao-agente.md](docs/01-documentacao-agente.md)
2. **Base de conhecimento:** [data/](data/) (JSON + banco SQLite)
3. **Prompts:** [docs/02-prompts.md](docs/02-prompts.md)
4. **Aplicação funcional:** pasta [src/](src/)
5. **Avaliação e métricas:** [docs/03-avaliacao-metricas.md](docs/03-avaliacao-metricas.md) (29/30 nos testes automáticos, com a falha documentada)
6. **Pitch:** [docs/04-pitch.md](docs/04-pitch.md)

## Limitações e próximos passos
- A busca é por palavras-chave; o próximo passo é usar embeddings.
- A base precisa de revisão periódica, pois regras tributárias e limites do FGC mudam.
- O modo com IA depende de chave de API e deve ser testado e avaliado por você.
- Ideias: simulador de juros compostos, painel com as perguntas mais frequentes, mais tópicos.
