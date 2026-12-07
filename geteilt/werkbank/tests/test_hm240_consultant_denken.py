"""HM-240: Cline bekommt das Denken des Modells über den Vermittler und zählt es mit (Reproducer vom Finder).

Der Vermittler streicht das Denken seit K40 aus jeder Anfrage; in der Antwort reicht er es Byte für Byte an Cline.
Cline speichert es und zählt es in seiner Schätzung, verdichtet darum zu früh. Zusage: Was Cline über den Vermittler
von einer Antwort bekommt, trägt kein reasoning_content; alles andere kommt wie heute an.
"""
import http.client
import http.server
import json
import threading
import time

import pytest

import consultant

DENKEN_1 = 'data: {"choices":[{"index":0,"delta":{"role":"assistant","reasoning_content":"Ich überlege "}}]}'
DENKEN_2 = 'data: {"choices":[{"index":0,"delta":{"reasoning_content":"noch \\"lange\\" weiter."}}]}'
INHALT_1 = 'data: {"choices":[{"index":0,"delta":{"content":"Hal"}}]}'
INHALT_2 = 'data: {"choices":[{"index":0,"delta":{"content":"lo"}}]}'
WERKZEUG = ('data: {"choices":[{"index":0,"delta":{"tool_calls":[{"index":0,"id":"a1","type":"function",'
            '"function":{"name":"read_files","arguments":"{}"}}]}}]}')
ENDE = "data: [DONE]"


def _strom_backend(stuecke):
    """Ein LM Studio als Attrappe: antwortet auf jedes POST mit text/event-stream aus stuecke (Bytes), jedes Stück
    einzeln geschrieben und gespült, mit kurzer Pause dazwischen, damit der Vermittler sie getrennt liest."""
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_POST(self):
            laenge = int(self.headers.get("Content-Length") or 0)
            if laenge:
                self.rfile.read(laenge)
            self.send_response_only(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Connection", "close")
            self.end_headers()
            for s in stuecke:
                self.wfile.write(s)
                self.wfile.flush()
                time.sleep(0.05)

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def _json_backend(koerper):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_POST(self):
            laenge = int(self.headers.get("Content-Length") or 0)
            if laenge:
                self.rfile.read(laenge)
            self.send_response_only(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(koerper)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(koerper)
            self.wfile.flush()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def _ueber_vermittler(backend):
    """Eine Anfrage an /v1/chat/completions über den Vermittler zu backend; liefert den Körper, den Cline bekommt."""
    kl = type("V", (consultant._Vermittler,), {"ziel": f"http://127.0.0.1:{backend.server_address[1]}",
                                                "datei": None})
    vermittler = http.server.ThreadingHTTPServer(("127.0.0.1", 0), kl)
    threading.Thread(target=vermittler.serve_forever, daemon=True).start()
    try:
        c = http.client.HTTPConnection("127.0.0.1", vermittler.server_address[1], timeout=10)
        c.request("POST", "/v1/chat/completions", body=b'{"messages":[{"role":"user","content":"Hallo"}],"stream":true}',
                  headers={"Content-Type": "application/json"})
        erg = c.getresponse()
        koerper = erg.read()
        c.close()
        return erg.status, koerper
    finally:
        vermittler.shutdown()
        vermittler.server_close()
        backend.shutdown()
        backend.server_close()


def _datenzeilen(koerper):
    return [z for z in koerper.decode("utf-8").split("\n") if z.startswith("data:")]


def test_strom_ohne_denken_rest_wie_vorher():
    # Die zweite Denk-Zeile kommt in zwei Stücken: Der Vermittler muss eine angefangene Zeile zu Ende lesen.
    teil = len(DENKEN_2) // 2
    stuecke = [f"{DENKEN_1}\n\n{DENKEN_2[:teil]}".encode("utf-8"), f"{DENKEN_2[teil:]}\n\n".encode("utf-8"),
               f"{INHALT_1}\n\n{INHALT_2}\n\n{WERKZEUG}\n\n{ENDE}\n\n".encode("utf-8")]
    status, koerper = _ueber_vermittler(_strom_backend(stuecke))
    assert status == 200
    assert b"reasoning_content" not in koerper
    zeilen = _datenzeilen(koerper)
    # Zeilen ohne Denken kommen Zeichen für Zeichen an, in derselben Folge, samt [DONE].
    assert [z for z in zeilen if z in (INHALT_1, INHALT_2, WERKZEUG, ENDE)] == [INHALT_1, INHALT_2, WERKZEUG, ENDE]
    # Jede Zeile bleibt gültiges JSON; aus den Denk-Zeilen fehlt nur das Denken, die Rolle bleibt.
    daten = [json.loads(z[5:]) for z in zeilen if z != ENDE]
    assert all("choices" in d for d in daten)
    assert any(d["choices"][0]["delta"].get("role") == "assistant" for d in daten)
    text = "".join(d["choices"][0]["delta"].get("content") or "" for d in daten)
    assert text == "Hallo"


def test_strom_ohne_denken_bleibt_unveraendert():
    roh = f"{INHALT_1}\n\n{INHALT_2}\n\n{ENDE}\n\n".encode("utf-8")
    status, koerper = _ueber_vermittler(_strom_backend([roh]))
    assert status == 200
    assert koerper == roh  # ohne Denken Byte für Byte wie heute (grün vor und nach dem Fix)


def test_json_ohne_denken():
    antwort = {"id": "x", "choices": [{"index": 0, "message": {"role": "assistant", "content": "Moin",
                                                              "reasoning_content": "erst denken"},
                                       "finish_reason": "stop"}], "usage": {"prompt_tokens": 5}}
    status, koerper = _ueber_vermittler(_json_backend(json.dumps(antwort, ensure_ascii=False).encode("utf-8")))
    assert status == 200
    daten = json.loads(koerper)
    nachricht = daten["choices"][0]["message"]
    assert "reasoning_content" not in nachricht
    assert nachricht == {"role": "assistant", "content": "Moin"}
    assert daten["usage"] == {"prompt_tokens": 5} and daten["id"] == "x"
