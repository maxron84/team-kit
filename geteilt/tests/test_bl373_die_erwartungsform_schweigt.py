#!/usr/bin/env python3
"""BL-373: Der Hinweis aus `BL-289` traf jeden regelkonformen Fund aus dem
Loop-Sweep.

DER FELDBEFUND (`Feld I`, 2026-11-20)
    Vollautomatik, zwei Sweeps, drei Funde; vor den Frank-Laeufen meldete die
    Fix-Phase bei zwei von drei "Hinweis (sperrt nicht): Der Block nennt einen
    Testbefehl, zitiert aber keine Ausgabe. Ist er ausgefuehrt? ...". Beide
    Bloecke waren regelkonform: Der Befehl stand mit "Erwartung: 1 xfailed
    (nicht ausgefuehrt, Read-Only)" darin. Im Loop-Sweep darf das Red Team
    nicht ausfuehren - jeder Fund, der seinen Befehl nennt, bekam den Hinweis,
    und der Stakeholder las ihn als Warnung ueber den Lauf.

WAS GEBAUT IST
    Steht in der Zeile des Testbefehls oder in der folgenden "Erwartung",
    "erwartet", "soll rot" oder "nicht ausgefuehrt", entfaellt der Hinweis.
    In der folgenden Zeile zaehlt das Etikett eines Blockfelds nicht: Die
    Vorlage setzt das Feld `- **Erwartung**:` (das erwartete Verhalten des
    Produkts) direkt unter die Reproschritte - sonst entfiele der Hinweis
    gerade im Feldfall aus `BL-289`, wenn er in Vorlagenform dasteht. Die
    Faelle in `test_bl289` bleiben.
"""
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import kit_pfad

REPO_ROOT = Path(__file__).resolve().parents[2]

for _tools in (REPO_ROOT / "geteilt" / "tools", kit_pfad("tools")):
    if Path(_tools).is_dir():
        sys.path.insert(0, str(_tools))
        break
import beutebuch  # noqa: E402

BEUTEBUCH_PY = kit_pfad("tools", "beutebuch.py")

KOPF = "# Beutebuch\n\n## Funde\n\n"

# Der Feldfall, auf seine Form gebracht: der Reproducer-Befehl als Erwartung.
FELDFALL = """### HM-61 — Ein Pfad ohne Pruefung

- **Angreifer**: Harry
- **Schweregrad**: mittel
- **Status**: an Frank übergeben
- **Reproschritte**:
  1. `pruefe_kette()` mit einer leeren Kette aufrufen.
  5. Reproducer: `python -m pytest -q tests/test_hm61_leere_kette.py -rxX` — Erwartung: 1 xfailed (nicht ausgeführt, Read-Only).
- **Erwartung**: Die leere Kette wird abgelehnt.
- **Realität**: Sie geht durch.
- **Reproducer-Test**: `tests/test_hm61_leere_kette.py`

"""

BEFEHL = "`python -m pytest tests/test_hm1_grenze.py -q`"


def _block(schritt, naechste="- **Erwartung**: Die Grenze haelt."):
    return (f"### HM-1 — Grenze\n\n- **Status**: offen\n- **Reproschritte**:\n"
            f"  1. {schritt}\n{naechste}\n- **Realität**: Sie haelt nicht.\n"
            f"- **Reproducer-Test**: `tests/test_hm1_grenze.py`\n")


def _bl289(text):
    return [h for h in beutebuch.hinweise_text(text) if "Kit-BL-289" in h]


def test_der_feldfall_bekommt_keinen_hinweis(tmp_path):
    """Der Block aus `Feld I`, ueber denselben Weg wie in der Fix-Phase
    (`lint` mit Nummer). Vorher: der Hinweis aus BL-289."""
    buch = tmp_path / "beutebuch.md"
    buch.write_text(KOPF + FELDFALL, encoding="utf-8")
    r = subprocess.run([sys.executable, str(BEUTEBUCH_PY), "--pfad",
                        str(buch), "lint", "HM-61"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stderr
    assert "Kit-BL-289" not in r.stderr, (
        f"Ein regelkonformer Fund (der Befehl als Erwartung, nicht "
        f"ausgefuehrt) bekommt den Hinweis (BL-373):\n{r.stderr}")


@pytest.mark.parametrize("schritt, naechste", [
    (f"{BEFEHL} — Erwartung: 1 xfailed", None),
    (f"{BEFEHL} soll rot werden.", None),
    (f"{BEFEHL} — erwartet: rot.", None),
    (f"{BEFEHL} (nicht ausgeführt, Read-Only).", None),
    (f"{BEFEHL} (nicht ausgefuehrt).", None),
    (f"{BEFEHL}", "     Erwartung: rot, `strict=True`."),
    (f"{BEFEHL}", "- **Erwartung**: Der Befehl soll rot werden."),
], ids=["erwartung", "soll-rot", "erwartet", "nicht-ausgefuehrt",
        "nicht-ausgefuehrt-ascii", "folgezeile", "feld-mit-erwartungsform"])
def test_die_erwartungsform_schweigt(schritt, naechste):
    """Jedes der vier Worte, in der Zeile des Befehls oder in der folgenden.
    Vorher: der Hinweis in jedem Fall."""
    text = _block(schritt) if naechste is None else _block(schritt, naechste)
    assert _bl289(text) == [], (
        f"Der Befehl steht als Erwartung da und bekommt trotzdem den Hinweis "
        f"(BL-373):\n{text}")


def test_je_befehl_und_das_feld_der_vorlage_zaehlt_nicht():
    """Die Falle beim Bau: Unter den Reproschritten steht in der Vorlage das
    Feld `- **Erwartung**:` - das erwartete Verhalten des PRODUKTS, keine
    Erwartung an den Befehl. Der Feldfall aus BL-289 in Vorlagenform bleibt
    gemeldet. Geurteilt wird je Befehl: Ein zweiter Befehl, dessen Ergebnis
    behauptet wird, bleibt unbelegt, auch wenn der erste als Erwartung
    dasteht."""
    behauptet = _block(f"{BEFEHL} zeigt den roten Fall.")
    assert _bl289(behauptet), (
        f"Der Feldfall aus BL-289 in Vorlagenform bekommt keinen Hinweis mehr "
        f"- das Etikett des Felds Erwartung zaehlt als Erwartungsform."
        f"\n{behauptet}")
    zwei = _block(f"{BEFEHL} — Erwartung: rot (nicht ausgeführt).",
                  "  2. `pytest tests/test_hm1_zwei.py` zeigt den roten Fall.\n"
                  "- **Erwartung**: Die Grenze haelt.")
    assert beutebuch.unbelegte_testbefehle(zwei) == [
        "pytest tests/test_hm1_zwei.py"], beutebuch.unbelegte_testbefehle(zwei)
    assert _bl289(zwei), zwei


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
