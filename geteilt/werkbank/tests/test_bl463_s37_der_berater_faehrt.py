"""Welle S37 (Kit-BL-463): Der Berater fährt auf Freigabe. Der Owner, 2026-12-14: „Ich möchte jetzt eine Option über
die Hook oder wie auch immer, in der der Consultant die Option bei meiner Freigabe erhält, im Terminal die Befehle
selbständig auszuführen, das Terminalerlebnis für den Nutzer soll wie vorher gleich bleiben!“ und „Außerdem soll er
den Verlauf abklopfen und am Ende jeweils den Exit Code auswerten, verarbeiten, weiterverfahren, jeweils mit
Haltepunkt oder auch ganz ohne, bis die Kaskade jeweils durch ist.“ Am 2026-12-15, während Kaskade 6 lief: „du darfst
nun das Feature mit der Automatik entwickeln.“

Cline 4.1.28 lässt einen Befehl des Beraters höchstens 30 Sekunden laufen und handelt nur auf eine Nachricht des
Menschen. Darum fährt der Vermittler den Lauf: Er gibt die Sperre ab, fährt die Zeile von stand im Vordergrund seines
Terminals, nimmt Sperre und Modell wieder und hält bis dahin die nächste Anfrage des Beraters an, mit einem Kommentar
im Strom als Lebenszeichen; sie geht dann mit einem Hinweis des Kits weiter.

Geprüft: die Freigabe (nur A, B oder ja auf die Frage aus stand; B gilt einen Lauf, A bis zum Ende der Kaskade, Strg+C
beendet sie), die Zeilen des Closeouts in stand, die Frage vor jeder Zeile, der Halter der Sitzung, die Anfrage, die
während des Laufs wartet, Strg+C, das nur den Lauf anhält, und werkbank.py fahren. LM Studio ist eine Attrappe, kein
Test nutzt Port 1235 oder die Sperre der Maschine (conftest: WERKBANK_SPERRE).
"""
import http.client
import http.server
import json
import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

import aushaertung
import consultant
import lmsteuerung
import stand
import werkbank
from modellwahl import MODELL_GROSS

WURZEL = Path(__file__).resolve().parents[3]
WERKBANK = Path(__file__).resolve().parent.parent
PLAN = "plans/team-kaskade-7-probe.md"
STAMM = PLAN[:-3]
FRAGEN = "plans/kaskade-7-abschluss-fragen.md"
STROM = b'data: {"choices": [{"index": 0, "delta": {"content": "Weiter."}}]}\n\ndata: [DONE]\n\n'


# --- die Freigabe -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text, art", [
    ("A", "A"), ("a.", "A"), ("ja", "A"), ("Ja!", "A"), ("Ja, A", "A"), ("A bitte", "A"), ("„A“", "A"),
    ("A: ja, und die Kaskade weiter bis zum Ende", "A"), ("B", "B"), ("b", "B"), ("ja, B", "B"), ("B, bitte", "B"),
    ("B) ja, nur diesen Lauf", "B"), ("A. ja, und die Kaskade weiter", "A"),
    ("A – ja, und die Kaskade weiter", "A"), ("B — ja, nur diesen Lauf", "B"), ("A-Team", None), ("C", None),
    ("nein", None), ("Weiter mit K7.", None), ("Weiter.", None),
    ("ja aber erst committen", None), ("Aber: nein", None), ("", None), (None, None), ("A und B", None),
])
def test_freigabe_zaehlt_nur_eine_kurze_antwort(text, art):
    assert consultant.freigabe(text) == art


def _werkzeug(nr, name, argumente="{}"):
    return {"id": nr, "type": "function", "function": {"name": name, "arguments": argumente}}


def test_letzte_eingabe_ueberspringt_werkzeuge_umgebung_und_wiederaufnahme():
    nachrichten = [
        {"role": "system", "content": "Du bist der Berater."},
        {"role": "user", "content": [{"type": "text", "text": "A"},
                                     {"type": "text", "text": "<environment_details>x</environment_details>"}]},
        {"role": "assistant", "content": "", "tool_calls": [_werkzeug("r1", "run_commands")]},
        {"role": "tool", "tool_call_id": "r1", "content": '[{"query": "stand", "result": "A", "success": true}]'},
        {"role": "user", "content": "<environment_details>nur Umgebung</environment_details>"},
        {"role": "user", "content": "[TASK RESUMPTION] Please continue where you left off."},
        {"role": "user", "content": "<hook_context source=\"TaskStart\">B</hook_context>"},
    ]
    assert consultant.letzte_eingabe(nachrichten) == (1, "A")
    frage = [{"role": "assistant", "content": "", "tool_calls": [_werkzeug("q1", "ask_question")]},
             {"role": "tool", "tool_call_id": "q1", "content": '{"answer": "B) ja, nur diesen Lauf"}'}]
    assert consultant.letzte_eingabe(nachrichten + frage) == (8, "B) ja, nur diesen Lauf")
    assert consultant.letzte_eingabe(nachrichten[:1]) is None and consultant.letzte_eingabe("kaputt") is None
    verdichtung = {"role": "user", "content": consultant.VERDICHTUNG + " please."}
    assert consultant.letzte_eingabe(nachrichten + [verdichtung]) == (1, "A")


def test_die_eingabe_im_rahmen_von_cline():
    """Cline 4.1.28 schickt jede Nachricht als <user_input mode="act">…</user_input>, nach einem Wechsel des Modus mit
    <mode_notice> davor; nach ask_question folgt eine Nachricht nur mit <hook_context>. Im Feld (Kaskade 8) kam so
    jedes „A“ an: Ohne das Abnehmen des Rahmens hätte fahren nie eine Freigabe gesehen."""
    nachrichten = [{"role": "user", "content": [{"type": "text", "text": _cline("1. A\n2. A")}]},
                   {"role": "user", "content": '<mode_notice>The user switched from plan mode to act mode before '
                                               'sending this message.</mode_notice><user_input mode="act">ja'
                                               '</user_input>'}]
    assert consultant.letzte_eingabe(nachrichten) == (1, "ja")
    assert consultant.freigabe(consultant.letzte_eingabe(nachrichten)[1]) == "A"
    assert consultant.letzte_eingabe(nachrichten[:1]) == (0, "1. A\n2. A")
    frage = [{"role": "assistant", "content": "", "tool_calls": [_werkzeug("q1", "ask_question")]},
             {"role": "tool", "tool_call_id": "q1", "content": "B"},
             {"role": "user", "content": '<hook_context source="ToolSuccess" tool_name="ask__question" '
                                         'tool_call_id="q1">\nThe user has answered the question.\n</hook_context>'}]
    assert consultant.letzte_eingabe(nachrichten + frage) == (3, "B")
    assert consultant.letzte_eingabe([{"role": "user", "content": _cline("")}]) is None


# --- stand: die Zeilen des Closeouts und die Frage --------------------------------------------------------------------

def test_die_zeilen_des_closeouts():
    da = {"auftrag": True, "plan": True, "sequenz": True, "skript": True, "fragen": False, "doc": False}
    abschluss_zeile = 'env -u OPENROUTER_API_KEY ./architekt.sh abschluss ' + PLAN + '; echo "Exit $?"'
    assert aushaertung.befehl_abschluss(PLAN, "bash") == abschluss_zeile
    assert aushaertung.befehl_abschluss(PLAN, "pwsh").startswith(aushaertung.OHNE_SCHLUESSEL_PWSH)
    buchen = ('./team-status.sh --rollen-abschluss 7 produkt && git add .budget-ledger && '
              'git commit -m "chore(budget): Kosten Kaskade 7 gebucht"; echo "Exit $?"')
    assert aushaertung.befehl_buchen(7, "produkt", "bash") == buchen
    assert aushaertung.befehl_buchen(7, "<domaene>", "bash") == "", "ohne Domäne keine Zeile"
    assert aushaertung.ohne_ende(abschluss_zeile) == f"env -u OPENROUTER_API_KEY ./architekt.sh abschluss {PLAN}"
    assert aushaertung.ohne_ende(aushaertung.befehl(PLAN, "pwsh")).endswith("sequenz.ps1")
    assert aushaertung.ohne_ende("ls") == "ls"
    schluss = stand.befehl_schluss
    assert schluss(PLAN, da, 2, 4, [], False, 7, "produkt") == "", "noch nicht alle Stufen gebaut"
    assert schluss(PLAN, da, 4, 4, [], False, 7, "produkt") == aushaertung.befehl_abschluss(PLAN)
    da["fragen"] = True
    assert schluss(PLAN, da, 4, 4, [3, 4], False, 7, "produkt") == "", "Antworten offen: der Berater schreibt"
    assert schluss(PLAN, da, 4, 4, [], True, 7, "produkt") == "", "die Kit-Zeile offen"
    assert schluss(PLAN, da, 4, 4, [], False, 7, "produkt") == aushaertung.befehl_abschluss(PLAN)
    da["doc"] = True
    assert schluss(PLAN, da, 4, 4, [], False, 7, "produkt") == aushaertung.befehl_buchen(7, "produkt")
    assert schluss(PLAN, da, 4, 4, [], False, 7, "produkt", gebucht=True) == "", "gebucht: nur der Commit"
    assert stand.naechster_befehl(PLAN, da, 4, 4) == "", "die Zeilen bis S36 bleiben, wie sie waren"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, inhalt):
    p = Path(repo) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(inhalt, encoding="utf-8")
    return p


def _kaskade_7(repo, skript=None):
    """Auftrag, Plan mit zwei Stufen, Sequenz und Skript committet, keine Stufe gebaut: Schritt 3. Mit skript steht
    dieser Text im Skript der Sequenz statt dem, den aushaertung schreibt."""
    kopf = ("# Kaskade 7 — Probe\n\n**Plan:** Kaskade 7 — Probe\n**Typ:** Bau\n**Stufen:** 1–2\n**Auftrag:** Probe\n"
            "**Vorbild:** keins\nRALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=0\n\n---\n\n## Stufe 1 — a\n\n## Stufe 2 — b\n")
    for name, inhalt in ((f"{STAMM}/auftrag.md", "## Entscheide\n\n- 1: A\n"), (PLAN, kopf),
                         (f"{STAMM}/sequenz.md", "# Sequenz\n")):
        _schreibe(repo, name, inhalt)
    if skript is None:
        aushaertung.skript_schreiben(repo, PLAN, "Fokus")
    else:
        _schreibe(repo, f"{STAMM}/{aushaertung.skriptname()}", skript)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "docs(plan): Kaskade 7")


def test_stand_fragt_vor_der_zeile_und_nennt_sie_zuletzt(git_repo, monkeypatch, capsys):
    _kaskade_7(git_repo)
    monkeypatch.chdir(git_repo)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert aus.endswith(f"\n{stand.SELBST}\nBefehl für den Menschen, wörtlich: {aushaertung.befehl(PLAN)}\n"), aus
    assert stand.FRAGE_BLOCK in stand.SELBST and "werkbank.py fahren, allein in einem Aufruf" in stand.SELBST
    lage = stand.lage_aus_text(aus)
    assert (lage["kaskade"], lage["plan"], lage["zeile"]) == (7, PLAN, aushaertung.befehl(PLAN)), lage
    assert lage["schritt"].startswith("Schritt 3: Die Sequenz fährt der Mensch mit einem Befehl"), lage
    assert stand.lage_aus_text("Kein aktiver Plan einer Kaskade in .ralph-plan (fehlt).\n") == {
        "kaskade": None, "plan": "", "schritt": "", "zeile": ""}


def test_fuer_fahren_rechnet_stand_keine_beweise_in_kopien(git_repo, monkeypatch, capsys):
    _kaskade_7(git_repo)
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n\n### HM-8 — x\n\n- **Status**: an Mensch eskaliert\n")
    monkeypatch.chdir(git_repo)
    gerufen = []
    monkeypatch.setattr(stand.doppel, "beweis", lambda wurzel, hm: gerufen.append(hm))
    assert stand.stand(git_repo) == 0 and gerufen == ["HM-8"]
    monkeypatch.setenv(stand.OHNE_BEWEIS, "1")
    assert stand.stand(git_repo) == 0 and gerufen == ["HM-8"], "mit dem Schalter kein zweiter Beweis"
    aus = capsys.readouterr().out
    assert "Offen im Beutebuch: HM-8 (an Mensch eskaliert)\n" in aus, aus
    assert aus.endswith(f"Befehl für den Menschen, wörtlich: {aushaertung.befehl(PLAN)}\n"), aus


def test_der_fahrer_liest_stand_als_prozess(git_repo):
    _kaskade_7(git_repo)
    lage = consultant.Fahrer(git_repo, WERKBANK / "werkbank.py").lage()
    assert (lage["kaskade"], lage["plan"], lage["zeile"]) == (7, PLAN, aushaertung.befehl(PLAN)), lage["text"]
    assert stand.SELBST in lage["text"]


# --- der Fahrer nimmt an oder lehnt ab -----------------------------------------------------------------------------

def _lage(zeile, kaskade=7, schritt="Schritt 3: …"):
    return {"kaskade": kaskade, "plan": PLAN, "schritt": schritt, "zeile": zeile, "text": ""}


def _fahrer(repo, monkeypatch, zeile, kaskade=7):
    fahrer = consultant.Fahrer(repo)
    monkeypatch.setattr(fahrer, "lage", lambda: _lage(zeile, kaskade))
    return fahrer


def _cline(text):
    """Eine Nachricht des Menschen, wie Cline 4.1.28 sie schickt (im Feld gesehen am 2026-12-15)."""
    return f'<user_input mode="act">{text}</user_input>'


def _mensch(text):
    return [{"role": "system", "content": "s"}, {"role": "user", "content": _cline("Weiter mit K7.")},
            {"role": "assistant", "content": stand.FRAGE}, {"role": "user", "content": _cline(text)}]


@pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
def test_ohne_freigabe_kein_lauf(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch, aushaertung.befehl(PLAN))
    assert fahrer.annehmen() == (False, consultant.OHNE_FREIGABE), "ohne Eingabe"
    for text in ("C", "Weiter mit K7.", "Was meinst du?"):
        fahrer.eingabe_merken(_mensch(text))
        assert fahrer.annehmen() == (False, consultant.OHNE_FREIGABE), text
    assert not fahrer.belegt() and fahrer.auftrag is None


@pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
def test_b_gilt_einen_lauf_a_die_kaskade(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch, aushaertung.befehl(PLAN))
    fahrer.eingabe_merken(_mensch("B"))
    ok, text = fahrer.annehmen()
    assert ok and "Freigabe B, für diesen einen Lauf" in text and aushaertung.befehl(PLAN) in text, text
    assert fahrer.belegt() and fahrer.auftrag["zeile"] == aushaertung.befehl(PLAN)
    assert fahrer.annehmen()[1].startswith("Es läuft schon ein Lauf"), "einer zur Zeit"
    fahrer.laeuft, fahrer.auftrag = False, None
    ok, text = fahrer.annehmen()
    assert not ok and text.startswith("Die Freigabe B galt für einen Lauf"), text
    fahrer.eingabe_merken(_mensch("ja"))
    for _ in range(2):  # A gilt weiter, solange es dieselbe Kaskade ist
        ok, text = fahrer.annehmen()
        assert ok and "Freigabe A, bis Kaskade 7 durch ist" in text, text
        fahrer.laeuft, fahrer.auftrag = False, None
    monkeypatch.setattr(fahrer, "lage", lambda: _lage(aushaertung.befehl_plan("plans/team-kaskade-8-x.md"), 8))
    ok, text = fahrer.annehmen()
    assert not ok and text.startswith("Die Freigabe A galt für Kaskade 7; das ist Kaskade 8."), text


@pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
def test_ohne_zeile_und_mit_offenem_baum_kein_lauf(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch, "")
    fahrer.eingabe_merken(_mensch("A"))
    ok, text = fahrer.annehmen()
    assert not ok and text.startswith("stand nennt keinen Befehl für einen Lauf") and "Schritt 3: …" in text, text
    fahrer = _fahrer(git_repo, monkeypatch, aushaertung.befehl(PLAN))
    fahrer.eingabe_merken(_mensch("A"))
    _schreibe(git_repo, "plans/kit-meldungen/2026-12-15-x.md", "# Meldung\n")
    _schreibe(git_repo, ".budget-ledger", "| x |\n")
    ok, text = fahrer.annehmen()
    assert not ok and "Im Baum liegt noch etwas offen: " in text and "plans/kit-meldungen/2026-12-15-x.md" in text
    assert ".budget-ledger" in text and "die Freigabe gilt weiter" in text, text
    # der Abschluss schreibt Fragen und Ledger selbst: die dürfen offen sein, sonst nichts
    (git_repo / "plans" / "kit-meldungen" / "2026-12-15-x.md").unlink()
    _schreibe(git_repo, FRAGEN, "# Fragen\n")
    fahrer = _fahrer(git_repo, monkeypatch, aushaertung.befehl_abschluss(PLAN))
    fahrer.eingabe_merken(_mensch("A"))
    assert fahrer.annehmen()[0] is True
    fahrer = _fahrer(git_repo, monkeypatch, aushaertung.befehl_buchen(7, "produkt"))
    fahrer.eingabe_merken(_mensch("A"))
    ok, text = fahrer.annehmen()
    assert not ok and FRAGEN in text and ".budget-ledger" not in text.split("offen: ")[1].split(". Erst")[0], text


# --- der Halter: die Sperre geht für den Lauf und kommt wieder ------------------------------------------------------

class _Sitzung:
    alle = []
    belegt = 0

    def __init__(self, url=None, **_):
        self.url, self.modelle, self.abbruch_gerufen, self.offen, self.ende = url, [], False, False, None

    def __enter__(self):
        if _Sitzung.belegt:
            _Sitzung.belegt -= 1
            raise lmsteuerung.LmStudioFehler("belegt")
        self.offen = True
        _Sitzung.alle.append(self)
        return self

    def __exit__(self, art, *_):
        self.offen, self.ende = False, art
        return False

    def modell(self, schluessel):
        self.modelle.append(schluessel)
        return 0.0

    def abbruch(self):
        self.abbruch_gerufen = True


@pytest.fixture
def sitzung(monkeypatch):
    _Sitzung.alle, _Sitzung.belegt = [], 0
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(consultant.time, "sleep", lambda s: None)
    return _Sitzung


def test_der_halter_gibt_die_sperre_ab_und_nimmt_sie_wieder(sitzung):
    with consultant._Halter("http://x", MODELL_GROSS) as halter:
        erste = sitzung.alle[0]
        assert erste.offen and erste.modelle == [MODELL_GROSS]
        halter.frei()
        assert not erste.offen and not erste.abbruch_gerufen, "frei ist kein Abbruch: das Modell bleibt geladen"
        sitzung.belegt = 2  # die Sperre ist nach dem Lauf noch zweimal belegt
        halter.wieder(60)
        zweite = sitzung.alle[1]
        assert zweite.offen and zweite.modelle == [MODELL_GROSS] and len(sitzung.alle) == 2
        halter.abbruch()
    assert zweite.abbruch_gerufen and not zweite.offen and not erste.abbruch_gerufen
    sitzung.belegt = 1
    halter = consultant._Halter("http://x", MODELL_GROSS)
    with pytest.raises(lmsteuerung.LmStudioFehler):
        halter.wieder(0)


# --- der Vermittler hält die Anfrage an, bis der Lauf endet ----------------------------------------------------------

class _LmStudio(http.server.BaseHTTPRequestHandler):
    gesehen = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        koerper = self.rfile.read(int(self.headers["Content-Length"]))
        self.gesehen.append(json.loads(koerper))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(STROM)))
        self.end_headers()
        self.wfile.write(STROM)


@pytest.fixture
def lm_studio():
    _LmStudio.gesehen = []
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _LmStudio)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


class _Halter:
    def __init__(self):
        self.schritte = []

    def frei(self):
        self.schritte.append("frei")

    def wieder(self, frist_s=0):
        self.schritte.append(("wieder", frist_s))


def _anfrage(port, nachrichten, ergebnis):
    verbindung = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    koerper = json.dumps({"model": "x", "stream": True, "messages": nachrichten}).encode("utf-8")
    verbindung.request("POST", "/v1/chat/completions", body=koerper, headers={"Content-Type": "application/json"})
    antwort = verbindung.getresponse()
    ergebnis.append((antwort.status, antwort.read()))
    verbindung.close()


@pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
def test_die_anfrage_wartet_bis_der_lauf_endet(git_repo, lm_studio, monkeypatch, capfd):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    monkeypatch.setattr(consultant, "LEBENSZEICHEN_S", 0.1)
    zeile = 'echo "ein Lauf"; exit 3' + aushaertung.ENDE["bash"]
    fahrer = _fahrer(git_repo, monkeypatch, zeile)
    server = consultant.starte(lm_studio, None, port=0, wurzel=git_repo)
    try:
        pfad = consultant._fahrer_anbinden(server, fahrer, git_repo)
        assert pfad == consultant.fahren_datei() and pfad.parent == Path(os.environ["WERKBANK_SPERRE"]).parent
        assert oct(pfad.stat().st_mode & 0o777) == "0o600"
        port = server.server_address[1]
        erst = []
        _anfrage(port, _mensch("A"), erst)  # die Freigabe kommt mit der Anfrage, die nach ihr fragt
        assert erst == [(200, STROM)] and len(_LmStudio.gesehen) == 1
        monkeypatch.chdir(git_repo)
        code, text = consultant.fahren_rufen(git_repo)
        assert code == 0 and text.startswith("Der Lauf startet jetzt im Terminal des Beraters (Freigabe A"), text
        assert consultant.fahren_rufen(git_repo)[0] == 3, "einer zur Zeit"
        assert consultant.freigabe_gilt(git_repo, 7), "stand fragt auf demselben Weg (Kit-BL-714)"
        assert not consultant.freigabe_gilt(git_repo, 8) and len(_LmStudio.gesehen) == 1
        nachrichten = _mensch("A") + [{"role": "assistant", "content": "", "tool_calls": [
            _werkzeug("f1", "run_commands")]}, {"role": "tool", "tool_call_id": "f1", "content": text}]
        danach = []
        faden = threading.Thread(target=_anfrage, args=(port, nachrichten, danach))
        faden.start()
        time.sleep(0.6)
        assert len(_LmStudio.gesehen) == 1 and not danach, "sie wartet, solange der Lauf läuft"
        halter = _Halter()
        assert fahrer.ein_lauf(halter, fahrer.naechster()) == 3
        faden.join(10)
        assert halter.schritte == ["frei", ("wieder", consultant.WIEDER_S)]
    finally:
        fahrer.beenden()
        server.shutdown()
        server.server_close()
    status, koerper = danach[0]
    assert status == 200 and koerper.startswith(consultant.LEBENSZEICHEN) and koerper.endswith(STROM), koerper
    letzte = _LmStudio.gesehen[1]["messages"][-1]["content"]
    assert letzte.startswith(text) and "[Hinweis des Kits] Der Lauf ist zu Ende (Kit-BL-463): " in letzte, letzte
    assert 'echo "ein Lauf"; exit 3 endete nach 0 s mit Exit 3.' in letzte, letzte
    assert "Exit 3 heißt: die Startprüfung hielt an" in letzte and "stand sagt jetzt: Schritt 3" in letzte, letzte
    assert "Das ist ein Halt, kein normaler Gang. Die Freigabe A gilt weiter, bis Kaskade" in letzte, "S40, S72"
    assert "\nein Lauf\nExit 3\n" in "\n" + capfd.readouterr().out, "im Terminal wie von Hand"


@pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
def test_nach_dem_lauf_ohne_lm_studio_ein_fehler_im_strom(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch, "true" + aushaertung.ENDE["bash"])
    server = consultant.starte("http://127.0.0.1:9", None, port=0)
    try:
        server.RequestHandlerClass.fahrer = fahrer
        fahrer.eingabe_merken(_mensch("B"))
        assert fahrer.annehmen()[0]
        danach = []
        faden = threading.Thread(target=_anfrage, args=(server.server_address[1], _mensch("B"), danach))
        faden.start()
        time.sleep(0.3)
        fahrer.ein_lauf(_Halter(), fahrer.naechster())
        faden.join(10)
    finally:
        fahrer.beenden()
        server.shutdown()
        server.server_close()
    status, koerper = danach[0]
    assert status == 200 and b'data: {"error": {"message": "LM Studio nicht erreichbar"' in koerper, koerper


def test_der_hinweis_nach_b_und_nach_strg_c():
    auftrag = {"zeile": "x", "freigabe": "B", "kaskade": 7, "eingabe": (3, "B")}
    eintraege = [{"art": "bau", "quelle": f"{PLAN}#stufe-{n}", "ergebnis": "ok", "exit": 0, "sekunden": 30}
                 for n in range(1, 11)]
    text = consultant.Fahrer.hinweis(auftrag, "bash x", 0, 754, False, eintraege, _lage("", schritt="Schritt 4: …"))
    assert "bash x endete nach 12 min 34 s mit Exit 0." in text and "Protokoll des Laufs (dazu 2 davor): " in text
    assert "bau stufe-3: ok, 30 s" in text and "stufe-2:" not in text, "die letzten acht"
    assert "stand sagt jetzt: Schritt 4: …" in text and text.endswith("frag vor dem nächsten wieder mit der Frage aus "
                                                                      "stand."), text
    text = consultant.Fahrer.hinweis(dict(auftrag, freigabe="A"), "bash x", 130, 5, True, [], _lage(""))
    assert "mit Exit 130, der Mensch hat ihn mit Strg+C angehalten." in text and "nichts Neues" in text
    assert "Damit ist die Freigabe zu Ende" in text and "gilt weiter" not in text, text


STRG_C = r'''
import json, sys, threading
sys.path.insert(0, sys.argv[1])
import consultant

class Halter:
    def frei(self): pass
    def wieder(self, frist_s=0): print("WIEDER", flush=True)

fahrer = consultant.Fahrer(sys.argv[2])
fahrer.lage = lambda: {"kaskade": 7, "plan": "p.md", "schritt": "", "zeile": "", "text": ""}
eingabe = (3, "A")
code = fahrer.ein_lauf(Halter(), {"zeile": 'echo LAEUFT; sleep 20; echo "Exit $?"', "freigabe": "A", "kaskade": 7,
                                  "eingabe": eingabe})
print("CODE", code, "ZU_ENDE", eingabe in fahrer.zu_ende, flush=True)
print("HINWEIS", "angehalten" in fahrer.hinweise_abholen()[0], flush=True)
'''


@pytest.mark.skipif(sys.platform == "win32", reason="Strg+C an eine Prozessgruppe gibt es nur unter POSIX")
def test_strg_c_haelt_nur_den_lauf_an(tmp_path):
    skript = tmp_path / "strg_c.py"
    skript.write_text(STRG_C, encoding="utf-8")
    prozess = subprocess.Popen([sys.executable, str(skript), str(WERKBANK), str(tmp_path)], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                               start_new_session=True)
    try:
        zeilen = []
        for zeile in prozess.stdout:
            zeilen.append(zeile)
            if zeile.strip() == "LAEUFT":
                time.sleep(0.3)
                os.killpg(prozess.pid, signal.SIGINT)  # wie Strg+C im Terminal: an Vermittler und Lauf
        prozess.wait(20)
    finally:
        if prozess.poll() is None:
            os.killpg(prozess.pid, signal.SIGKILL)
    aus = "".join(zeilen)
    assert "Exit 130\n" in aus and "WIEDER\n" in aus, aus
    assert "CODE 130 ZU_ENDE True\n" in aus and "HINWEIS True\n" in aus, aus
    assert "Traceback" not in aus and prozess.returncode == 0, aus


# --- der ganze Weg: der Vermittler als Prozess, die echte Sperre, lms als Attrappe ------------------------------------

TREIBER = r'''
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import consultant
consultant.PORT = 0
consultant.CLINE = Path(sys.argv[2]).parent / "cline-fehlt" / "globalState.json"
code, meldung = consultant.lauf(Path(sys.argv[2]))
print("ENDE", code, meldung, flush=True)
'''

SEQUENZ = """#!/usr/bin/env bash
echo "BAU laeuft"
python3 - <<'PY'
import fcntl, os
datei = open(os.environ["WERKBANK_SPERRE"], "a+b")
fcntl.flock(datei.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
print("SPERRE FREI")
PY
python3 "$WERKBANK_LMS" ps --json
exit 0
"""


class _MitModellen(_LmStudio):
    def do_GET(self):
        daten = json.dumps({"data": [{"id": MODELL_GROSS}]}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


@pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
def test_der_ganze_weg_mit_dem_vermittler_als_prozess(git_repo, tmp_path):
    _kaskade_7(git_repo, skript=SEQUENZ)
    _LmStudio.gesehen = []
    lm = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _MitModellen)
    threading.Thread(target=lm.serve_forever, daemon=True).start()
    umgebung = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    umgebung.update(WERKBANK_URL=f"http://127.0.0.1:{lm.server_address[1]}", WERKBANK_BERATER_DENKSTUFE="aus",
                    WERKBANK_LMS=str(WERKBANK / "tests" / "attrappe_lms.py"),
                    ATTRAPPE_LMS_ZUSTAND=str(tmp_path / "lms.json"))
    treiber = tmp_path / "treiber.py"
    treiber.write_text(TREIBER, encoding="utf-8")
    prozess = subprocess.Popen([sys.executable, str(treiber), str(WERKBANK), str(git_repo)], cwd=git_repo,
                               env=umgebung, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                               encoding="utf-8", errors="replace", start_new_session=True)
    try:
        ende = time.monotonic() + 30
        while not consultant.fahren_datei().is_file() and prozess.poll() is None and time.monotonic() < ende:
            time.sleep(0.1)
        port = json.loads(consultant.fahren_datei().read_text(encoding="utf-8"))["port"]
        erst = []
        _anfrage(port, _mensch("A"), erst)
        assert erst and erst[0][0] == 200
        r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "fahren"], cwd=git_repo, env=umgebung,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        assert r.returncode == 0 and "Der Lauf startet jetzt im Terminal des Beraters (Freigabe A" in r.stdout, r
        nachrichten = _mensch("A") + [{"role": "assistant", "content": "", "tool_calls": [
            _werkzeug("f1", "run_commands")]}, {"role": "tool", "tool_call_id": "f1", "content": r.stdout}]
        danach = []
        _anfrage(port, nachrichten, danach)
        assert danach and danach[0][0] == 200 and danach[0][1].endswith(STROM), danach
        os.killpg(prozess.pid, signal.SIGINT)
        aus = prozess.communicate(timeout=60)[0]
    finally:
        if prozess.poll() is None:
            os.killpg(prozess.pid, signal.SIGKILL)
        lm.shutdown()
        lm.server_close()
    assert "BAU laeuft\nSPERRE FREI\n" in aus and MODELL_GROSS in aus.split("SPERRE FREI")[1], aus
    assert "\nExit 0\n" in aus and "ENDE 0 consultant beendet" in aus and "Traceback" not in aus, aus
    letzte = _LmStudio.gesehen[-1]["messages"][-1]["content"]
    assert "[Hinweis des Kits] Der Lauf ist zu Ende (Kit-BL-463): env -u OPENROUTER_API_KEY bash " in letzte, letzte
    assert "Die Freigabe A gilt weiter, bis Kaskade 7 durch ist" in letzte, letzte
    lms = json.loads((tmp_path / "lms.json").read_text(encoding="utf-8"))
    ladungen = [a for a in lms["aufrufe"] if a[:1] == ["load"]]
    assert len(ladungen) == 1, "das Modell blieb über den Lauf geladen"
    assert lms["geladen"] == [] and ["unload", MODELL_GROSS] in lms["aufrufe"], "Strg+C räumt auf wie vorher"
    assert not consultant.fahren_datei().exists()


# --- werkbank.py fahren und der Vermittler -------------------------------------------------------------------------

def test_werkbank_fahren_ohne_vermittler(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert werkbank.main(["fahren"]) == 4
    assert capsys.readouterr().out.strip() == consultant.OHNE_BERATER
    consultant.fahren_datei().write_text(json.dumps({"port": 9, "schluessel": "x", "wurzel": "/anderswo"}),
                                         encoding="utf-8")
    code, text = consultant.fahren_rufen(tmp_path)
    assert code == 3 and text.startswith("Der Berater läuft für /anderswo, nicht für "), text
    consultant.fahren_datei().write_text(json.dumps({"port": 9, "schluessel": "x", "wurzel": str(tmp_path)}),
                                         encoding="utf-8")
    assert consultant.fahren_rufen(tmp_path) == (4, consultant.OHNE_BERATER), "niemand lauscht"


def test_ohne_schluessel_nimmt_der_vermittler_nichts_an(git_repo, lm_studio, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch, "true")
    server = consultant.starte(lm_studio, None, port=0)
    try:
        server.RequestHandlerClass.fahrer = fahrer
        fahrer.eingabe_merken(_mensch("A"))
        verbindung = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
        verbindung.request("POST", consultant.FAHREN_PFAD, body=b"{}", headers={consultant.KOPF_SCHLUESSEL: "falsch"})
        antwort = verbindung.getresponse()
        assert antwort.status == 403 and json.loads(antwort.read())["ok"] is False
        verbindung.close()
    finally:
        server.shutdown()
        server.server_close()
    assert not fahrer.belegt() and _LmStudio.gesehen == []


def test_lauf_faehrt_mit_dem_fahrer_und_raeumt_auf(tmp_path, sitzung, monkeypatch, capsys):
    monkeypatch.setattr(consultant, "PORT", 0)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")
    gesehen = []

    def schleife(self, halter):
        gesehen.append((type(halter).__name__, consultant.fahren_datei().is_file(), sitzung.alle[0].offen))
        raise KeyboardInterrupt

    monkeypatch.setattr(consultant.Fahrer, "schleife", schleife)
    assert consultant.lauf(tmp_path) == (0, "consultant beendet")
    assert gesehen == [("_Halter", True, True)] and not consultant.fahren_datei().exists()
    assert sitzung.alle[0].abbruch_gerufen and not sitzung.alle[0].offen
    assert "Selbst fahren auf Freigabe (Kit-BL-463)" in capsys.readouterr().out


# --- Briefing und Howto -----------------------------------------------------------------------------------------------

def test_briefing_und_howto_sagen_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file() or not howto.is_file():
        pytest.skip("Briefing und Howto liegen hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert "## Selbst fahren (auf Freigabe)" in text
    assert "`{{PYTHON}} team/werkbank/werkbank.py fahren`, allein in einem Aufruf" in text
    assert "Rollen, `plan`, `aushaertung`, `abschluss`, `bau` und Loops startest du nicht" in text
    how = " ".join(howto.read_text(encoding="utf-8").split())
    assert "Der Berater fährt selbst" in how and "A, B oder C" in how and "Strg+C" in how
