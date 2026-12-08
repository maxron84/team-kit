"""Skizze H, Welle S8b1 (BL-385): plan für ein Projekt in Bash — Schnitt, Vorlage, Wortlaut, Fokus, Selbstprüfung.

DER ANLASS (2026-12-08)
    `Feld J` hat sein Produkt in Bash unter src/, die Tests in pytest. plan kannte nur Python: je Stufe eine Datei
    src/<name>.py, die Vorlage als Codeblock python über ast, das Einsetzen über den Syntaxbaum, der Wortlaut aus
    Python-Zeichenketten, der Testschreiber mit import. Und der Einstieg von `Feld J` trägt sein case oben im Skript.

WAS HIER GEPRUEFT WIRD
    (1) Mit stack = "bash" in werkbank.toml: der Schnitt nimmt src/<name>.sh (auch mit -) und start als Name; die
        Vorlage steht im Zaun bash, besteht bash -n und trägt bei aendern nur Teile; zaun_namen nennt die Teile; der
        Fokus nimmt Skripte mit -; die Übersicht nennt je Skript seine Teile; der Wortlaut kommt aus Bash; der
        Testschreiber bekommt die Vorgabe für Bash.
    (2) Ein ganzer Lauf: neu src/status.sh, dann aendern src/debian-assistent.sh mit funktion start — die
        Selbstprüfung setzt beide in einer Wegwerf-Kopie ein, die Tests rufen die Skripte als Prozess, alles grün.
"""
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

import abnahmetest
import bashteile
import bauauftrag
import lmrest
import lmsteuerung
import planer
import selbstpruefung
import wege

BASH = wege.SPRACHEN["bash"]
S = chr(0x2014)
Z = "`" * 3
AUF, ZU = chr(0x201E), chr(0x201C)
ORT = "plans/team-kaskade-1-systemstand/auftrag.md"
PLAN = "plans/team-kaskade-1-systemstand.md"
MIT_BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
EINSTIEG = """#!/usr/bin/env bash
# debian-assistent — Setup-Assistent für Debian im Terminal.
set -euo pipefail

hilfe() {
    echo "Aufruf: debian-assistent.sh [--hilfe]"
}

case "${1:-}" in
    "" | --hilfe | -h) hilfe ;;
    *) echo "debian-assistent: unbekannte Angabe: $1" >&2; exit 2 ;;
esac
"""
AUFTRAG = ("**Plan:** Kaskade 1 " + S + " Systemstand\n**Typ:** Produkt\n**Auftrag:** zeigt den Systemstand.\n"
           f"**Vorbild:** keins\n---\n\n## Schnittstelle\n\n- src/status.sh (neu) schreibt {AUF}Debian-Version: 13{ZU}.\n"
           "- src/debian-assistent.sh: der Befehl status ruft src/status.sh.\n")
SCHNITT = (f"## Stufe 1 {S} Status\nneu: src/status.sh\ninhalt: zeigt die Version.\n\n"
           f"## Stufe 2 {S} Einstieg\naendern: src/debian-assistent.sh\nfunktion: start\ninhalt: status im case.\n")
FOKUS = f"{Z}fokus\nnaht: debian-assistent.start: status ruft status.sh.\n{Z}\n"
STATUS = f'**Umsetzung:** neu.\n\n{Z}bash\n#!/usr/bin/env bash\nset -euo pipefail\n\nversion() {{\n    echo "Debian-Version: 13"\n}}\n\nversion\n{Z}\n'
START = (f'**Umsetzung:** status im case.\n\n{Z}bash\ncase "${{1:-}}" in\n    status) bash "$(dirname "$0")/status.sh" ;;\n'
         f'    "" | --hilfe | -h) hilfe ;;\n    *) echo "debian-assistent: unbekannte Angabe: $1" >&2; exit 2 ;;\nesac\n{Z}\n')
TEST_KOPF = ("import subprocess\nfrom pathlib import Path\n\nWURZEL = Path(__file__).resolve().parents[1]\n\n\n")
TESTS = {1: TEST_KOPF + "def test_status():\n    r = subprocess.run(['bash', str(WURZEL / 'src' / 'status.sh')], "
                        "capture_output=True, text=True)\n    assert r.stdout == 'Debian-Version: 13\\n'\n",
         2: TEST_KOPF + "def test_einstieg():\n    r = subprocess.run(['bash', str(WURZEL / 'src' / "
                        "'debian-assistent.sh'), 'status'], capture_output=True, text=True)\n"
                        "    assert r.returncode == 0 and 'Debian-Version: 13' in r.stdout\n"}


def _wurzel(tmp_path):
    w = tmp_path / "projekt"
    (w / "src").mkdir(parents=True)
    (w / "src" / "debian-assistent.sh").write_text(EINSTIEG, encoding="utf-8")
    (w / "werkbank.toml").write_text('[techstack]\nstack = "bash"\n', encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8")
    return w


# --- (1) die Teile von plan ---------------------------------------------------------------------------------------

def test_schnitt_nimmt_skripte_mit_bindestrich_und_start(tmp_path):
    w = _wurzel(tmp_path)
    schnitt = planer.schnitt_lesen(SCHNITT, w, BASH)
    assert [(s["datei"], s["neu"], s["funktionen"]) for s in schnitt] == [
        ("src/status.sh", True, []), ("src/debian-assistent.sh", False, ["start"])]
    with pytest.raises(planer.NichtInForm, match=r"src/status\.py ist keine Datei src/<name>\.sh"):
        planer.schnitt_lesen(SCHNITT.replace("src/status.sh", "src/status.py"), w, BASH)
    with pytest.raises(planer.NichtInForm, match="keine Datei src/<name>.py"):
        planer.schnitt_lesen(SCHNITT, w)


@MIT_BASH
def test_vorlage_im_zaun_bash_mit_bash_n_und_teilen():
    assert planer.vorlage_lesen(STATUS, True, BASH).startswith("**Umsetzung:**")
    assert planer.vorlage_lesen(START, False, BASH)
    with pytest.raises(planer.NichtInForm, match="nicht bash"):
        planer.vorlage_lesen(STATUS.replace(f"{Z}bash", f"{Z}python"), True, BASH)
    with pytest.raises(planer.NichtInForm, match="besteht bash -n nicht"):
        planer.vorlage_lesen(STATUS.replace("version\n", "if then\n"), True, BASH)
    with pytest.raises(planer.NichtInForm, match="Zeile 1 des Codes"):
        planer.vorlage_lesen(f"x\n\n{Z}bash\necho los\nf() {{\n    :\n}}\n{Z}\n", False, BASH)


def test_zaun_namen_und_fokus():
    assert planer.zaun_namen(START, BASH) == [bashteile.START]
    assert planer.zaun_namen(STATUS, BASH) == ["version", bashteile.START]
    schnitt = [{"datei": "src/status.sh"}, {"datei": "src/debian-assistent.sh"}]
    assert planer.fokus_lesen(FOKUS, schnitt) == ["naht: debian-assistent.start: status ruft status.sh."]


def test_uebersicht_nennt_die_teile_je_skript(tmp_path):
    w = _wurzel(tmp_path)
    assert planer.uebersicht(w, "", BASH) == ("src/debian-assistent.sh: debian-assistent — Setup-Assistent für "
                                              "Debian im Terminal.\n  hilfe()\n  start (Startblock)\n")
    assert planer.uebersicht(w, "") == "\n"


def test_wortlaut_aus_bash_und_die_vorgabe_des_testschreibers(tmp_path):
    vorlage = planer._CODE.findall(STATUS)[0][2]
    stuecke = [("zitat", "Debian-Version: 13")]
    assert selbstpruefung.fehlende(stuecke, [vorlage], "bash") == []
    assert selbstpruefung.fehlende(stuecke, [vorlage]) == [("zitat", "Debian-Version: 13", 0)]
    w = _wurzel(tmp_path)
    assert abnahmetest.vorlage_fuer(w) is abnahmetest.AUFTRAG_TEST_BASH
    assert abnahmetest.vorlage_fuer(tmp_path) is abnahmetest.AUFTRAG_TEST


# --- (2) ein ganzer Lauf --------------------------------------------------------------------------------------------

class _Sitzung:
    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@MIT_BASH
def test_ein_ganzer_lauf_in_bash(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)
    (w / ORT).parent.mkdir(parents=True)
    (w / ORT).write_text(AUFTRAG, encoding="utf-8")
    vorgaben, anfragen, vorlagen = planer.vorgaben(BASH), [], [STATUS, START]

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        for was in ("runde", "vorlage", "schnitt", "fokus"):
            if text.startswith(vorgaben[was]):
                anfragen.append(was)
                antwort = vorlagen.pop(0) if was == "vorlage" else {"schnitt": SCHNITT, "fokus": FOKUS}[was]
                return SimpleNamespace(text=antwort, prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0,
                                       erzeugen_s=0.0)
        raise AssertionError(text[:120])

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe, "bash").abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(TESTS[stufe], encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    code, meldung = planer.lauf(w, ORT)
    assert code == 0, meldung
    assert anfragen == ["schnitt", "vorlage", "vorlage", "fokus"]
    plan = (w / PLAN).read_text(encoding="utf-8")
    assert "neu: src/status.sh\n" in plan and "aendern: src/debian-assistent.sh\nfunktion: start\n" in plan
    assert (w / "src" / "debian-assistent.sh").read_text(encoding="utf-8") == EINSTIEG, "Das Repo bleibt, wie es ist."
