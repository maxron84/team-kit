import http.server
import json
import socket
import threading

import consultant


def test_eine_antwort_kein_doppel_header(tmp_path, monkeypatch):
    """HM-189: Der Client erhält genau eine HTTP-Antwort – Statuszeile, alle Headern,
    Leere Zeile, dann der Body als durchströmte SSE-Chunks; danach keine weiteren Bytes."""
    sse_bytes = b'data: {"choices":[{"delta":{"content":"Hallo"}}]}\n\ndata: [DONE]\n\n'

    class _Hintergrund(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            # K31: den Rumpf lesen; ungelesen schließt Windows die Verbindung mit RST, und der Vermittler sah
            # manchmal WinError 10053 statt der Antwort (Wackler im Bestand vor HM-192, 10.11.)
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            self.send_response(200, "OK")
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("X-Request-Id", "abc")
            self.end_headers()
            self.wfile.write(sse_bytes)
            self.wfile.flush()

    hintergrund = http.server.HTTPServer(("127.0.0.1", 0), _Hintergrund)
    bg_port = hintergrund.server_address[1]
    threading.Thread(target=hintergrund.serve_forever, daemon=True).start()

    vermittler = consultant.starte(f"http://127.0.0.1:{bg_port}", port=0)
    vm_port = vermittler.server_address[1]

    try:
        s = socket.create_connection(("127.0.0.1", vm_port), timeout=5)
        koerper = json.dumps({"messages": [{"role": "user", "content": "Hi"}]}).encode()
        anfrage = (
            b"POST /v1/chat/completions HTTP/1.1\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: " + str(len(koerper)).encode() + b"\r\n"
            b"Connection: close\r\n"
            b"\r\n" + koerper
        )
        s.sendall(anfrage)
        roh = b""
        while chunk := s.recv(65536):
            roh += chunk
        s.close()

        expected = (
            b"HTTP/1.0 200 OK\r\n"
            b"Content-Type: text/event-stream\r\n"
            b"X-Request-Id: abc\r\n"
            b"Connection: close\r\n"
            b"\r\n"
            + sse_bytes
        )
        assert roh == expected
    finally:
        vermittler.shutdown()
        vermittler.server_close()
        hintergrund.shutdown()
        hintergrund.server_close()
