"""Skizze H, Welle S12a (BL-408): Den Ablauf als Prozess prüft nur der Test der Stufe mit dem Startblock.

DER ANLASS (2026-12-09)
    Im dritten Plan in Bash in `Feld J` (Kaskade 1, lokal) startete der Test von Stufe 2 — sie fügt nur eine Funktion
    hinzu — das ganze Skript als Prozess und verlangte genau `debian: 13` als Ausgabe. Erst Stufe 4 verdrahtet im
    Startblock alle drei Funktionen; gegen sie war der Test rot. Drei neue Fassungen blieben rot: Der Testschreiber
    erfuhr nur „gegen die Vorlagen bis Stufe 4 rot“, nicht warum. Der Lauf endete mit Exit 6. Der Owner, wörtlich:
    „Kit verbessern (S12), morgen planen (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) bashteile.prozesse findet, wo ein Test ein Skript als Prozess startet; source und bash -n zählen nicht.
    (2) planer.pruefe_stufe: Legt eine Stufe in Bash keinen Startblock an und ändert keinen, ist ihr Test rot, wenn er
        ein Skript als Prozess startet, mit dem Grund und ohne Lauf; mit Startblock oder nur mit Funktionen wie
        bisher.
    (3) Schreibt der Testschreiber einen Test neu, bekommt er bei Rot den Kern der Ausgabe, nicht nur „rot“.
    (4) Die Vorgaben an Testschreiber und Runden in Bash und die Karte „Tests mit pytest“ sagen es.
"""
import shutil
from types import SimpleNamespace

import pytest

import abnahmetest
import bashteile
import bauauftrag
import lmrest
import lmsteuerung
import planer
import wege
import wissen

MIT_BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
Z = "`" * 3

SKRIPT = r"""#!/usr/bin/env bash
# status — zeigt den Stand der Maschine.
set -euo pipefail

OS_RELEASE="${WERKZEUG_OS_RELEASE:-/etc/os-release}"

# Die Version als "debian: <nummer>"; Rückgabe 1 ohne Datei.
version() {
    local zeile
    zeile="$(grep -m1 '^VERSION_ID=' "$OS_RELEASE")" || return 1
    zeile="${zeile#VERSION_ID=}"
    printf 'debian: %s\n' "${zeile//\"/}"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    version || exit 1
fi
"""
EINS = f"**Umsetzung:** neu.\n\n{Z}bash\n{SKRIPT}{Z}"
ZWEI = (f"**Umsetzung:** die Zahl.\n\n{Z}bash\n# Eine feste Zahl.\nzahl() {{\n    printf 'zahl: 7\\n'\n}}\n{Z}")
SCHNITT = [{"nr": 1, "titel": "Version", "datei": "src/status.sh", "neu": True, "funktionen": [], "inhalt": "v."},
           {"nr": 2, "titel": "Zahl", "datei": "src/status.sh", "neu": False, "funktionen": ["zahl"], "inhalt": "z."}]
PLAN = "plans/team-kaskade-1-stand.md"

KOPF = '''import os
import subprocess
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
SKRIPT = WURZEL / "src" / "status.sh"


def _lauf(tmp_path):
    datei = tmp_path / "os-release"
    datei.write_text('VERSION_ID="13"\\n', encoding="utf-8")
    env = dict(os.environ, LC_ALL="C", WERKZEUG_OS_RELEASE=str(datei))
    return subprocess.run(["bash", str(SKRIPT)], capture_output=True, text=True, env=env, timeout=30)


def _funktion(name):
    return subprocess.run(["bash", "-c", f'source "$1" && {name}', "_", str(SKRIPT)], capture_output=True,
                          text=True, timeout=30)


'''
# der Fall aus `Feld J`: Stufe 2 fügt eine Funktion hinzu, ihr Test startet das ganze Skript
TEST_ABLAUF = KOPF + '''def test_zahl(tmp_path):
    assert _funktion("zahl").stdout == "zahl: 7\\n"


def test_ablauf(tmp_path):
    assert _lauf(tmp_path).stdout == "debian: 13\\n"
'''
TEST_FUNKTION = KOPF + '''def test_zahl():
    r = _funktion("zahl")
    assert (r.returncode, r.stdout) == (0, "zahl: 7\\n"), r.stderr
'''
TEST_EINS = KOPF + '''def test_ablauf(tmp_path):
    r = _lauf(tmp_path)
    assert (r.returncode, r.stdout) == (0, "debian: 13\\n"), r.stderr
'''


# --- (1) bashteile.prozesse -----------------------------------------------------------------------------------------

def test_prozesse_sind_die_aufrufe_eines_skripts_ohne_source():
    test = ("import subprocess\n\n\ndef test_a(s):\n"
            "    subprocess.run(['bash', '-c', 'source \"$1\" && f', '_', s])\n"
            "    subprocess.run(('bash', '-n', s))\n"
            "    subprocess.run(['bash', str(s), 'status'])\n"
            "    subprocess.run(['sh', s])\n"
            "    subprocess.run(['bash', *argumente])\n"
            "    subprocess.run(['python3', s])\n")
    assert bashteile.prozesse(test) == ["Zeile 7", "Zeile 8"]
    assert bashteile.prozesse(TEST_ABLAUF) == ["Zeile 13"] and bashteile.prozesse(TEST_FUNKTION) == []
    assert bashteile.prozesse("kein Python (") == []


# --- (2) planer.pruefe_stufe ----------------------------------------------------------------------------------------

def _projekt(tmp_path, test_zwei):
    w = tmp_path / "projekt"
    (w / "src").mkdir(parents=True)
    (w / "plans").mkdir()
    a = {"pfad": "plans/team-kaskade-1-stand/auftrag.md", "plan": PLAN, "n": 1, "sprache": wege.SPRACHEN["bash"],
         "kopf": {"Plan": "Kaskade 1 " + chr(0x2014) + " Stand", "Typ": "Produkt", "Auftrag": "Stand.",
                  "Vorbild": "keins"}, "rumpf": "## Lage\n\nNeu.", "text": "AUFTRAG\n", "dateien": []}
    (w / PLAN).write_text(planer.plan_text(a, SCHNITT, [EINS, ZWEI], ["naht: status.zahl: gibt 7 aus."]),
                          encoding="utf-8")
    for nr, test in ((1, TEST_EINS), (2, test_zwei)):
        quelle = w / bauauftrag.lies(w, PLAN, nr, "bash").abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(test, encoding="utf-8")
    return w, a


@MIT_BASH
def test_ohne_startblock_ist_ein_test_mit_prozess_rot_mit_dem_grund(tmp_path):
    w, _ = _projekt(tmp_path, TEST_ABLAUF)
    gruen, ausgabe, test = planer.pruefe_stufe(w, PLAN, SCHNITT, [EINS, ZWEI], 2)
    assert (gruen, test) == (False, TEST_ABLAUF)
    assert ausgabe == ("Stufe 2 legt keinen Startblock an und ändert keinen, aber ihr Test startet ein Skript als "
                       "Prozess (Zeile 13). Prüfe nur die Funktionen dieser Stufe: das Skript mit source laden und die "
                       "Funktion rufen. Den Ablauf prüft der Test der Stufe, die den Startblock anlegt oder ändert; "
                       "eine spätere Stufe, die ihn verdrahtet, bräche diesen Test.")


@MIT_BASH
def test_mit_startblock_oder_nur_mit_funktionen_wie_bisher(tmp_path):
    w, _ = _projekt(tmp_path, TEST_FUNKTION)
    assert planer.pruefe_stufe(w, PLAN, SCHNITT, [EINS, ZWEI], 2)[0], "Nur die Funktion: grün."
    assert planer.pruefe_stufe(w, PLAN, SCHNITT, [EINS, ZWEI], 1)[0], "Stufe 1 legt den Startblock an."
    assert planer.ablauf_fehler(SCHNITT, [EINS, ZWEI], 1, TEST_ABLAUF) == ""
    py = [dict(SCHNITT[1], datei="src/zahl.py")]
    assert planer.ablauf_fehler(py, ["**Umsetzung:** x.\n\n```python\nX = 1\n```"], 1, TEST_ABLAUF) == ""


# --- (3) der Testschreiber erfährt, warum ---------------------------------------------------------------------------

class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@MIT_BASH
def test_beim_neuschreiben_bekommt_der_testschreiber_den_kern_der_roten_ausgabe(tmp_path, monkeypatch):
    w, a = _projekt(tmp_path, TEST_ABLAUF)
    gesehen = {}

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        return SimpleNamespace(text="Urteil: Test\nGrund: Stufe 2 ändert den Ablauf nicht.", prompt_token=1,
                               ausgabe_token=1, denk_token=0, einlesen_s=0.0, erzeugen_s=0.0)

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        gesehen["zusatz"], gesehen["pruefen"] = weiter["zusatz"], weiter["pruefen"]
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe, "bash").abnahme[0].quelle
        quelle.write_text(TEST_FUNKTION, encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    rest = {1: 2, 2: 2}
    assert planer.selbst(w, a, "http://x", w / "notizen", SCHNITT, [EINS, ZWEI], ["naht: status.zahl: 7."],
                         SCHNITT[1], rest) == (0, "")
    assert "Stufe 2 legt keinen Startblock an und ändert keinen" in gesehen["zusatz"]
    (grund,) = gesehen["pruefen"](TEST_ABLAUF)
    assert grund.startswith("gegen die Vorlagen rot: Stufe 2 legt keinen Startblock an"), grund
    (grund,) = gesehen["pruefen"](TEST_FUNKTION.replace('"zahl: 7\\n"', '"zahl: 8\\n"'))
    assert grund.startswith("gegen die Vorlagen rot: ") and "FAILED" in grund and "zahl: 8" in grund, grund
    assert gesehen["pruefen"](TEST_FUNKTION) == []


# --- (4) die Vorgaben und die Karte ---------------------------------------------------------------------------------

def test_die_vorgaben_und_die_karte_sagen_es():
    schreiber = " ".join(abnahmetest.AUFTRAG_TEST_BASH.split())
    assert "Das tut er nur, wenn der Code der Aufgabe einen Startblock anlegt oder ändert" in schreiber
    assert 'source "$1"' in schreiber and "der Startblock läuft dabei nicht" in schreiber, "S10a bleibt."
    for runde in (planer.RUNDE_BASH, planer.RUNDE_FRUEHER_BASH):
        assert "als Prozess startet, obwohl seine Stufe keinen Startblock anlegt oder ändert" in runde
    for vorgabe in (abnahmetest.AUFTRAG_TEST, planer.RUNDE, planer.RUNDE_FRUEHER):
        assert "Startblock anlegt oder ändert" not in vorgabe
    tests = wissen.lesen("bash", next(k for k in wissen.index("bash") if k.datei == "tests.md"))
    assert "nur der Test der Stufe, die den Startblock anlegt oder ändert" in " ".join(tests.split())
