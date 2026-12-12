"""Abnahme K30, Stufe 16 (BL-37): Der Vermittler läuft nur auf 127.0.0.1, reicht jede Anfrage an LM Studio weiter
und die Antwort unverändert zurück; mit Datei hält er jede Anfrage an /v1/chat/completions samt Antwort im Mitschnitt
fest, ohne Datei nichts. Eine Attrappe von LM Studio auf 127.0.0.1, unter tmp_path."""
import http.server
import json
import threading
import urllib.request

import pytest

import consultant

STROM = b'data: {"choices": [{"index": 0, "delta": {"content": "Hallo Mensch."}}]}\n\ndata: [DONE]\n\n'
MODELLE = b'{"data": [{"id": "lokal/x"}]}'


class _LmStudio(http.server.BaseHTTPRequestHandler):
    gesehen = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        self.gesehen.append(("GET", self.path, b""))
        self._senden("application/json", MODELLE)

    def do_POST(self):
        koerper = self.rfile.read(int(self.headers["Content-Length"]))
        self.gesehen.append(("POST", self.path, koerper))
        self._senden("text/event-stream", STROM)

    def _senden(self, art, daten):
        self.send_response(200)
        self.send_header("Content-Type", art)
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


@pytest.fixture
def lm_studio():
    _LmStudio.gesehen = []
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _LmStudio)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def _anfrage(port, pfad, koerper=None):
    kopf = {"Content-Type": "application/json"} if koerper else {}
    anfrage = urllib.request.Request(f"http://127.0.0.1:{port}{pfad}", data=koerper, headers=kopf)
    with urllib.request.urlopen(anfrage, timeout=10) as antwort:
        return antwort.status, antwort.headers.get("Content-Type"), antwort.read()


def _frage(text):
    return json.dumps({"messages": [{"role": "user", "content": text}]}).encode("utf-8")


def test_vermittler_reicht_weiter_und_haelt_fest(lm_studio, tmp_path, monkeypatch):
    # Kit-BL-430: ohne Denkstufe reicht er den Rumpf wie bisher weiter; die Denkstufe prüft test_bl430_s19_berater.
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    datei = tmp_path / "mitschnitt.md"
    server = consultant.starte(lm_studio, datei, port=0)
    try:
        port = server.server_address[1]
        assert server.server_address[0] == "127.0.0.1"
        assert _anfrage(port, "/v1/models") == (200, "application/json", MODELLE)
        assert _anfrage(port, "/v1/chat/completions", _frage("Was steht an?")) == (200, "text/event-stream", STROM)
    finally:
        server.shutdown()
        server.server_close()
    assert _LmStudio.gesehen == [("GET", "/v1/models", b""), ("POST", "/v1/chat/completions", _frage("Was steht an?"))]
    text = datei.read_text(encoding="utf-8")
    assert text.count("## ") == 1 and "**Mensch:** Was steht an?" in text and "**Consultant:** Hallo Mensch." in text


def test_ohne_datei_kein_mitschnitt(lm_studio, tmp_path):
    server = consultant.starte(lm_studio, None, port=0)
    try:
        assert _anfrage(server.server_address[1], "/v1/chat/completions", _frage("x"))[0] == 200
    finally:
        server.shutdown()
        server.server_close()
    assert list(tmp_path.iterdir()) == []
