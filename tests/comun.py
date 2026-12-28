"""Arranque común de las pruebas: sirve el repo en local y abre un navegador sin interfaz.

Uso: python3 tests/pdf.py   (hace falta: pip install playwright, y Chrome o `playwright install chromium`)
KAIRO_RAIZ prueba otra carpeta. No se deja salir a internet: lo que no esté en el repo, no carga.
"""
import contextlib, functools, http.server, os, re, shutil, threading
from playwright.sync_api import sync_playwright

RAIZ = os.environ.get("KAIRO_RAIZ") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _Mudo(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@contextlib.contextmanager
def navegador(**opciones):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Mudo, directory=RAIZ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/index.html"
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which("google-chrome") or None)
        c = b.new_context(**{"viewport": {"width": 1300, "height": 850}, "locale": "es-ES", **opciones})
        c.set_default_timeout(8000)
        c.errores = []  # fallos de JavaScript, bloqueos de la CSP y peticiones a otros servidores
        c.route(re.compile(r"^https?://(?!127\.0\.0\.1)"), lambda r: (c.errores.append("pide " + r.request.url), r.abort()))

        def vigila(g):
            g.on("pageerror", lambda e: c.errores.append(str(e)))
            g.on("console", lambda m: m.type == "error" and c.errores.append(m.text))

        c.on("page", vigila)
        try:
            yield c, url
        finally:
            b.close()
            srv.shutdown()


def comprobar(bien, texto):
    print(("bien  " if bien else "FALLO ") + texto)
    comprobar.fallos += not bien


comprobar.fallos = 0


def fin():
    raise SystemExit(1 if comprobar.fallos else 0)
