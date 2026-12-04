#!/usr/bin/env python3
"""BL-349 und BL-350: `team-status.cmd` auf der pwsh-Bahn — eine stumme
Buchung und eine Hilfe mit drei Fehlern davor.

BL-349 (`Feld H`, 2026-10-26, win32/pwsh)
    Der Architekt buchte am Ende seiner ersten Planungssitzung wie verlangt
    (`BL-165`): `.\\team-status.cmd --architekt-abschluss 6.9315 produkt
    "<notiz>" --kaskade 1`. Erwartet war „Architekt-Zeile Kaskade 1
    (produkt) angelegt: 6.9315 USD (abo)" samt dem Hinweis aus `BL-252`; das
    Briefing laesst die Zeile lesen, weil sie die gebuchte Achse nennt
    (`BL-143`). Es kam nichts, Exit 0. Der Verteiler endet mit
    `exit (Status-ArchitektAbschluss $rest)`, und `exit (…)` nimmt ALLES, was
    die Funktion in den Ausgabestrom schreibt, als ihren Rueckgabewert —
    auch die Zeilen von `kosten.py`. Schrieb das Werkzeug auf stdout und
    endete rot, endete der Wrapper mit 0.

BL-350 (Beifang derselben Meldung)
    `--hilfe` druckte vor dem Hilfetext drei Fehler: Ein zitiertes
    Endezeichen beendete den Kommentarblock von `Status-Hilfe`, und die Reste
    der Zeilen liefen als Befehle. Die Gattung haelt `test_bl229` am
    Tokenstrom fest; hier steht der Fall am Wrapper.

WAS HIER GEFAHREN WIRD
    Der echte Wrapper in einer Wegwerf-Ablage, wie `test_bl143` sie baut —
    mit dem echten `kosten.py` oder einer Attrappe, die eine Zeile auf stdout
    schreibt und den Exit-Code waehlt. Nur pwsh: Die bash-Bahn druckt und
    endet richtig. Jeder Fall ueberspringt ohne pwsh UND in einer einbahnigen
    Ablage ohne `team-status.ps1`.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import entrypoint_pfad, kit_pfad, verlange_pwsh, werkzeug_wert

KOPF = "# datum | kaskade | usd | auth | domaene | rolle | notiz\n"
MELDUNG = "Architekt-Zeile Kaskade 1 (produkt) angelegt: 6.9315 USD (abo)"

# Schreibt je Aufruf eine Zeile auf stdout. Die Buchungsverben enden mit 3;
# beim Rollen-Abschluss bestehen beide Vorpruefungen und die erste Haelfte,
# die zweite (`ralph-abschluss`) lehnt mit 1 ab — der Fall nach BL-239.
ATTRAPPE = """import sys
verb = sys.argv[1] if len(sys.argv) > 1 else ""
pruefen = "--nur-pruefen" in sys.argv
print(f"Attrappe: {verb}{' (pruefen)' if pruefen else ''}", flush=True)
if verb in ("architekt-abschluss", "akteur-abschluss"):
    sys.exit(3)
if verb == "ralph-abschluss" and not pruefen:
    sys.exit(1)
sys.exit(0)
"""


def _ablage(tmp_path, werkzeug="team/tools/kosten.py"):
    verlange_pwsh()
    status = Path(entrypoint_pfad("team-status.ps1"))
    lib = Path(kit_pfad("lib.psm1"))
    if not status.is_file() or not lib.is_file():
        pytest.skip("team-status.ps1 liegt in dieser Ablage nicht "
                    "(einbahnig installiert)")
    (tmp_path / "team" / "tools").mkdir(parents=True)
    shutil.copy(kit_pfad("tools", "kosten.py"),
                tmp_path / "team" / "tools" / "kosten.py")
    (tmp_path / "team" / "tools" / "attrappe.py").write_text(
        ATTRAPPE, encoding="utf-8")
    shutil.copy(status, tmp_path / "team-status.ps1")
    shutil.copy(lib, tmp_path / "team" / "lib.psm1")
    # BL-113: PowerShell-Quelltext traegt ein BOM, auch als Fixture (BL-134).
    (tmp_path / "team.config.ps1").write_text(
        '$TEAM_BEUTEBUCH_TOOL = "' + werkzeug_wert("team/tools/beutebuch.py") + '"\n'
        '$TEAM_KOSTEN_TOOL = "' + werkzeug_wert(werkzeug) + '"\n'
        '$TEAM_DOMAENEN = "produkt"\n', encoding="utf-8-sig")
    (tmp_path / ".budget-ledger").write_text(KOPF, encoding="utf-8")
    (tmp_path / ".ralph-plan").write_text("plans/ralph-kaskade-1-produkt.md\n",
                                          encoding="utf-8")
    return tmp_path


def _status(ablage, *argumente):
    return subprocess.run(
        ["pwsh", "-NoProfile", "-NonInteractive", "-File", "./team-status.ps1",
         *argumente],
        cwd=ablage, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=180)


# --- BL-349: die Buchung meldet sich -----------------------------------------

@pytest.mark.parametrize("aufruf", [
    ("--architekt-abschluss", "6.9315", "produkt", "Sitzung A", "--kaskade", "1"),
    ("--akteur-abschluss", "architekt", "abo", "6.9315", "produkt", "Sitzung A",
     "--kaskade", "1"),
], ids=["architekt-abschluss", "akteur-abschluss"])
def test_die_buchung_druckt_zeile_und_hinweis(tmp_path, aufruf):
    """Der Feldfall: Die Zeile mit der gebuchten Achse und der Hinweis aus
    BL-252 stehen auf stdout. Vorher: Exit 0 ohne jede Ausgabe."""
    r = _status(_ablage(tmp_path), *aufruf)
    assert r.returncode == 0, r.stdout + r.stderr
    assert MELDUNG in r.stdout, (
        f"BL-349: Die Buchung meldet sich auf der pwsh-Bahn nicht — die "
        f"gebuchte Achse (BL-143) bleibt ungelesen.\nstdout: {r.stdout!r}\n"
        f"stderr: {r.stderr[-400:]}")
    assert "Kit-BL-252" in r.stdout, r.stdout


@pytest.mark.parametrize("aufruf", [
    ("--architekt-abschluss", "6.9315", "produkt"),
    ("--akteur-abschluss", "architekt", "abo", "6.9315", "produkt"),
], ids=["architekt-abschluss", "akteur-abschluss"])
def test_ein_rotes_werkzeug_mit_ausgabe_endet_rot(tmp_path, aufruf):
    """Die zweite Haelfte des Fundes: Schreibt das Werkzeug auf stdout und
    endet mit 3, endet der Wrapper mit 3 — nicht mit 0 (bei der Triage
    gemessen)."""
    r = _status(_ablage(tmp_path, "team/tools/attrappe.py"), *aufruf)
    assert r.returncode == 3, (
        f"BL-349: Exit {r.returncode} statt 3 — die Ausgabe des Werkzeugs "
        f"hat den Exit-Code verschluckt.\n{r.stdout}{r.stderr[-400:]}")
    assert f"Attrappe: {aufruf[0][2:]}" in r.stdout, r.stdout


def test_rollen_abschluss_mit_roter_zweiter_haelfte_endet_rot(tmp_path):
    """Beide Haelften bestehen die Vorpruefung (BL-239), die erste bucht,
    die zweite scheitert: Die erste Buchung steht schon auf dem Bildschirm,
    und der Exit-Code muss trotzdem rot sein. Vorher hergeleitet: 0."""
    r = _status(_ablage(tmp_path, "team/tools/attrappe.py"),
                "--rollen-abschluss", "1", "produkt", "Rollen", "Bau")
    assert r.returncode == 1, (
        f"BL-349: Exit {r.returncode} statt 1 — eine gescheiterte zweite "
        f"Haelfte sieht aus wie ein gelungener Abschluss.\n{r.stdout}"
        f"{r.stderr[-400:]}")
    assert "Attrappe: rollen-abschluss\n" in r.stdout, r.stdout
    assert "Attrappe: ralph-abschluss\n" in r.stdout, r.stdout


# --- BL-350: die Hilfe ohne Fehler davor -------------------------------------

def test_die_hilfe_druckt_nichts_auf_stderr(tmp_path):
    """Vorher: stdout trug die Hilfe vollstaendig, stderr begann mit
    „am: … team-status.ps1:534", Exit 0."""
    r = _status(_ablage(tmp_path), "--hilfe")
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.lstrip().startswith("team-status.ps1"), r.stdout[:200]
    assert r.stderr.strip() == "", (
        f"BL-350: --hilfe schreibt auf stderr — ein zitiertes Endezeichen im "
        f"Kommentarblock?\n{r.stderr[-600:]}")
