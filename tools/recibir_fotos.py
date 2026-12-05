#!/usr/bin/env python3
"""Servidor local que baja fotos de Instagram.

Uso: .venv/bin/python tools/recibir_fotos.py <carpeta_destino>
Después, desde el navegador interno (logueado en Instagram), navegar a
  http://127.0.0.1:8898/save?d=<JSON urlencoded [[nombre.jpg, url], ...]>
y el servidor descarga cada URL a la carpeta destino.
"""
import http.server, json, os, sys, urllib.parse, urllib.request

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "entrada")
os.makedirs(OUT, exist_ok=True)


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        msg = "nada"
        if "d" in q:
            items = json.loads(q["d"][0])
            ok, errs = 0, []
            for name, u in items:
                try:
                    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                    with open(os.path.join(OUT, os.path.basename(name)), "wb") as f:
                        f.write(urllib.request.urlopen(req, timeout=30).read())
                    ok += 1
                except Exception as ex:
                    errs.append(f"{name}: {ex}")
            msg = f"guardadas {ok} de {len(items)} " + " | ".join(errs[:5])
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(msg.encode())


http.server.HTTPServer(("127.0.0.1", 8898), H).serve_forever()
