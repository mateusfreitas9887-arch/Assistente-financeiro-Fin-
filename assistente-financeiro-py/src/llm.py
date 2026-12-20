"""Chamada ao provedor de IA (Anthropic ou OpenAI) usando apenas a biblioteca padrão."""
import json
import os
import urllib.error
import urllib.request

from .prompt import SYSTEM_PROMPT, montar_contexto

MODELOS_PADRAO = {"anthropic": "claude-sonnet-5-5", "openai": "gpt-4o-mini"}


def provedor() -> str:
    p = os.environ.get("LLM_PROVIDER", "offline").lower()
    if p != "offline" and not os.environ.get("LLM_API_KEY"):
        return "offline"
    return p


def _post(url: str, headers: dict, corpo: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(corpo).encode("utf-8"),
        headers={"content-type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"API {e.code}: {e.read().decode('utf-8', 'ignore')[:150]}") from e


def _montar_mensagens(pergunta, trechos, historico):
    recentes = historico[-6:]  # memória curta da conversa
    final = f"{montar_contexto(trechos)}\n\nPERGUNTA: {pergunta}"
    return [*recentes, {"role": "user", "content": final}]


def _anthropic(mensagens):
    dados = _post(
        "https://api.anthropic.com/v1/messages",
        {"x-api-key": os.environ["LLM_API_KEY"], "anthropic-version": "2023-06-01"},
        {
            "model": os.environ.get("LLM_MODEL", MODELOS_PADRAO["anthropic"]),
            "max_tokens": 600,
            "temperature": 0.2,
            "system": SYSTEM_PROMPT,
            "messages": mensagens,
        },
    )
    return "\n".join(b["text"] for b in dados["content"] if b["type"] == "text").strip()


def _openai(mensagens):
    dados = _post(
        "https://api.openai.com/v1/chat/completions",
        {"authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
        {
            "model": os.environ.get("LLM_MODEL", MODELOS_PADRAO["openai"]),
            "temperature": 0.2,
            "max_tokens": 600,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *mensagens],
        },
    )
    return dados["choices"][0]["message"]["content"].strip()


def gerar_resposta(pergunta, trechos, historico=None):
    """Retorna o texto da IA, ou None no modo offline (quem chama monta a resposta)."""
    modo = provedor()
    mensagens = _montar_mensagens(pergunta, trechos, historico or [])
    if modo == "anthropic":
        return _anthropic(mensagens)
    if modo == "openai":
        return _openai(mensagens)
    return None
