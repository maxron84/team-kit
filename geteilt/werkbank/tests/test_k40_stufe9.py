import http.client
import http.server
import json
import threading

import consultant


def _mock_backend():
    received = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_POST(self):
            laenge = int(self.headers.get("Content-Length") or 0)
            koerper = self.rfile.read(laenge) if laenge > 0 else None
            received["koerper"] = koerper
            antwort = b'{"choices":[{"delta":{"content":"ok"}}]}'
            self.send_response_only(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(antwort)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(antwort)
            self.wfile.flush()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1], received


def _vermittler(ziel_port):
    kl = type("V", (consultant._Vermittler,), {"ziel": f"http://127.0.0.1:{ziel_port}", "datei": None})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), kl)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]


def _post(port, path, body):
    c = http.client.HTTPConnection("127.0.0.1", port)
    c.request("POST", path, body=body, headers={"Content-Type": "application/json"})
    erg = c.getresponse()
    erg.read()
    c.close()


def test_reasoning_content_wird_entfernt():
    ms, mp, recv = _mock_backend()
    vs, vp = _vermittler(mp)
    try:
        koerper = json.dumps(
            {"messages": [
                {"role": "user", "content": "Hallo"},
                {"role": "assistant", "content": "Moin", "reasoning_content": "überlegen …"},
                {"role": "user", "content": "Danke"},
                {"role": "assistant", "content": "Gern", "reasoning_content": "nachdenken …"},
            ]},
            ensure_ascii=False, separators=(",", ":"),
        ).encode("utf-8")
        _post(vp, "/v1/chat/completions", koerper)
        weiter = recv["koerper"]
        assert weiter is not None
        daten = json.loads(weiter)
        for n in daten["messages"]:
            if n["role"] == "assistant":
                assert "reasoning_content" not in n
        assert daten["messages"][1]["content"] == "Moin"
        assert daten["messages"][3]["content"] == "Gern"
        assert daten["messages"][0] == {"role": "user", "content": "Hallo"}
        assert daten["messages"][2] == {"role": "user", "content": "Danke"}
    finally:
        vs.shutdown(); vs.server_close()
        ms.shutdown(); ms.server_close()


def test_compact_serialisierung():
    ms, mp, recv = _mock_backend()
    vs, vp = _vermittler(mp)
    try:
        koerper = json.dumps(
            {"messages": [
                {"role": "assistant", "content": "A", "reasoning_content": "X"},
            ]}
        ).encode("utf-8")
        _post(vp, "/v1/chat/completions", koerper)
        weiter = recv["koerper"]
        assert weiter is not None
        text = weiter.decode("utf-8")
        assert b": " not in weiter
        assert b", " not in weiter
        daten = json.loads(weiter)
        assert daten["messages"][0]["content"] == "A"
        assert "reasoning_content" not in daten["messages"][0]
    finally:
        vs.shutdown(); vs.server_close()
        ms.shutdown(); ms.server_close()


def test_ohne_reasoning_content_byte_fuer_byte(monkeypatch):
    # Kit-BL-430: ohne Denkstufe geht der Rumpf wie bisher durch; die Denkstufe prüft test_bl430_s19_berater.
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    ms, mp, recv = _mock_backend()
    vs, vp = _vermittler(mp)
    try:
        koerper = json.dumps(
            {"messages": [{"role": "user", "content": "Hallo"}, {"role": "assistant", "content": "Hi"}]}
        ).encode("utf-8")
        _post(vp, "/v1/chat/completions", koerper)
        assert recv["koerper"] == koerper
    finally:
        vs.shutdown(); vs.server_close()
        ms.shutdown(); ms.server_close()


def test_nicht_json_byte_fuer_byte():
    ms, mp, recv = _mock_backend()
    vs, vp = _vermittler(mp)
    try:
        koerper = b"kein json hier"
        _post(vp, "/v1/chat/completions", koerper)
        assert recv["koerper"] == koerper
    finally:
        vs.shutdown(); vs.server_close()
        ms.shutdown(); ms.server_close()


def test_json_ohne_messages_key_unverändert():
    ms, mp, recv = _mock_backend()
    vs, vp = _vermittler(mp)
    try:
        koerper = b'{"model":"gpt","temperature":0.7}'
        _post(vp, "/v1/chat/completions", koerper)
        assert recv["koerper"] == koerper
    finally:
        vs.shutdown(); vs.server_close()
        ms.shutdown(); ms.server_close()


def test_reasoning_content_nicht_assistant_bleibt():
    ms, mp, recv = _mock_backend()
    vs, vp = _vermittler(mp)
    try:
        koerper = json.dumps(
            {"messages": [
                {"role": "system", "content": "sys", "reasoning_content": "sys-thinking"},
                {"role": "assistant", "content": "resp", "reasoning_content": "thinking"},
            ]},
            ensure_ascii=False, separators=(",", ":"),
        ).encode("utf-8")
        _post(vp, "/v1/chat/completions", koerper)
        daten = json.loads(recv["koerper"])
        assert "reasoning_content" not in daten["messages"][1]
        assert daten["messages"][0]["reasoning_content"] == "sys-thinking"
    finally:
        vs.shutdown(); vs.server_close()
        ms.shutdown(); ms.server_close()
