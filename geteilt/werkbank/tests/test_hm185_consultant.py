import http.client
import http.server
import threading

import consultant


def test_chunked_rumpf_wird_weitergereicht(monkeypatch):
    # Kit-BL-430: ohne Denkstufe reicht er den Rumpf wie bisher weiter; die Denkstufe prüft test_bl430_s19_berater.
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    ergebnis = []

    class _Ziel(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            laenge = int(self.headers.get("Content-Length") or 0)
            koerper = self.rfile.read(laenge) if laenge > 0 else b""
            ergebnis.append(koerper)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"choices":[{"message":{"content":"ok"}}]}')

        def log_message(self, *args):
            pass

    ziel_server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Ziel)
    ziel_port = ziel_server.server_address[1]
    threading.Thread(target=ziel_server.serve_forever, daemon=True).start()

    proxy = None
    try:
        proxy = consultant.starte(f"http://127.0.0.1:{ziel_port}", port=0)
        proxy_port = proxy.server_address[1]

        verbindung = http.client.HTTPConnection("127.0.0.1", proxy_port)
        verbindung.putrequest("POST", "/v1/chat/completions")
        verbindung.putheader("Transfer-Encoding", "chunked")
        verbindung.endheaders()

        body = b'{"messages":[{"role":"user","content":"hallo"}]}'
        chunk = f"{len(body):x}\r\n".encode() + body + b"\r\n0\r\n\r\n"
        verbindung.send(chunk)

        erg = verbindung.getresponse()
        erg.read()
        verbindung.close()

        assert ergebnis == [body]
    finally:
        if proxy is not None:
            proxy.shutdown()
            proxy.server_close()
        ziel_server.shutdown()
        ziel_server.server_close()
