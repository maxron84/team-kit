#!/usr/bin/env python3
"""Der Windows-Nachweis wird vorgelegt, sobald der Kit-Klon auf Windows läuft.

WUNSCH DES OWNERS (2026-12-04): Die Befehle für die pwsh-Sitzung werden
vermerkt und automatisch wieder vorgelegt, sobald der Klon auf der
Windows-Maschine wieder läuft.

WARUM EINE EIGENE DATEI. Gebaut wird auf einer Linux-Maschine ohne pwsh. Was
eine Welle nur blind schreiben konnte, stand bis dahin in ihrer Übergabe unter
**Nachweis** — verteilt auf drei Dateien, die der letzte Bau-Commit ihrer
Übergabe löscht, womöglich bevor Windows gelaufen ist. `plans/windows-nachweis.md`
sammelt es samt Befehlen. Ein `SessionStart`-Hook in `.claude/settings.json`
meldet die offenen Punkte, wenn eine Claude-Code-Sitzung im Windows-Klon
startet, und gibt Claude auf, die Befehle vorzulegen.

WAS HIER GEPRÜFT WIRD:
  * Der Hook, gefahren mit genau dem Befehl aus der settings.json: unter
    Windows (`OS=Windows_NT` — Git Bash erbt die Variable aus Windows) mit
    offenen Punkten gültiges JSON mit ihrer Zahl, und was der Owner
    zurückgestellt hat (`- [-]`), zählt nicht; ohne offenen Punkt, ohne
    Liste und auf jedem anderen System kein Zeichen und Exit 0. Ein Hook, der
    still nichts tut, wäre schlimmer als keiner: Er gäbe eine Gewissheit, die
    er nicht hält.
  * Der Befehl ist reines ASCII. Er läuft unter Windows durch Git Bash, und
    ein Umlaut im Argument ist dort eine Frage der Codepage.
  * Die Liste: Jede Datei, jedes Skript und jeder Testfall, den sie nennt,
    liegt im Kit. Ein umbenannter Test machte aus einem Befehl einen, der auf
    Windows ins Leere läuft — und das fiele erst dort auf. Nennt sie keinen
    Testfall des Kits (der Punkt der Werkbank aus Skizze H nennt nur Fälle aus
    `Feld H`), ist das erlaubt; jede Nennung der Form `test_bl<N>_…::fall`
    muss das Muster aber treffen — sonst prüfte der Test still nichts.

Nur im Kit: In einer Installation gibt es weder die Liste noch den Hook.
"""
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

import conftest

WURZEL = Path(__file__).resolve().parents[2]
EINSTELLUNGEN = WURZEL / ".claude" / "settings.json"
LISTE = WURZEL / "plans" / "windows-nachweis.md"
TESTS = WURZEL / "geteilt" / "tests"
WERKBANK_TESTS = WURZEL / "geteilt" / "werkbank" / "tests"

pytestmark = pytest.mark.skipif(
    not (WURZEL / "geteilt" / "kit-readme-pruefen.py").is_file(),
    reason="Liste und Hook liegen nur im Kit-Repo, nicht in der Installation")

PROBE = """# Windows-Nachweis

- [ ] `BL-1` — offen
  zweite Zeile desselben Punkts
- [x] `BL-2` — belegt 2026-12-05
- [ ] `BL-3` — offen
- [-] `BL-4` — zurückgestellt 2026-12-29
"""


def _hook_befehl():
    assert EINSTELLUNGEN.is_file(), (
        ".claude/settings.json fehlt — keine Windows-Sitzung legt den "
        "Nachweis vor.")
    einstellungen = json.loads(EINSTELLUNGEN.read_text(encoding="utf-8"))
    befehle = [h["command"]
               for eintrag in einstellungen.get("hooks", {}).get("SessionStart", [])
               for h in eintrag.get("hooks", [])
               if h.get("type") == "command"]
    assert len(befehle) == 1, f"genau ein SessionStart-Befehl erwartet: {befehle}"
    return befehle[0]


def _projekt(tmp_path, text):
    if text is not None:
        (tmp_path / "plans").mkdir()
        (tmp_path / "plans" / "windows-nachweis.md").write_text(
            text, encoding="utf-8")
    return tmp_path


def _fahre(projekt, os_wert):
    befehl = _hook_befehl()
    conftest.verlange_bash()
    umgebung = {k: v for k, v in os.environ.items() if k != "OS"}
    if os_wert:
        umgebung["OS"] = os_wert
    umgebung["CLAUDE_PROJECT_DIR"] = str(projekt)
    return subprocess.run([conftest.BASH, "-c", befehl], cwd=projekt,
                          env=umgebung, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=30)


# --- Der Hook -----------------------------------------------------------------

def test_der_hook_steht_in_der_settings_json():
    befehl = _hook_befehl()
    assert "plans/windows-nachweis.md" in befehl, befehl
    assert befehl.isascii(), (
        "Der Hook-Befehl laeuft unter Windows durch Git Bash; ein Zeichen "
        "ausserhalb von ASCII haengt dort an der Codepage.")


def test_unter_windows_mit_offenen_punkten_legt_er_vor(tmp_path):
    r = _fahre(_projekt(tmp_path, PROBE), "Windows_NT")
    assert r.returncode == 0, r.stderr
    antwort = json.loads(r.stdout)
    assert "offen: 2" in antwort["systemMessage"], antwort
    assert "plans/windows-nachweis.md" in antwort["systemMessage"], antwort
    eigen = antwort["hookSpecificOutput"]
    assert eigen["hookEventName"] == "SessionStart", eigen
    assert "plans/windows-nachweis.md" in eigen["additionalContext"], eigen
    assert "Befehle" in eigen["additionalContext"], eigen


@pytest.mark.parametrize("text", [None, PROBE.replace("- [ ]", "- [x]")],
                         ids=["ohne_liste", "alles_belegt"])
def test_unter_windows_ohne_offenen_punkt_schweigt_er(tmp_path, text):
    r = _fahre(_projekt(tmp_path, text), "Windows_NT")
    assert (r.returncode, r.stdout, r.stderr) == (0, "", ""), r


def test_ausserhalb_von_windows_schweigt_er(tmp_path):
    r = _fahre(_projekt(tmp_path, PROBE), None)
    assert (r.returncode, r.stdout, r.stderr) == (0, "", ""), r


# --- Die Liste ----------------------------------------------------------------

def _liste():
    assert LISTE.is_file(), (
        "plans/windows-nachweis.md fehlt — der Hook haette nichts vorzulegen.")
    return LISTE.read_text(encoding="utf-8")


def test_jeder_genannte_pfad_liegt_im_kit():
    text = _liste()
    pfade = set(re.findall(
        r"\b(?:geteilt|pwsh|bash)/[\w./-]+\.(?:py|ps1|psm1|sh|cmd)\b", text))
    assert pfade, "Die Liste nennt keinen Befehl."
    fehlt = sorted(p for p in pfade if not (WURZEL / p).is_file())
    assert not fehlt, f"Die Liste nennt, was es im Kit nicht gibt: {fehlt}"


def test_jeder_genannte_testfall_liegt_im_kit():
    """Die Liste kuerzt Dateinamen ab (`test_bl359_…::test_name`); aufgeloest
    wird ueber die Nummer, der Fall ueber seine `def`-Zeile.

    Ohne Kit-Testfall ist die Liste erlaubt — nach einem abgeraeumten Lauf
    steht dort etwa nur der Punkt der Werkbank. Damit der Test dann nicht
    still nichts prueft, muss jede Nennung `test_bl<N>…::` das Muster der
    Faelle treffen: Eine Schreibweise, die es nicht liest, ist rot."""
    text = _liste()
    fehlt = []

    def dateien_zu(nummer):
        # Welle S33: Schritt 3 der Liste faehrt die Suite der Werkbank; auch ihre Faelle liegen im Kit.
        return [d for ordner in (TESTS, WERKBANK_TESTS) for d in ordner.glob(f"test_bl{nummer}_*.py")]

    for nummer in sorted(set(re.findall(r"\btest_bl(\d+)", text)), key=int):
        if not dateien_zu(nummer):
            fehlt.append(f"test_bl{nummer}_*.py")
    faelle = re.findall(r"\btest_bl(\d+)_[\w…]*?(?:\.py)?::(test_\w+)", text)
    nennungen = re.findall(r"\btest_bl\d+\S*?::", text)
    assert len(faelle) == len(nennungen), (
        f"Die Liste nennt {len(nennungen)} Testfall/-faelle, gelesen sind "
        f"{len(faelle)} — eine Schreibweise, die dieses Muster nicht trifft, "
        "prueft hier niemand: " + ", ".join(nennungen))
    for nummer, fall in faelle:
        dateien = dateien_zu(nummer)
        if not any(f"def {fall}(" in d.read_text(encoding="utf-8")
                   for d in dateien):
            fehlt.append(f"test_bl{nummer}_…::{fall}")
    assert not fehlt, f"Die Liste nennt Tests, die es nicht gibt: {fehlt}"
