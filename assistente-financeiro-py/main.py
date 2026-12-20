"""Ponto de entrada do projeto. Pode rodar com o botão ▶ do VS Code ou pelo terminal:

    python main.py          -> mostra um menu (terminal ou web)
    python main.py cli      -> chat no terminal
    python main.py web      -> chat no navegador (http://localhost:3000)
    python main.py testes   -> avaliação automática
"""
import sys


def escolher() -> str:
    print("=== Fin, assistente de educação financeira ===")
    print("1 - Conversar no terminal")
    print("2 - Abrir no navegador (http://localhost:3000)")
    print("3 - Rodar os testes de avaliação")
    opcao = input("Escolha uma opção (1, 2 ou 3): ").strip()
    return {"1": "cli", "2": "web", "3": "testes"}.get(opcao, "cli")


def main() -> None:
    modo = sys.argv[1].lower() if len(sys.argv) > 1 else escolher()

    if modo == "web":
        from src.server import main as iniciar
    elif modo == "testes":
        from tests.avaliacao import main as iniciar
    else:
        from src.cli import main as iniciar
    iniciar()


if __name__ == "__main__":
    main()
