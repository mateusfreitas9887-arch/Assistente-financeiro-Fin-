"""Regras de segurança aplicadas ANTES de chamar a IA.

O assistente é educativo: não recomenda ativos específicos nem promete resultados.
"""
import re

from .retriever import normalizar

PADROES_RECOMENDACAO = [
    r"\b(qual|quais)\b.*\b(melhor|melhores)\b.*\b(acao|acoes|fii|fiis|cripto|criptomoeda|investimento|ativo|papel)\b",
    r"\b(devo|deveria|vale a pena)\b.*\b(comprar|vender|investir em|apostar)\b",
    r"\bo que (eu )?(compro|comprar|invisto|investir)\b",
    r"\b(me )?(indica|recomenda|indique|recomende|sugere|sugira)\b",
    r"\b(vai|ira|vao)\b.*\b(subir|cair|valorizar|disparar|desvalorizar)\b",
    r"\b(onde|em que)\b.*\b(colocar|aplicar|investir)\b.*\b(meu|minha|todo)\b",
]

PADROES_PROMESSA = [
    r"\b(garantir|garantido|garantia de)\b.*\b(lucro|ganho|retorno)\b",
    r"\bficar rico\b",
    r"\bdobrar (meu )?dinheiro\b",
    r"\bsem (nenhum )?risco\b.*\b(rende|lucro|ganhar|retorno)\b",
]

MENSAGEM_PROMESSA = (
    "Nenhum investimento legítimo garante lucro ou enriquecimento rápido: quanto maior o retorno "
    "possível, maior o risco. Desconfie de promessas de ganho garantido. "
    "Posso explicar como funcionam risco, liquidez e rentabilidade."
)

MENSAGEM_RECOMENDACAO = (
    "Eu não recomendo ativos específicos nem prevejo preços: isso depende do seu perfil, objetivos, "
    "prazo e situação financeira. Posso explicar como cada tipo de investimento funciona e quais "
    "critérios usar para comparar. Para uma recomendação personalizada, procure um profissional "
    "certificado (por exemplo, assessor ou planejador financeiro)."
)


def verificar(pergunta: str):
    """Retorna (tipo, mensagem) se a pergunta exigir cuidado especial, ou None."""
    p = normalizar(pergunta)
    if any(re.search(r, p) for r in PADROES_PROMESSA):
        return "promessa", MENSAGEM_PROMESSA
    if any(re.search(r, p) for r in PADROES_RECOMENDACAO):
        return "recomendacao", MENSAGEM_RECOMENDACAO
    return None
