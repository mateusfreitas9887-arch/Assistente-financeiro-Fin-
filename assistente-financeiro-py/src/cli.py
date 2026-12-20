"""Conversa pelo terminal: python -m src.cli"""
from . import db
from .assistente import perguntar
from .llm import provedor


def main() -> None:
    db.inicializar()
    historico: list[dict] = []
    print("=== Fin, assistente de educação financeira ===")
    print(f'Modo: {provedor()} | Digite "sair" para encerrar.\n')
    while True:
        try:
            entrada = input("Você: ")
        except (EOFError, KeyboardInterrupt):
            break
        if entrada.strip().lower() in {"sair", "exit", "quit"}:
            break
        r = perguntar(entrada, historico)
        print(f"\nFin: {r['resposta']}")
        if r["fontes"]:
            print(f"(fontes: {'; '.join(r['fontes'])})")
        print()
        historico += [{"role": "user", "content": entrada}, {"role": "assistant", "content": r["resposta"]}]


if __name__ == "__main__":
    main()
