"""Welle S49 (Kit-BL-506): Zeitstempel in Cline. Der Owner am 2026-12-17, nach der Analyse des Baus von Kaskade 10 in
`Feld K`: „A und außerdem möchte ich Timestamps in Cline haben.“

Cline 4.1.28 zeigt zu einer Nachricht keine Zeit und hat dafür keine Einstellung (nachgesehen in der Erweiterung: die
Uhrzeit steht nur im Titel einer Anzeige des Kontos). Jede Antwort des Beraters geht durch den Vermittler; der setzt
vor ihr erstes Stück Text Datum und Uhrzeit in einer eigenen Zeile, im Strom und ohne Strom. Eine Antwort nur mit
Werkzeugen und die Antwort auf Clines Bitte um eine Verdichtung bekommen keinen. Aus dem Verlauf, den Cline mit der
nächsten Anfrage schickt, nimmt er den Stempel wieder heraus: Das Modell sieht seine Antworten wie vorher und ahmt ihn
nicht nach. LM Studio ist eine Attrappe.
"""
import http.client
import http.server
import json
import re
import threading
from pathlib import Path

import pytest

import consultant

WURZEL = Path(__file__).resolve().parents[3]
STEMPEL = "`17.12. 18:05`\n\n"


def _ereignis(delta, ende=None):
    wahl = {"index": 0, "delta": delta, "finish_reason": ende}
    return b"data: " + json.dumps({"choices": [wahl]}, ensure_ascii=False).encode("utf-8") + b"\n\n"


TEXT = (_ereignis({"role": "assistant", "content": ""}) + _ereignis({"reasoning_content": "Ich denke."})
        + _ereignis({"content": "\n"}) + _ereignis({"content": "Der Plan"}) + _ereignis({"content": " ist grün."})
        + _ereignis({}, "stop") + b"data: [DONE]\n\n")
WERKZEUG = (_ereignis({"role": "assistant", "content": ""})
            + _ereignis({"tool_calls": [{"index": 0, "id": "a1", "type": "function",
                                         "function": {"name": "run_commands", "arguments": "{}"}}]})
            + _ereignis({}, "tool_calls") + b"data: [DONE]\n\n")
OHNE_STROM = json.dumps({"choices": [{"index": 0, "message": {"role": "assistant", "content": "Fertig.",
                                                                 "reasoning_content": "x"}}]}).encode("utf-8")


class _LmStudio(http.server.BaseHTTPRequestHandler):
    gesehen = []
    koerper = TEXT

    def log_message(self, *a):
        pass

    def do_POST(self):
        anfrage = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.gesehen.append(anfrage)
        strom = anfrage.get("stream", True)
        koerper = self.koerper if strom else OHNE_STROM
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream" if strom else "application/json")
        self.send_header("Content-Length", str(len(koerper)))
        self.end_headers()
        self.wfile.write(koerper)


@pytest.fixture
def vermittler(monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    monkeypatch.setenv("WERKBANK_BERATER_ZEIT", "an")  # die conftest schaltet ihn für die Tests von vorher ab
    monkeypatch.setattr(consultant, "stempel", lambda: STEMPEL)
    _LmStudio.gesehen, _LmStudio.koerper = [], TEXT
    lm = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _LmStudio)
    threading.Thread(target=lm.serve_forever, daemon=True).start()
    server = consultant.starte(f"http://127.0.0.1:{lm.server_address[1]}", None, port=0)
    yield server.server_address[1]
    server.shutdown()
    server.server_close()
    lm.shutdown()
    lm.server_close()


def _anfrage(port, nachrichten, strom=True):
    verbindung = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    koerper = json.dumps({"model": "x", "stream": strom, "messages": nachrichten}).encode("utf-8")
    verbindung.request("POST", "/v1/chat/completions", body=koerper, headers={"Content-Type": "application/json"})
    antwort = verbindung.getresponse()
    daten = antwort.read()
    verbindung.close()
    return daten


def _texte(strom):
    """Die Stücke Text (delta.content) des Stroms, in ihrer Folge."""
    stuecke = []
    for zeile in strom.decode("utf-8").splitlines():
        if zeile.startswith("data:") and zeile[5:].strip() != "[DONE]":
            for wahl in json.loads(zeile[5:])["choices"]:
                if "content" in wahl["delta"]:
                    stuecke.append(wahl["delta"]["content"])
    return stuecke


MENSCH = [{"role": "system", "content": "s"}, {"role": "user", "content": '<user_input mode="act">Weiter</user_input>'}]


def test_der_zeitstempel_steht_vor_dem_ersten_stueck_text(vermittler):
    strom = _anfrage(vermittler, MENSCH)
    assert _texte(strom) == ["", "\n", STEMPEL + "Der Plan", " ist grün."], strom
    assert b"reasoning_content" not in strom, "das Denken bleibt draußen, wie vorher"


def test_eine_antwort_nur_mit_werkzeugen_bekommt_keinen(vermittler):
    _LmStudio.koerper = WERKZEUG
    strom = _anfrage(vermittler, MENSCH)
    assert _texte(strom) == [""] and b"run_commands" in strom and STEMPEL.encode() not in strom, strom


def test_auch_ohne_strom(vermittler):
    daten = json.loads(_anfrage(vermittler, MENSCH, strom=False))
    assert daten["choices"][0]["message"] == {"role": "assistant", "content": STEMPEL + "Fertig."}, daten


def test_die_verdichtung_bekommt_keinen(vermittler):
    bitte = MENSCH + [{"role": "user", "content": consultant.VERDICHTUNG + " in detail."}]
    assert _texte(_anfrage(vermittler, bitte)) == ["", "\n", "Der Plan", " ist grün."]


def test_das_modell_sieht_seine_antworten_ohne_stempel(vermittler):
    verlauf = MENSCH + [
        {"role": "assistant", "content": STEMPEL + "**Stand**\n\nGrün."},
        {"role": "user", "content": '<user_input mode="act">A</user_input>'},
        {"role": "assistant", "content": [{"type": "text", "text": STEMPEL + "Ich fahre."}],
         "tool_calls": [{"id": "a1", "type": "function", "function": {"name": "run_commands", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "a1", "content": "`17.12. 18:05`\n\nbleibt: kein Text des Beraters"},
        {"role": "assistant", "content": None,
         "tool_calls": [{"id": "a2", "type": "function", "function": {"name": "run_commands", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "a2", "content": "ok"}]
    _anfrage(vermittler, verlauf)
    gesehen = _LmStudio.gesehen[-1]["messages"]
    assert gesehen[2]["content"] == "**Stand**\n\nGrün."
    assert gesehen[4]["content"] == [{"type": "text", "text": "Ich fahre."}]
    assert gesehen[5]["content"].startswith("`17.12. 18:05`"), "nur die Antworten des Beraters"
    assert gesehen[6]["content"] is None and "content" in gesehen[6]


def test_ausgeschaltet_kein_stempel(vermittler, monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_ZEIT", "aus")
    assert _texte(_anfrage(vermittler, MENSCH)) == ["", "\n", "Der Plan", " ist grün."]
    verlauf = MENSCH + [{"role": "assistant", "content": STEMPEL + "Grün."}, MENSCH[1]]
    _anfrage(vermittler, verlauf)
    assert _LmStudio.gesehen[-1]["messages"][2]["content"] == "Grün.", "aus dem Verlauf nimmt er ihn immer"


def test_der_stempel_nennt_datum_und_uhrzeit():
    wert = consultant.stempel()
    assert re.fullmatch(r"`\d{2}\.\d{2}\. \d{2}:\d{2}`\n\n", wert), wert
    assert consultant.ohne_stempel(wert + "Text") == ("Text", True)
    assert consultant.ohne_stempel("Text `17.12. 18:05`\n\n") == ("Text `17.12. 18:05`\n\n", False)
    assert consultant.ohne_stempel(None) == (None, False)
