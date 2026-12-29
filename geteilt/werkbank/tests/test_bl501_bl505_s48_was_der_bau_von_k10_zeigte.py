"""Welle S48 (Kit-BL-501 bis Kit-BL-505): was der Bau von Kaskade 10 in `Feld K` zeigte. Der Owner am 2026-12-17:
„Feldprojektlauf beendet, Analyse bitte.“

Kaskade 10 lief durch, aber an fünf Stellen ließ das Kit den Menschen oder den Berater allein:
(1) Kit-BL-501: Den Hinweis des Kits nach einem Lauf trug nur die erste Anfrage danach. In der nächsten schrieb der
    Berater dem Menschen, der Lauf laufe noch („Es läuft nichts im Terminal.“), und nach dem Abschluss fragte er noch
    einmal nach der Freigabe, die galt. Jetzt trägt jede weitere Anfrage eine Erinnerung, bis der Mensch wieder
    schreibt oder der nächste Lauf beginnt.
(2) Kit-BL-502: plan prüfte die alten Tests in einer Kopie mit dem, was git kennt, bau im Projektordner. Dort lag eine
    Datei, die das Programm bei der Handabnahme angelegt hatte und die git ignoriert; zwei alte Tests lasen sie mit,
    und bau hielt vor der ersten Stufe an. Der Berater löschte die Datei des Menschen. Jetzt fahren bau, Frank, die
    Durchsicht und die volle Suite der Vollautomatik (werkbank.py suite, aus der Sequenz) die Suite wie plan.
(3) Kit-BL-503: Der Grund „Bestand rot“ begann mitten in einer Zeile; jetzt nennt er vorn die roten Tests und woran.
(4) Kit-BL-504: Die Schritte der Handabnahme waren Tests mit Attrappen in Zeilen von mehreren hundert Zeichen; der
    Mensch fragte: „Wie starte ich das Programm?“ Jetzt ruft jeder Schritt das Programm auf, und das Kit prüft sie.
(5) Kit-BL-505: Die Karte für Tests zeigte eine Attrappe, die eine Angabe mit Zeilenumbruch auf mehrere Zeilen ihrer
    Spur schrieb; der Abnahmetest einer Stufe zählte Zeilen und blieb rot. Und ein Test einer Funktion musste die
    Quellen nicht setzen, die sie liest.
"""
import http.server
import json
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

import aushaertung
import bau
import bauauftrag
import bausteine
import consultant
import handabnahme
import wissen
from test_bau import PLAN, Umg, eigen
from test_bl428_s17_leerer_bestand_bash import _frisch
from test_bl487_s43_handabnahme import _kaskade, _stand
from test_kit_s8a_bash import GUT_SH

WURZEL = Path(__file__).resolve().parents[3]
WERKBANK = Path(__file__).resolve().parents[1]  # im Kit geteilt/werkbank, im Projekt team/werkbank
PLAN7 = "plans/team-kaskade-7-probe.md"
STROM = b'data: {"choices": [{"index": 0, "delta": {"content": "Weiter."}}]}\n\ndata: [DONE]\n\n'
BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
EINSTELLUNGEN = ".werkzeug-einstellungen"
TEST_OHNE_EINSTELLUNGEN = ("from pathlib import Path\n\n\ndef test_ohne_einstellungen():\n"
                           f"    assert not (Path(__file__).resolve().parents[1] / '{EINSTELLUNGEN}').exists()\n")


def _git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")


def _commit(repo, nachricht):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)


# --- Kit-BL-501: die Erinnerung an das Ende des Laufs -----------------------------------------------------------------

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
    def frei(self):
        pass

    def wieder(self, frist_s=0):
        pass


def _cline(text):
    return f'<user_input mode="act">{text}</user_input>'


def _mensch(text):
    return [{"role": "system", "content": "s"}, {"role": "user", "content": _cline("Weiter.")},
            {"role": "assistant", "content": "Soll ich den Befehl selbst im Terminal fahren?"},
            {"role": "user", "content": _cline(text)}]


def _werkzeug(nr, ergebnis):
    """Ein Aufruf des Beraters und sein Ergebnis, wie Cline sie schickt."""
    aufruf = {"id": nr, "type": "function", "function": {"name": "run_commands", "arguments": "{}"}}
    return [{"role": "assistant", "content": "", "tool_calls": [aufruf]},
            {"role": "tool", "tool_call_id": nr, "content": ergebnis}]


def _anfrage(port, nachrichten):
    """Schickt die Nachrichten an den Vermittler; liefert, was LM Studio als letzte Nachricht sah."""
    import http.client
    verbindung = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    koerper = json.dumps({"model": "x", "stream": True, "messages": nachrichten}).encode("utf-8")
    verbindung.request("POST", "/v1/chat/completions", body=koerper, headers={"Content-Type": "application/json"})
    antwort = verbindung.getresponse()
    assert (antwort.status, antwort.read()) == (200, STROM)
    verbindung.close()
    return _LmStudio.gesehen[-1]["messages"][-1]["content"]


def test_die_erinnerung_traegt_jede_anfrage_bis_der_mensch_wieder_schreibt(git_repo, lm_studio, monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    zeile = "exit 0" + aushaertung.ENDE["bash"]
    fahrer = consultant.Fahrer(git_repo)
    monkeypatch.setattr(fahrer, "lage", lambda: {"kaskade": 7, "plan": PLAN7, "schritt": "Schritt 3: …",
                                                 "zeile": zeile, "text": ""})
    server = consultant.starte(lm_studio, None, port=0, wurzel=git_repo)
    try:
        server.RequestHandlerClass.fahrer = fahrer
        port = server.server_address[1]
        mensch = _mensch("A")
        assert "[Hinweis des Kits]" not in _anfrage(port, mensch), "vor dem Lauf nichts"
        ok, text = fahrer.annehmen()
        assert ok, text
        assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == 0
        nach_dem_lauf = mensch + _werkzeug("f1", text)
        erste = _anfrage(port, nach_dem_lauf)
        assert "[Hinweis des Kits] Der Lauf ist zu Ende (Kit-BL-463)" in erste and "Zur Erinnerung" not in erste
        # Im Feld las der Berater dann den Notizordner und schrieb dem Menschen, der Lauf laufe noch
        weiter = nach_dem_lauf + _werkzeug("f2", "notizen/plan")
        zweite = _anfrage(port, weiter)
        assert "[Hinweis des Kits] Zur Erinnerung (Kit-BL-501): Der Lauf exit 0 ist um " in zweite, zweite
        assert "zu Ende gegangen, mit Exit 0. Es läuft nichts mehr, und du wartest auf keinen Lauf." in zweite
        assert "Die Freigabe A des Menschen gilt weiter, bis Kaskade 7 durch ist" in zweite
        assert "Der Lauf ist zu Ende (Kit-BL-463)" not in zweite, "der lange Hinweis geht einmal"
        assert "Zur Erinnerung (Kit-BL-501)" in _anfrage(port, weiter + _werkzeug("f3", "git status")), "und weiter"
        neu = weiter + [{"role": "assistant", "content": "Wie geht es weiter?"},
                        {"role": "user", "content": _cline("Was ist los?")}]
        assert "[Hinweis des Kits]" not in _anfrage(port, neu), "der Mensch hat wieder geschrieben"
        assert "[Hinweis des Kits]" not in _anfrage(port, weiter), "weg ist weg"
    finally:
        fahrer.beenden()
        server.shutdown()
        server.server_close()


def test_der_naechste_lauf_nimmt_die_erinnerung_weg(git_repo, monkeypatch):
    zeile = "exit 0" + aushaertung.ENDE["bash"]
    fahrer = consultant.Fahrer(git_repo)
    monkeypatch.setattr(fahrer, "lage", lambda: {"kaskade": 7, "plan": PLAN7, "schritt": "Schritt 3: …",
                                                 "zeile": zeile, "text": ""})
    fahrer.eingabe_merken(_mensch("A"))
    assert fahrer.annehmen()[0]
    fahrer.ein_lauf(_Halter(), fahrer.naechster())
    assert fahrer.erinnerung_abholen() is None, "erst mit dem Hinweis zugestellt"
    assert fahrer.hinweise_abholen() and fahrer.erinnerung_abholen().startswith("[Hinweis des Kits] Zur Erinnerung")
    assert fahrer.annehmen()[0], "die Freigabe A gilt weiter"
    assert fahrer.erinnerung is None and fahrer.erinnerung_abholen() is None


def test_die_erinnerung_sagt_was_bis_zur_naechsten_eingabe_gilt():
    auftrag = {"zeile": "x", "freigabe": "A", "kaskade": 10, "eingabe": (3, "A"), "art": "?"}
    text = consultant.Fahrer.erinnern(auftrag, "bash x", 0, False, "14:08")
    assert text.startswith("[Hinweis des Kits] Zur Erinnerung (Kit-BL-501): Der Lauf bash x ist um 14:08 zu Ende "
                           "gegangen, mit Exit 0. Es läuft nichts mehr, und du wartest auf keinen Lauf.")
    assert ("Die Freigabe A des Menschen gilt weiter, bis Kaskade 10 durch ist: Nennt stand einen Befehl, fährst du "
            "ihn ohne neue Frage mit werkbank.py fahren.") in text
    assert text.endswith(" Was jetzt gilt, sagt werkbank.py stand.")
    halt = consultant.Fahrer.erinnern(dict(auftrag, halte=3), "bash x", 6, False, "14:08")  # S72: der dritte Halt
    assert "Das war ein Halt: Leg dem Menschen Ursache und Vorschlag vor" in halt and "gilt weiter" not in halt
    b = consultant.Fahrer.erinnern(dict(auftrag, freigabe="B"), "bash x", 0, False, "14:08")
    assert "Die Freigabe B galt diesem Lauf: Vor dem nächsten fragst du den Menschen wieder." in b
    strg_c = consultant.Fahrer.erinnern(auftrag, "bash x", 130, True, "14:08")
    assert "Der Mensch hat ihn mit Strg+C angehalten, und seine Freigabe ist zu Ende" in strg_c


# --- Kit-BL-502: die Suite des T.E.A.M. sieht, was git kennt ----------------------------------------------------------

def _mit_einstellungen(repo):
    """Ein Projekt, dessen alter Test eine Datei mitliest, die git ignoriert; die Datei liegt im Projektordner, wie
    nach einer Handabnahme."""
    _schreibe(repo, ".gitignore", f"/{EINSTELLUNGEN}\n")
    _schreibe(repo, "tests/test_alt.py", TEST_OHNE_EINSTELLUNGEN)
    _commit(repo, "projekt")
    _schreibe(repo, EINSTELLUNGEN, "farbe=blau\n")


def test_smoke_test_sieht_nicht_was_git_ignoriert(git_repo):
    _mit_einstellungen(git_repo)
    im_ordner = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
                               cwd=git_repo, capture_output=True, text=True)
    assert im_ordner.returncode == 1, "im Projektordner liest der Test die Datei des Menschen"
    code, ausgabe, _ = bausteine.smoke_test(git_repo)
    assert code == 0, ausgabe
    assert (git_repo / EINSTELLUNGEN).read_text(encoding="utf-8") == "farbe=blau\n", "die Datei bleibt"
    _schreibe(git_repo, "tests/test_neu.py", "def test_neu():\n    assert False\n")  # neu, noch nicht committet
    code, ausgabe, _ = bausteine.smoke_test(git_repo)
    assert code == 1 and "1 failed, 1 passed" in ausgabe, ausgabe
    (git_repo / "tests" / "test_neu.py").unlink()
    shutil.rmtree(git_repo / "tests")  # im Baum gelöscht: ohne Tests Exit 5, wie in der Wurzel
    assert bausteine.smoke_test(git_repo)[0] == bausteine.PYTEST_KEINE_TESTS


@BASH
def test_bau_haelt_nicht_an_einer_datei_die_git_ignoriert(tmp_path, git_repo):
    _frisch(git_repo, {".gitignore": f"/{EINSTELLUNGEN}\n", "tests/test_alt.py": TEST_OHNE_EINSTELLUNGEN})
    _schreibe(git_repo, EINSTELLUNGEN, "farbe=blau\n")
    umg = Umg(tmp_path, git_repo)
    with eigen(GUT_SH) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Bestand rot" not in r.stdout + r.stderr
    assert (git_repo / EINSTELLUNGEN).read_text(encoding="utf-8") == "farbe=blau\n"


def test_werkbank_suite_faehrt_die_suite_wie_das_team(git_repo):
    _mit_einstellungen(git_repo)

    def suite():
        return subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "suite"], cwd=git_repo,
                              capture_output=True, text=True, encoding="utf-8")
    r = suite()
    zeilen = r.stdout.strip().splitlines()
    assert r.returncode == 0, r.stdout + r.stderr
    assert zeilen[0] == "suite: pytest in einer Wegwerf-Kopie mit dem, was git kennt, wie das T.E.A.M. (Kit-BL-502)"
    assert zeilen[-1].startswith("1 passed"), "die letzte Zeile bleibt die von pytest: fakten liest sie"
    _schreibe(git_repo, "tests/test_rot.py", "def test_rot():\n    assert False\n")
    r = suite()
    assert r.returncode == 1 and r.stdout.strip().splitlines()[-1].startswith("1 failed, 1 passed"), r.stdout
    hilfe = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "--hilfe"], capture_output=True, text=True,
                           encoding="utf-8").stdout
    assert "  suite                         Die volle Suite des Projekts, wie das T.E.A.M. sie faehrt" in hilfe


def test_die_sequenz_faehrt_die_volle_suite_mit_werkbank_suite(tmp_path):
    zeile = "export TEAM_SMOKE_TEST='python3 team/werkbank/werkbank.py suite'\n"
    skript = aushaertung.skript(PLAN7, "Fokus", "bash")
    assert zeile in skript and skript.index(zeile) < skript.index("(export TEAM_REDTEAM_FOCUS='Fokus'")
    assert zeile not in aushaertung.skript(PLAN7, "Fokus", "bash", suite=False)
    assert zeile in aushaertung.sequenz(PLAN7, "Fokus", "bash")
    # in pwsh seit Welle S114 (Kit-BL-387); danach gälte die Variable in der Shell des Menschen weiter
    zeile_ps = "$env:TEAM_SMOKE_TEST = 'python team/werkbank/werkbank.py suite'\n"
    skript = aushaertung.skript(PLAN7, "Fokus", "pwsh")
    assert skript.index(zeile_ps) < skript.index("$env:TEAM_REDTEAM_FOCUS = 'Fokus'") < skript.index(
        "} finally {\n    Remove-Item Env:TEAM_SMOKE_TEST, Env:TEAM_REDTEAM_FOCUS -ErrorAction SilentlyContinue\n")
    assert "TEAM_SMOKE_TEST" not in aushaertung.skript(PLAN7, "Fokus", "pwsh", suite=False)
    block = aushaertung.sequenz(PLAN7, "Fokus", "pwsh")
    assert zeile_ps in block and "; Remove-Item Env:TEAM_SMOKE_TEST, Env:TEAM_REDTEAM_FOCUS\n" in block
    pfad = aushaertung.skript_schreiben(tmp_path, PLAN7, "Fokus", "bash")
    assert zeile in pfad.read_text(encoding="utf-8")
    if shutil.which("bash"):
        assert subprocess.run(["bash", "-n", str(pfad)]).returncode == 0
    (tmp_path / "werkbank.toml").write_text('[techstack]\nstack = "dart"\n', encoding="utf-8")
    pfad = aushaertung.skript_schreiben(tmp_path, PLAN7, "Fokus", "bash")
    assert "TEAM_SMOKE_TEST" not in pfad.read_text(encoding="utf-8"), "dart: die Suite des Projekts, wie bisher"


def test_die_vollautomatik_nimmt_den_befehl_aus_der_umgebung():
    for pfad in (WURZEL / "bash" / "entry" / "team.config.sh", WURZEL / "team.config.sh"):
        if pfad.is_file():
            text = pfad.read_text(encoding="utf-8")
            assert 'TEAM_SMOKE_TEST="${TEAM_SMOKE_TEST:-' in text, pfad
            break
    else:
        pytest.skip("team.config.sh liegt hier nicht")


# --- Kit-BL-503: was rot ist und woran, vorn im Grund ----------------------------------------------------------------

AUSGABE = """..F.E                                                                    [100%]
==================================== ERRORS ====================================
________________________ ERROR at setup of test_kaputt _________________________
E       fixture 'fehlt' not found
=================================== FAILURES ===================================
_________________________________ test_frage __________________________________

    def test_frage():
>       assert bauen() in ("a", "b")
E       AssertionError: assert 'a\\nfarbe=blau' in ('a', 'b')
E        +  where 'a\\nfarbe=blau' = bauen()
=========================== short test summary info ============================
FAILED tests/test_k1.py::test_frage - AssertionError: assert 'a\\nfarbe=blau' in ('a', 'b')
ERROR tests/test_k3.py::test_kaputt
1 failed, 3 passed, 1 error in 0.20s
"""


def test_rote_tests_nennt_die_faelle_und_woran():
    satz = bau.rote_tests(AUSGABE)
    assert satz.startswith("2 rot: tests/test_k1.py::test_frage, tests/test_k3.py::test_kaputt; woran: fixture "
                           "'fehlt' not found | AssertionError: assert 'a\\nfarbe=blau' in ('a', 'b') | + where"), satz
    assert bau.rote_tests("1 passed in 0.1s\n") == ""
    viele = "".join(f"FAILED tests/test_{n}.py::test_x - x\n" for n in range(7))
    assert bau.rote_tests(viele) == ("7 rot: tests/test_0.py::test_x, tests/test_1.py::test_x, "
                                     "tests/test_2.py::test_x, tests/test_3.py::test_x, tests/test_4.py::test_x …")
    lang = bau.rote_tests("E   " + "x" * 400 + "\nFAILED tests/a.py::t\n")
    assert lang.endswith("x" * 300 + "…")


@BASH
def test_bestand_rot_nennt_vorn_die_roten_tests(tmp_path, git_repo):
    _frisch(git_repo, {"tests/test_kaputt.py": "def test_x():\n    assert False, 'kaputt'\n"})
    umg = Umg(tmp_path, git_repo)
    with eigen(GUT_SH) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_ABGELEHNT, r.stdout + r.stderr
    zeilen = r.stderr.splitlines()
    i = zeilen.index("werkbank: bau: abgelehnt: Bestand rot (Code 1):")  # die erste Zeile bleibt, wie sie war
    assert zeilen[i + 1].startswith("1 rot: tests/test_kaputt.py::test_x; woran: AssertionError: kaputt"), zeilen


# --- Kit-BL-504: die Schritte der Handabnahme rufen das Programm --------------------------------------------------

K10_SCHRITT = ("```\nbash -c 'ordner=$(mktemp -d); printf \"#!/usr/bin/env bash\\nprintf %s \\\"$*\\\" >> "
               "\\\"$ordner/spur\\\"\\n\" > \"$ordner/holen\"; chmod +x \"$ordner/holen\"; env PATH=\"$ordner:$PATH\" "
               "WERKZEUG_HOLEN=\"$ordner/holen\" bash src/werkzeug.sh \"status der Maschine\"'\n```\n")
GUT = "1. So startest du es:\n\n```\nbash src/werkzeug.sh --hilfe\n```\n\nDu siehst die Hilfe.\n"


def test_die_schritte_der_handabnahme_sind_aufrufe_des_programms():
    assert handabnahme.schritte_fehler(f"## Schritte\n\n{GUT}\n## Ergebnis\n") == []
    assert handabnahme.schritte_fehler("## Schritte\n\n1. --hilfe\n\n## Ergebnis\n") == [], "noch kein Befehl"
    fehler = handabnahme.schritte_fehler("## Schritte\n\n" + K10_SCHRITT + "\n```\nbash src/werkzeug.sh a\n"
                                         "bash src/werkzeug.sh b\n```\n\n## Ergebnis\n\nAntwort:\n")
    assert len(fehler) == 3 and fehler[0].startswith("Schritt 1 hat ") and fehler[0].endswith(" Zeichen, höchstens 120")
    assert fehler[1] == ("Schritt 1: ein Ordner aus mktemp, bash -c, ein eigenes PATH gehört in einen Test, nicht zum "
                         "Ausprobieren")
    assert fehler[2] == "Schritt 2 hat 2 Zeilen, ein Befehl steht in einer"
    sechs = "## Schritte\n\n" + "```\nbash src/werkzeug.sh --hilfe\n```\n" * 6 + "\n## Ergebnis\n"
    assert handabnahme.schritte_fehler(sechs) == ["6 Schritte, höchstens 5"]


def test_die_handabnahme_sagt_wie_und_prueft_die_schritte(git_repo, capsys):
    _kaskade(git_repo, 1)
    auftrag = git_repo / "plans" / "team-kaskade-1-hilfe" / "auftrag.md"
    auftrag.write_text(auftrag.read_text(encoding="utf-8") + "- Geänderte Datei: tests/test_k1.py\n", encoding="utf-8")
    _commit(git_repo, "docs(plan): Auftrag nennt einen Test")
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    for teil in ("Schritt 1 zeigt, wie er das Programm startet",
                 "Keine Attrappe, kein Ordner aus mktemp, keine Variable der Tests, kein bash -c",
                 "2. Dann fährst du werkbank.py handabnahme noch einmal: Es prüft die Schritte.",
                 "**Kaskade 1 ist fertig: Probier aus, was gebaut ist, bevor die nächste beginnt.**\nNimm dafür ein "
                 "eigenes Terminal im Ordner des Projekts; das Terminal des Beraters lässt du laufen.\n",
                 "  - `bash src/werkzeug.sh --hilfe` zeigt die Hilfe"):
        assert teil in aus, (teil, aus)
    assert "Geänderte Datei" not in aus, "die nennt Tests; ausprobiert wird das Programm"
    datei = git_repo / handabnahme.datei(1)
    leer = datei.read_text(encoding="utf-8")
    datei.write_text(leer.replace("## Schritte\n", "## Schritte\n\n" + K10_SCHRITT), encoding="utf-8")
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "\nDie Schritte sind noch keine Handabnahme: Schritt 1 hat " in aus and "(Kit-BL-504)." in aus, aus
    zeile = [z for z in _stand(git_repo, capsys).splitlines() if z.startswith("Handabnahme nach Kaskade 1:")]
    assert zeile and "Die Schritte sind noch keine Handabnahme: Schritt 1 hat " in zeile[0], zeile
    datei.write_text(leer.replace("## Schritte\n", "## Schritte\n\n" + GUT), encoding="utf-8")
    assert handabnahme.main([], git_repo) == 0
    assert "\nDie Schritte passen: Leg sie ihm vor, wie unten unter 3. (Kit-BL-504).\n" in capsys.readouterr().out
    assert "Die Schritte sind noch keine" not in _stand(git_repo, capsys)


# --- Kit-BL-505: die Karte für Tests ---------------------------------------------------------------------------------

@BASH
def test_die_karte_fuer_tests(tmp_path):
    text = (WERKBANK / "wissen" / "bash" / "tests.md").read_text(encoding="utf-8")
    flach = " ".join(text.split())
    assert ("Jeder Test setzt jede Quelle, die der geprüfte Teil liest (auch über eine gerufene Funktion), auch eine "
            "Datei, die das Programm im Projekt anlegt: Sonst liest er, was der Mensch dort ließ.") in flach
    assert ("Je Aufruf schreibt sie eine Zeile in ihre Spur (tr: kein Umbruch); was nicht laufen darf, zeigt die "
            "fehlende Spur.") in flach  # davor seit Kit-BL-714, dass sie ausgibt, was das echte Programm ausgibt
    assert bauauftrag.schaetze(text) <= wissen.GRENZE_KARTE_TOKEN
    raum = {}
    exec("def _attrappe" + text.split("def _attrappe", 1)[1].split("\n\n\n", 1)[0], raum)  # die Attrappe der Karte
    attrappe = raum["_attrappe"](tmp_path, "werkzeug", "ok\n")
    for angabe in ("eins\nzwei\ndrei", "vier"):
        r = subprocess.run(["bash", str(attrappe), "-d", angabe], capture_output=True, text=True)
        assert (r.returncode, r.stdout) == (0, "ok\n"), r.stderr
    assert Path(f"{attrappe}.spur").read_text(encoding="utf-8").splitlines() == ["-d eins zwei drei", "-d vier"]


# --- das Briefing ------------------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert "Die Tests des Projekts fährst du nur mit `{{PYTHON}} team/werkbank/werkbank.py suite`" in text
    assert "Er probiert in einem eigenen Terminal; dich beendet er dafür nicht." in text
