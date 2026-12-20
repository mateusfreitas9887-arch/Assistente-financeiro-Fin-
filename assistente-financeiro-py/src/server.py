"""Interface web simples (biblioteca padrão): python -m src.server"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import db
from .assistente import perguntar
from .llm import provedor

PAGINA = (Path(__file__).parent / "web" / "index.html").read_text(encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    def _enviar(self, status: int, tipo: str, corpo: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/":
            html = PAGINA.replace("{{MODO}}", provedor())
            self._enviar(200, "text/html; charset=utf-8", html.encode("utf-8"))
        else:
            self._enviar(404, "text/plain; charset=utf-8", "Não encontrado".encode("utf-8"))

    def do_POST(self):
        if self.path != "/api/chat":
            return self._enviar(404, "text/plain; charset=utf-8", b"Not found")
        try:
            tamanho = min(int(self.headers.get("Content-Length", 0)), 100_000)
            dados = json.loads(self.rfile.read(tamanho) or b"{}")
            historico = dados.get("historico") if isinstance(dados.get("historico"), list) else []
            r = perguntar(dados.get("pergunta", ""), historico)
            self._enviar(200, "application/json; charset=utf-8", json.dumps(r, ensure_ascii=False).encode("utf-8"))
        except (ValueError, KeyError):
            self._enviar(400, "application/json", json.dumps({"erro": "Requisição inválida"}).encode("utf-8"))

    def log_message(self, *args):  # silencia o log de cada requisição
        pass


def main() -> None:
    db.inicializar()
    porta = int(os.environ.get("PORT", 3000))
    print(f"Fin rodando em http://localhost:{porta} (modo: {provedor()})")
    ThreadingHTTPServer(("0.0.0.0", porta), Handler).serve_forever()


if __name__ == "__main__":
    main()
