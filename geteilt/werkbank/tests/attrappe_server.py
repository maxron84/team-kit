"""Attrappe eines OpenAI-kompatiblen Servers (LM Studio) aus http.server.

Das Drehbuch bestimmt, wie `POST /v1/chat/completions` beantwortet wird. Der Strom
folgt dem echten Mitschnitt in tests/daten/lmstudio-strom.txt.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STROM = Path(__file__).resolve().parent / "daten" / "lmstudio-strom.txt"

FEHLER_CONTENT_TYP = (
    "{\"error\":\"Invalid 'content': 'content' objects must have a 'type' field "
    "that is either 'text' or 'image_url'.\"}"
)
FEHLER_BILD_URL = "{\"error\":\"'url' field must be a base64 encoded image.\"}"


def echte_stuecke():
    """Die Ereignisse des Mitschnitts, je einschliesslich Leerzeile."""
    roh = STROM.read_bytes()
    return [e + b"\n\n" for e in roh.split(b"\n\n") if e.strip()]


def stueck(delta=None, finish=None, usage=None):
    daten = {
        "id": "chatcmpl-attrappe",
        "object": "chat.completion.chunk",
        "model": "attrappe",
        "choices": [] if delta is None and finish is None else [
            {"index": 0, "delta": delta or {}, "logprobs": None,
             "finish_reason": finish}
        ],
    }
    if usage:
        daten["usage"] = usage
    return b"data: " + json.dumps(daten).encode() + b"\n\n"


class Attrappe:
    """Startet sich in einem Faden auf 127.0.0.1 mit freiem Port.

    modus: strom (echter Mitschnitt) | eigen (Stuecke aus `stuecke`) | http
    (`status`, `text`) | abbruch (die Haelfte des Mitschnitts, dann Trennung) |
    pause (antwortet nie) | length (Mitschnitt mit finish_reason length) |
    ohne_done (Mitschnitt ohne `[DONE]`) | drehbuch (Anfrage n bekommt die Stuecke
    `drehbuch[n]`; ist es zu Ende, antwortet die Attrappe mit HTTP 500).
    warte_s: so lange wartet sie vor jeder Antwort auf eine Anfrage (Vorgabe 0, K29).
    """

    def __init__(self, modus="strom", status=500, text="", stuecke=None, drehbuch=None, warte_s=0.0):
        self.modus = modus
        self.status = status
        self.text = text
        self.stuecke = stuecke or []
        self.drehbuch = drehbuch or []
        self.warte_s = warte_s
        self.anfragen = []
        self._ende = threading.Event()
        attrappe = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *args):
                pass

            def do_GET(self):
                if self.path == "/v1/models":
                    self._json(200, b'{"data":[{"id":"attrappe"}]}')
                else:
                    self._json(404, b'{"error":"unbekannt"}')

            def do_POST(self):
                laenge = int(self.headers.get("Content-Length", 0))
                koerper = json.loads(self.rfile.read(laenge) or b"{}")
                attrappe.anfragen.append({"pfad": self.path, "koerper": koerper})
                if self.path != "/v1/chat/completions":
                    self._json(404, b'{"error":"unbekannt"}')
                    return
                attrappe._antworte(self)

            def _json(self, status, daten):
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(daten)))
                self.end_headers()
                self.wfile.write(daten)

        self.handler = Handler
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self._faden = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self._faden.start()
        return self

    def __exit__(self, *args):
        self._ende.set()
        self.server.shutdown()
        self.server.server_close()

    def _antworte(self, h):
        if self.warte_s:
            self._ende.wait(self.warte_s)
        if self.modus == "http":
            h._json(self.status, self.text.encode("utf-8"))
            return
        if self.modus == "pause":
            self._ende.wait(30)
            return
        if self.modus == "drehbuch":
            nummer = len(self.anfragen) - 1
            if nummer >= len(self.drehbuch):
                h._json(500, b'{"error":"drehbuch zu Ende"}')
                return
        h.send_response(200)
        h.send_header("Content-Type", "text/event-stream")
        h.send_header("Transfer-Encoding", "chunked")
        h.end_headers()
        if self.modus == "eigen":
            teile = list(self.stuecke)
        elif self.modus == "drehbuch":
            teile = list(self.drehbuch[len(self.anfragen) - 1])
        else:
            teile = echte_stuecke()
        if self.modus == "length":
            teile = [t.replace(b'"finish_reason":"stop"', b'"finish_reason":"length"')
                     for t in teile]
        if self.modus == "ohne_done":
            teile = [t for t in teile if b"[DONE]" not in t]
        if self.modus == "abbruch":
            for t in teile[: len(teile) // 2]:
                self._chunk(h, t)
            h.wfile.flush()
            h.close_connection = True
            h.connection.close()
            return
        for t in teile:
            self._chunk(h, t)
        h.wfile.write(b"0\r\n\r\n")

    @staticmethod
    def _chunk(h, daten):
        h.wfile.write(b"%x\r\n" % len(daten) + daten + b"\r\n")
        h.wfile.flush()
