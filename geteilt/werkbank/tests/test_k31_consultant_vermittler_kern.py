"""Abnahme K31, Stufe 7: _Vermittler selbst reicht einen Rumpf in Stücken (Transfer-Encoding chunked) ganz weiter und
schreibt keine Kopfzeilen Server und Date dazu, wie bisher nur die Klasse aus starte (HM-185, HM-189)."""
import http.server
import socket
import threading

import consultant


class _Ziel(http.server.BaseHTTPRequestHandler):
    erhalten = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        _Ziel.erhalten.append(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
        daten = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


def _server(klasse):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), klasse)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_klasse_liest_stuecke_ohne_server_und_date():
    _Ziel.erhalten = []
    ziel = _server(_Ziel)
    ort = f"http://127.0.0.1:{ziel.server_address[1]}"
    vermittler = _server(type("V", (consultant._Vermittler,), {"ziel": ort, "datei": None}))
    try:
        s = socket.create_connection(("127.0.0.1", vermittler.server_address[1]), timeout=10)
        s.sendall(b"POST /v1/chat/completions HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n"
                  b"Connection: close\r\n\r\n5\r\nHallo\r\n6\r\n, Welt\r\n0\r\n\r\n")
        roh = b""
        while stueck := s.recv(65536):
            roh += stueck
        s.close()
    finally:
        for server in (vermittler, ziel):
            server.shutdown()
            server.server_close()
    kopf = roh.split(b"\r\n\r\n", 1)[0].decode("latin-1")
    assert _Ziel.erhalten == [b"Hallo, Welt"]
    assert kopf.startswith("HTTP/1.0 200 OK\r\n") and "\r\nServer:" not in kopf and "\r\nDate:" not in kopf
    assert roh.endswith(b'{"ok": true}')
