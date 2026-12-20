"""Busca na base de conhecimento (tabela `topicos` do SQLite).

Funciona como um RAG simples, sem banco vetorial: pontua cada tópico pelas palavras
em comum com a pergunta (palavras-chave pesam mais que título, e título mais que texto).
"""
import math
import re
import unicodedata

from . import db

STOPWORDS = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "da", "do", "das", "dos", "em", "no",
    "na", "nos", "nas", "e", "ou", "que", "qual", "quais", "como", "para", "pra", "por", "com",
    "sem", "se", "eu", "me", "meu", "minha", "ao", "aos", "ser", "sao", "foi", "tem", "ter", "mais",
    "muito", "isso", "esse", "essa", "este", "esta", "sobre", "quero", "gostaria", "saber", "pode",
    "posso", "vale", "pena", "ola", "oi", "favor", "explica", "explique", "fale", "falar", "diga",
    "entender", "significa", "funciona", "existe", "ha", "ja",
}

SCORE_MINIMO = 3
_cache = None


def normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFD", str(texto).lower())
    sem_acento = "".join(c for c in sem_acento if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9+]+", " ", sem_acento).strip()


def radical(palavra: str) -> str:
    """Stemming bem simples (suficiente para este projeto)."""
    p = re.sub(r"(oes|aes|ao)$", "ao", palavra)
    p = re.sub(r"s$", "", p)
    return p[:6] if len(p) > 6 else p


def tokens(texto: str) -> list[str]:
    palavras = [t for t in normalizar(texto).split(" ") if t and t not in STOPWORDS]
    return [r for r in (radical(t) for t in palavras) if len(r) >= 2]


def _carregar_indice():
    global _cache
    if _cache is not None:
        return _cache
    indexados = []
    for topico in db.listar_topicos():
        pesos: dict[str, int] = {}
        for lista, peso in (
            (tokens(" ".join(topico["palavras_chave"])), 3),
            (tokens(topico["titulo"]), 2),
            (tokens(topico["conteudo"]), 1),
        ):
            for t in lista:
                pesos[t] = max(pesos.get(t, 0), peso)
        indexados.append((topico, pesos))
    df: dict[str, int] = {}
    for _, pesos in indexados:
        for t in pesos:
            df[t] = df.get(t, 0) + 1
    _cache = (indexados, df, len(indexados))
    return _cache


def buscar(pergunta: str, k: int = 2) -> list[tuple[dict, float]]:
    """Retorna até k tópicos relevantes [(topico, score)]. Lista vazia = sem informação suficiente."""
    indexados, df, total = _carregar_indice()
    consulta = set(tokens(pergunta))
    if not consulta:
        return []

    ranking = []
    for topico, pesos in indexados:
        score = sum(pesos[t] * math.log(1 + total / df[t]) for t in consulta if t in pesos)
        if score >= SCORE_MINIMO:
            ranking.append((topico, score))
    if not ranking:
        return []

    ranking.sort(key=lambda r: r[1], reverse=True)
    melhor = ranking[0][1]
    return [r for r in ranking if r[1] >= melhor * 0.5][:k]
