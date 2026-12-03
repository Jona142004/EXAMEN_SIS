"""Servicio procesador: calcula subtotal = cantidad * precio."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PUERTO = 5001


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
        if url.path != "/calcular":
            return self._responder(404, {"error": "ruta no encontrada"})
        params = parse_qs(url.query)
        try:
            cantidad = float(params["cantidad"][0])
            precio = float(params["precio"][0])
        except (KeyError, ValueError):
            return self._responder(400, {"error": "cantidad y precio deben ser numericos"})
        subtotal = cantidad * precio
        if subtotal.is_integer():
            subtotal = int(subtotal)
        self._responder(200, {"cantidad": cantidad, "precio": precio, "subtotal": subtotal})


if __name__ == "__main__":
    print(f"procesador escuchando en puerto {PUERTO}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PUERTO), Handler).serve_forever()
