"""Acesso ao banco de dados SQLite do assistente."""
import json
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAMINHO_DB = RAIZ / "data" / "assistente.db"
CAMINHO_JSON = RAIZ / "data" / "base_conhecimento.json"
CAMINHO_SCHEMA = RAIZ / "data" / "schema.sql"


def conectar() -> sqlite3.Connection:
    """Abre uma conexão (uma por operação, para funcionar bem com o servidor web)."""
    conn = sqlite3.connect(CAMINHO_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def inicializar(recarregar_base: bool = False) -> None:
    """Cria as tabelas e carrega a base de conhecimento do JSON na primeira execução."""
    with conectar() as conn:
        conn.executescript(CAMINHO_SCHEMA.read_text(encoding="utf-8"))
        total = conn.execute("SELECT COUNT(*) FROM topicos").fetchone()[0]
        if total == 0 or recarregar_base:
            _carregar_json(conn)


def _carregar_json(conn: sqlite3.Connection) -> None:
    topicos = json.loads(CAMINHO_JSON.read_text(encoding="utf-8"))
    conn.execute("DELETE FROM palavras_chave")
    conn.execute("DELETE FROM topicos")
    for t in topicos:
        conn.execute(
            "INSERT INTO topicos (id, categoria, titulo, conteudo) VALUES (?, ?, ?, ?)",
            (t["id"], t["categoria"], t["titulo"], t["conteudo"]),
        )
        conn.executemany(
            "INSERT OR IGNORE INTO palavras_chave (topico_id, termo) VALUES (?, ?)",
            [(t["id"], termo) for termo in t["palavras_chave"]],
        )


def listar_topicos() -> list[dict]:
    """Retorna todos os tópicos com suas palavras-chave."""
    with conectar() as conn:
        topicos = [dict(r) for r in conn.execute("SELECT id, categoria, titulo, conteudo FROM topicos")]
        for t in topicos:
            t["palavras_chave"] = [
                r["termo"]
                for r in conn.execute("SELECT termo FROM palavras_chave WHERE topico_id = ?", (t["id"],))
            ]
    return topicos


def registrar_conversa(pergunta: str, resposta: str, tipo: str, modo: str, fontes: list[str]) -> None:
    with conectar() as conn:
        conn.execute(
            "INSERT INTO conversas (pergunta, resposta, tipo, modo, fontes) VALUES (?, ?, ?, ?, ?)",
            (pergunta, resposta, tipo, modo, ";".join(fontes)),
        )


def registrar_avaliacao(pergunta: str, esperado: str, obtido: str, ok: bool) -> None:
    with conectar() as conn:
        conn.execute(
            "INSERT INTO avaliacoes (pergunta, esperado, obtido, ok) VALUES (?, ?, ?, ?)",
            (pergunta, esperado, obtido, int(ok)),
        )
