"""Kit-BL-430, BL-431, BL-433, Skizze H, Welle S19: Der Berater verliert keine Stunden mehr an Denken, leere Antworten
und eine Suche, die das Update schon erledigt hat.

DER ANLASS (2026-12-12)
    Im Feld lief der Berater nach dem Update auf S18 von 13:25 bis 16:10. Cline schickt keine Denkstufe, und das Modell
    dachte in 18 Schritten je über drei Minuten, bis 19000 Token; einmal bis an die Grenze von max_tokens, dann bekam
    Cline eine leere Antwort („cut off“). Zweieinhalb Stunden suchte er die Ursache eines Halts von Stufe 6, die das
    Update schon behoben hatte: `stand` sagte nicht, dass das Kit nach dem Halt kam. Gleich nach dem „cut off“ schrieb
    er Stufe 6 selbst in den Produktivcode und nahm es zehn Minuten später zurück.

WAS HIER GEPRUEFT WIRD
    (1) denkstufe: medium, wenn WERKBANK_BERATER_DENKSTUFE nichts Gültiges sagt; low, medium, high; aus heißt keine.
    (2) Der Vermittler setzt zu LM Studio die Denkstufe, wo die Anfrage keine trägt; eine eigene bleibt, und zu
        OpenRouter setzt er keine.
    (3) Eine leere Antwort an der Grenze: WARNING mit dem Rat für Cline, die nächste Anfrage mit low, danach wieder
        medium. Je Antwort eine Zeile INFO mit Token und Denken.
    (4) auswertung liest Text, Denken, Werkzeugaufrufe, finish_reason und usage aus Strom und JSON.
    (5) bau_bereich und der Vermittler: Schreibt der Berater mit editor in den Produktivcode, die Tests, team/, TEAM.md
        oder den Notizordner, steht eine WARNING im Terminal, und die nächste Anfrage trägt einmal den Hinweis; eine
        Wegwerf-Kopie außerhalb des Projekts und der Plan-Ordner bleiben still.
    (6) stand nennt ein Update des Kits nach dem letzten Halt und den Neustart mit Schritt 2 der Sequenz.
"""
import http.client
import http.server
import json
import subprocess
import threading
from pathlib import Path
from typing import ClassVar

import consultant
import stand


def _strom(*stuecke):
    return b"".join(b"data: " + json.dumps(s).encode("utf-8") + b"\n\n" for s in stuecke) + b"data: [DONE]\n\n"


LEER_AN_DER_GRENZE = _strom({"choices": [{"delta": {"reasoning_content": "denke " * 50}}]},
                            {"choices": [{"delta": {}, "finish_reason": "length"}]},
                            {"choices": [], "usage": {"completion_tokens": 300,
                                                      "completion_tokens_details": {"reasoning_tokens": 300}}})
MIT_TEXT = _strom({"choices": [{"delta": {"reasoning_content": "kurz"}}]},
                  {"choices": [{"delta": {"content": "Hallo Mensch."}}]},
                  {"choices": [{"delta": {}, "finish_reason": "stop"}]},
                  {"choices": [], "usage": {"completion_tokens": 12,
                                            "completion_tokens_details": {"reasoning_tokens": 8}}})


def _editor(pfad):
    argumente = json.dumps({"path": pfad, "old_text": "a", "new_text": "b"})
    return _strom({"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"name": "editor",
                                                                                     "arguments": argumente[:20]}}]}}]},
                  {"choices": [{"delta": {"tool_calls": [{"index": 0, "function": {"arguments": argumente[20:]}}]}}]},
                  {"choices": [{"delta": {}, "finish_reason": "tool_calls"}]})


class _LmStudio(http.server.BaseHTTPRequestHandler):
    antworten: ClassVar[list] = []
    gesehen: ClassVar[list] = []

    def log_message(self, format, *args):
        pass

    def do_POST(self):
        laenge = int(self.headers.get("Content-Length") or 0)
        type(self).gesehen.append(json.loads(self.rfile.read(laenge)))
        rumpf = type(self).antworten.pop(0) if type(self).antworten else MIT_TEXT
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(rumpf)))
        self.end_headers()
        self.wfile.write(rumpf)


def _ziel(*antworten):
    klasse = type("LmStudio", (_LmStudio,), {"antworten": list(antworten), "gesehen": []})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), klasse)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, klasse


def _frage(port, text="Was steht an?", **zusatz):
    koerper = json.dumps({"model": "m", "stream": True, "max_tokens": 300,
                          "messages": [{"role": "user", "content": text}], **zusatz}).encode("utf-8")
    verbindung = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    verbindung.request("POST", "/v1/chat/completions", body=koerper, headers={"Content-Type": "application/json"})
    erg = verbindung.getresponse()
    erg.read()
    verbindung.close()
    return erg.status


def _gespraech(antworten, fragen, wurzel=None, schluessel=None, zusatz=None):
    ziel, klasse = _ziel(*antworten)
    vermittler = consultant.starte(f"http://127.0.0.1:{ziel.server_address[1]}", None, port=0, wurzel=wurzel,
                                   schluessel=schluessel, modell="qwen/probe" if schluessel else None)
    try:
        for text in fragen:
            assert _frage(vermittler.server_address[1], text, **(zusatz or {})) == 200
    finally:
        for server in (vermittler, ziel):
            server.shutdown()
            server.server_close()
    return klasse.gesehen


# --- (1) denkstufe ------------------------------------------------------------------------------------------------

def test_denkstufe_vorgabe_und_wahl():
    assert consultant.denkstufe({}) == "medium"
    assert consultant.denkstufe({"WERKBANK_BERATER_DENKSTUFE": "Low"}) == "low"
    assert consultant.denkstufe({"WERKBANK_BERATER_DENKSTUFE": "high"}) == "high"
    assert consultant.denkstufe({"WERKBANK_BERATER_DENKSTUFE": "aus"}) is None
    assert consultant.denkstufe({"WERKBANK_BERATER_DENKSTUFE": "maximal"}) == "medium"


# --- (2) der Vermittler setzt die Denkstufe -----------------------------------------------------------------------

def test_vermittler_setzt_medium_wo_keine_steht(monkeypatch):
    monkeypatch.delenv("WERKBANK_BERATER_DENKSTUFE", raising=False)
    gesehen = _gespraech([MIT_TEXT], ["eins"])
    assert gesehen[0]["reasoning_effort"] == "medium"


def test_eigene_denkstufe_bleibt(monkeypatch):
    monkeypatch.delenv("WERKBANK_BERATER_DENKSTUFE", raising=False)
    gesehen = _gespraech([MIT_TEXT], ["eins"], zusatz={"reasoning_effort": "high"})
    assert gesehen[0]["reasoning_effort"] == "high"


def test_zu_openrouter_keine_denkstufe(monkeypatch):
    monkeypatch.delenv("WERKBANK_BERATER_DENKSTUFE", raising=False)
    gesehen = _gespraech([MIT_TEXT], ["eins"], schluessel="sk-probe")
    assert "reasoning_effort" not in gesehen[0] and gesehen[0]["model"] == "qwen/probe"


# --- (3) leere Antwort an der Grenze --------------------------------------------------------------------------------

def test_leere_antwort_warnung_und_dann_low(monkeypatch, capsys):
    monkeypatch.delenv("WERKBANK_BERATER_DENKSTUFE", raising=False)
    gesehen = _gespraech([LEER_AN_DER_GRENZE, MIT_TEXT, MIT_TEXT], ["eins", "zwei", "drei"])
    assert [g["reasoning_effort"] for g in gesehen] == ["medium", "low", "medium"]
    fehler = capsys.readouterr().err
    assert fehler.count("WARNING [consultant] Antwort leer") == 1
    assert "max_tokens 300" in fehler and "/compact oder /newtask" in fehler and "Denkstufe low" in fehler
    assert fehler.count("INFO    [consultant] Antwort nach") == 3
    assert "300 Token, davon 300 Denken, Denkstufe medium" in fehler and "12 Token, davon 8 Denken" in fehler


def test_ohne_denkstufe_kein_low_nach_leer(monkeypatch, capsys):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    gesehen = _gespraech([LEER_AN_DER_GRENZE, MIT_TEXT], ["eins", "zwei"])
    assert all("reasoning_effort" not in g for g in gesehen)
    fehler = capsys.readouterr().err
    assert "Antwort leer" in fehler and "Denkstufe low" not in fehler


# --- (4) auswertung -------------------------------------------------------------------------------------------------

def test_auswertung_strom():
    lage = consultant.auswertung(MIT_TEXT)
    assert (lage["text"], lage["denken"], lage["grund"], lage["aus_token"], lage["denk_token"]) == \
           ("Hallo Mensch.", 4, "stop", 12, 8)
    assert not consultant.leer_an_der_grenze(lage)
    assert consultant.leer_an_der_grenze(consultant.auswertung(LEER_AN_DER_GRENZE))
    lage = consultant.auswertung(_editor("src/a.sh"))
    assert lage["aufrufe"] == [("editor", json.dumps({"path": "src/a.sh", "old_text": "a", "new_text": "b"}))]
    assert not consultant.leer_an_der_grenze(lage)


def test_auswertung_json_und_kaputt():
    koerper = json.dumps({"choices": [{"message": {"content": "", "reasoning": "xyz"}, "finish_reason": "length"}],
                          "usage": {"completion_tokens": 5}}).encode("utf-8")
    lage = consultant.auswertung(koerper)
    assert (lage["denken"], lage["grund"], lage["aus_token"]) == (3, "length", 5)
    assert consultant.leer_an_der_grenze(lage)
    assert consultant.auswertung(b"kein json")["grund"] is None


# --- (5) Schreiben in den Bau-Bereich ---------------------------------------------------------------------------------

def test_bau_bereich(tmp_path, monkeypatch):
    for name in ("TEAM_PRODUKTIVCODE", "TEAM_TEST_ORDNER", "TEAM_WEITERER_CODE"):
        monkeypatch.delenv(name, raising=False)
    wurzel = str(tmp_path)
    assert consultant.bau_bereich("src/werkzeug.sh", wurzel, {}) == ("src/werkzeug.sh", "den Produktivcode")
    assert consultant.bau_bereich(f"{wurzel}/tests/test_a.py", wurzel, {}) == ("tests/test_a.py", "die Tests")
    assert consultant.bau_bereich("./team/lib.sh", wurzel, {}) == ("team/lib.sh", "team/")
    assert consultant.bau_bereich("TEAM.md", wurzel, {}) == ("TEAM.md", "TEAM.md")
    assert consultant.bau_bereich("notizen/bau/x.md", wurzel, {}) == ("notizen/bau/x.md", "den Notizordner")
    assert consultant.bau_bereich("plans/k1/auftrag.md", wurzel, {}) is None
    assert consultant.bau_bereich("/tmp/kopie/src/werkzeug.sh", wurzel, {}) is None
    assert consultant.bau_bereich("../anders/src/a.sh", wurzel, {}) is None
    monkeypatch.setenv("TEAM_PRODUKTIVCODE", "lib")
    assert consultant.bau_bereich("lib/a.sh", wurzel, {}) == ("lib/a.sh", "den Produktivcode")
    assert consultant.bau_bereich("src/a.sh", wurzel, {}) is None


def test_vermittler_meldet_schreiben_und_gibt_einmal_den_hinweis(tmp_path, monkeypatch, capsys):
    for name in ("TEAM_PRODUKTIVCODE", "TEAM_TEST_ORDNER", "TEAM_WEITERER_CODE", "WERKBANK_NOTIZEN"):
        monkeypatch.delenv(name, raising=False)
    gesehen = _gespraech([_editor(f"{tmp_path}/src/werkzeug.sh"), MIT_TEXT, MIT_TEXT], ["eins", "zwei", "drei"],
                         wurzel=str(tmp_path))
    letzte = [g["messages"][-1]["content"] for g in gesehen]
    assert letzte[0] == "eins" and letzte[2] == "drei"
    assert letzte[1].startswith("zwei\n\n[Hinweis des Kits] Dein Aufruf editor schreibt in src/werkzeug.sh.")
    assert "änderst du den Produktivcode nie" in letzte[1] and "git restore" in letzte[1]
    fehler = capsys.readouterr().err
    assert fehler.count("WARNING [consultant] Der Berater schreibt in src/werkzeug.sh") == 1
    assert "Kit-BL-431" in fehler


def test_wegwerf_kopie_und_plan_bleiben_still(tmp_path, monkeypatch, capsys):
    for name in ("TEAM_PRODUKTIVCODE", "TEAM_TEST_ORDNER", "TEAM_WEITERER_CODE", "WERKBANK_NOTIZEN"):
        monkeypatch.delenv(name, raising=False)
    gesehen = _gespraech([_editor("/tmp/k1/src/werkzeug.sh"), _editor("plans/k1/auftrag.md"), MIT_TEXT],
                         ["eins", "zwei", "drei"], wurzel=str(tmp_path))
    assert [g["messages"][-1]["content"] for g in gesehen] == ["eins", "zwei", "drei"]
    assert "Der Berater schreibt" not in capsys.readouterr().err


def test_hinweis_an_eine_liste():
    nachricht = {"role": "tool", "content": [{"type": "text", "text": "ok"}]}
    consultant._anhaengen(nachricht, "Hinweis")
    assert nachricht["content"][-1] == {"type": "text", "text": "Hinweis"}


# --- (6) stand nach einem Update ----------------------------------------------------------------------------------

def _git(wurzel, *args, zeit=None):
    umgebung = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin"}
    if zeit:
        umgebung.update(GIT_AUTHOR_DATE=zeit, GIT_COMMITTER_DATE=zeit)
    subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True, env=umgebung)


def _projekt(tmp_path, update_zeit):
    _git(tmp_path, "init", "-q")
    (tmp_path / "team").mkdir()
    (tmp_path / "team" / ".kit-stand").write_text("alt\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "chore: T.E.A.M. installiert", zeit="2026-12-11T18:00:00+01:00")
    (tmp_path / "team" / ".kit-stand").write_text("neu\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "chore: T.E.A.M. aktualisiert", zeit=update_zeit)
    return tmp_path


HALT = {"zeit": "2026-12-12T10:09:57+01:00", "art": "bau", "ergebnis": "fehler", "exit": 6}


def test_update_nach_halt(tmp_path):
    wurzel = _projekt(tmp_path, "2026-12-12T13:10:46+01:00")
    zeile = stand.update_nach_halt(wurzel, HALT)
    assert zeile.endswith("12.12. 13:10 chore: T.E.A.M. aktualisiert")
    assert stand.update_nach_halt(wurzel, {**HALT, "ergebnis": "ok"}) == ""
    assert stand.update_nach_halt(wurzel, {**HALT, "zeit": "kaputt"}) == ""
    assert stand.update_nach_halt(wurzel, None) == ""


def test_kein_update_nach_halt(tmp_path):
    wurzel = _projekt(tmp_path, "2026-12-12T09:00:00+01:00")
    assert stand.update_nach_halt(wurzel, HALT) == ""


def test_naechster_schritt_nennt_den_neustart():
    da = {"auftrag": True, "plan": True, "sequenz": True, "fragen": False, "doc": False}
    schritt = stand.naechster_schritt("plans/k.md", da, 5, 6, [], False, 1, "6", "b4d94fc 12.12. 13:10 chore: x")
    assert "gebaut sind 5 von 6 Stufen" in schritt
    assert "Weiter ab Stufe 6 nur mit Schritt 2 der Sequenz: Schritt 1 setzt .ralph-state auf 1." in schritt
    assert "danach kam das Update (b4d94fc 12.12. 13:10 chore: x): erst neu starten" in schritt
    # wie bisher ohne die neuen Angaben (Feldtests rufen mit sieben Argumenten)
    assert stand.naechster_schritt("plans/k.md", da, 0, 6, [], False, 1) == (
        "Schritt 3: Die Sequenz fährt der Mensch (plans/k/sequenz.md); gebaut sind 0 von 6 Stufen.")


def test_stand_druckt_das_update(tmp_path, monkeypatch, capsys):
    wurzel = _projekt(tmp_path, "2026-12-12T13:10:46+01:00")
    notizen = Path(wurzel) / "notizen"
    notizen.mkdir()
    (notizen / "protokoll.jsonl").write_text(json.dumps(HALT) + "\n", encoding="utf-8")
    plan = Path(wurzel) / "plans" / "team-kaskade-1-probe.md"
    plan.parent.mkdir()
    plan.write_text("# Kaskade 1 — Probe\n\n## Stufe 1 — a\n", encoding="utf-8")
    (Path(wurzel) / ".ralph-plan").write_text("plans/team-kaskade-1-probe.md\n", encoding="utf-8")
    monkeypatch.chdir(wurzel)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
    assert stand.stand(wurzel) == 0
    aus = capsys.readouterr().out
    assert "Nach diesem Halt kam ein Update des Kits:" in aus and "Der Halt lief mit dem alten Kit." in aus
