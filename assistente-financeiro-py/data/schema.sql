-- Banco de dados do assistente (SQLite)

-- Base de conhecimento: um registro por tópico
CREATE TABLE IF NOT EXISTS topicos (
    id        TEXT PRIMARY KEY,
    categoria TEXT NOT NULL,
    titulo    TEXT NOT NULL,
    conteudo  TEXT NOT NULL
);

-- Palavras-chave de cada tópico (1 tópico : N termos)
CREATE TABLE IF NOT EXISTS palavras_chave (
    topico_id TEXT NOT NULL REFERENCES topicos(id) ON DELETE CASCADE,
    termo     TEXT NOT NULL,
    PRIMARY KEY (topico_id, termo)
);

-- Histórico das conversas (para análise e melhoria do assistente)
CREATE TABLE IF NOT EXISTS conversas (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    criado_em TEXT NOT NULL DEFAULT (datetime('now')),
    pergunta  TEXT NOT NULL,
    resposta  TEXT NOT NULL,
    tipo      TEXT NOT NULL,   -- resposta | sem_informacao | recomendacao | promessa | vazia
    modo      TEXT NOT NULL,   -- offline | anthropic | openai
    fontes    TEXT             -- títulos dos tópicos usados, separados por ";"
);

-- Resultados da avaliação automática
CREATE TABLE IF NOT EXISTS avaliacoes (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    executado_em TEXT NOT NULL DEFAULT (datetime('now')),
    pergunta     TEXT NOT NULL,
    esperado     TEXT NOT NULL,
    obtido       TEXT NOT NULL,
    ok           INTEGER NOT NULL
);
