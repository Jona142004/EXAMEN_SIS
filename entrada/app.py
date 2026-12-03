"""Servicio entrada: recibe cantidad y precio, pide el calculo a procesador por HTTP."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse, parse_qs
from urllib.request import urlopen

PUERTO = 5000
# Nombre del servicio de Compose + puerto interno (NO localhost).
PROCESADOR_URL = os.environ.get("PROCESADOR_URL", "http://procesador:5001")


class Handler(BaseHTTPRequestHandler):
    def _responder(self, codigo, datos):
        cuerpo = json.dumps(datos).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/subtotal":
            return self._responder(404, {"error": "use /subtotal?cantidad=N&precio=P"})
        params = parse_qs(url.query)
        if "cantidad" not in params or "precio" not in params:
            return self._responder(400, {"error": "faltan cantidad y/o precio"})
        consulta = urlencode({"cantidad": params["cantidad"][0], "precio": params["precio"][0]})
        destino = f"{PROCESADOR_URL}/calcular?{consulta}"
        try:
            with urlopen(destino, timeout=5) as r:
                return self._responder(r.status, json.loads(r.read()))
        except HTTPError as e:
            return self._responder(e.code, json.loads(e.read()))
        except URLError as e:
            return self._responder(502, {"error": f"no se pudo contactar a procesador: {e.reason}"})


if __name__ == "__main__":
    print(f"entrada escuchando en puerto {PUERTO}, procesador en {PROCESADOR_URL}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PUERTO), Handler).serve_forever()
