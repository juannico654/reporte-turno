import json
import subprocess
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"

DEFAULT_CONFIG = {
    "nombre": "Nicolas Castillo",
    "cedula": "1193123161",
    "cargo": "Aprendiz",
    "fecha": "Hoy",
    "gerencia": "Gerente De Tecnologia",
    "reporta_a": "Jefe De Aseguramiento De Calidad De Software",
    "equipo": "Equipo Administrativo",
    "laborando": "Presencial",
    "lugar": "Sede Administrativa",
    "sede": "Sede administrativa Bogota",
    "horario": "Automatico segun el dia",
    "grupo": "100% Presencial - Presencial todos los dias",
    "novedad": "No",
    "email": "jnicolascl7@gmail.com",
}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/config":
            if CONFIG_PATH.exists():
                try:
                    value = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    value = DEFAULT_CONFIG
            else:
                value = DEFAULT_CONFIG
            self.send_json(200, value)
            return

        file_path = BASE_DIR / ("index.html" if path in ("/", "/index.html") else path.lstrip("/"))
        if not file_path.is_file():
            self.send_error(404)
            return
        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        path = urlparse(self.path).path
        if path not in ("/config", "/run"):
            self.send_error(404)
            return

        if path == "/config":
            length = int(self.headers.get("Content-Length", "0"))
            try:
                value = json.loads(self.rfile.read(length).decode("utf-8"))
                CONFIG_PATH.write_text(
                    json.dumps(value, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
            except (json.JSONDecodeError, OSError) as error:
                self.send_json(400, {"error": str(error)})
                return
            self.send_json(200, {"saved": True})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            value = json.loads(self.rfile.read(length).decode("utf-8")) if length else DEFAULT_CONFIG
            CONFIG_PATH.write_text(
                json.dumps(value, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            subprocess.Popen(
                [sys.executable, str(BASE_DIR / "rellenar_formulario.py")],
                cwd=str(BASE_DIR),
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0,
            )
        except (json.JSONDecodeError, OSError) as error:
            self.send_json(400, {"error": str(error)})
            return
        self.send_json(200, {"started": True})

    def log_message(self, format, *args):
        return


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    webbrowser.open("http://127.0.0.1:8000/")
    server.serve_forever()


if __name__ == "__main__":
    main()
