"""Orquestra o fluxo: guardrails -> busca na base -> IA (ou modo offline) -> resposta."""
from . import db
from .guardrails import verificar
from .llm import gerar_resposta, provedor
from .prompt import AVISO
from .retriever import buscar

SEM_INFORMACAO = (
    "Não encontrei informação suficiente sobre isso na minha base de conhecimento, então prefiro "
    "não arriscar uma resposta. Eu ajudo com educação financeira básica: reserva de emergência, "
    "renda fixa, Tesouro Direto, CDB, ações, FIIs, ETFs, impostos e golpes. Para outros assuntos, "
    "consulte fontes oficiais (Banco Central, CVM, B3, Tesouro Direto) ou um profissional certificado."
)


def _resposta_offline(trechos) -> str:
    principal = trechos[0][0]
    texto = f"**{principal['titulo']}**\n{principal['conteudo']}"
    if len(trechos) > 1:
        texto += f"\n\nVeja também: {trechos[1][0]['titulo']}."
    return texto


def perguntar(pergunta: str, historico=None, registrar: bool = True) -> dict:
    """Retorna {'resposta', 'fontes', 'tipo', 'modo'}."""
    historico = historico or []
    modo = provedor()
    limpa = (pergunta or "").strip()

    if not limpa:
        return {"resposta": "Pode escrever sua dúvida sobre investimentos.", "fontes": [], "tipo": "vazia", "modo": modo}

    alerta = verificar(limpa)
    trechos = buscar(limpa)
    fontes = [t["titulo"] for t, _ in trechos]

    if alerta:  # recomendação/promessa: a IA não "improvisa"
        tipo, mensagem = alerta
        extra = f"\n\nSe quiser, posso explicar: {fontes[0]}." if fontes else ""
        resultado = {"resposta": f"{mensagem}{extra}\n\n_{AVISO}_", "fontes": fontes, "tipo": tipo, "modo": modo}
    elif not trechos:  # sem base para responder: não inventa
        resultado = {"resposta": SEM_INFORMACAO, "fontes": [], "tipo": "sem_informacao", "modo": modo}
    else:
        try:
            corpo = gerar_resposta(limpa, trechos, historico) or _resposta_offline(trechos)
            resultado = {"resposta": f"{corpo}\n\n_{AVISO}_", "fontes": fontes, "tipo": "resposta", "modo": modo}
        except Exception as erro:  # se a API falhar, ainda respondemos com a base
            texto = (
                f"{_resposta_offline(trechos)}\n\n_{AVISO}_\n\n"
                f"(Aviso técnico: a IA não respondeu, então mostrei o trecho da base. {str(erro)[:120]})"
            )
            resultado = {"resposta": texto, "fontes": fontes, "tipo": "resposta", "modo": "offline"}

    if registrar:
        db.registrar_conversa(limpa, resultado["resposta"], resultado["tipo"], resultado["modo"], resultado["fontes"])
    return resultado
