"""Welle S35 (Kit-BL-464 bis Kit-BL-467): Was Kaskade 5 in `Feld K` zeigte. Der Owner: „Bitte den neuesten Verlauf
untersuchen.“ Die Kaskade lief glatt durch (S32 bis S34 griffen); vier Kleinigkeiten blieben:

(1) BL-464: Nach dem Bau über die Werkbank mass niemand die volle Suite; `fakten` fand kein Log, und der Berater fuhr
    sie selbst. Die Vollautomatik fährt sie jetzt am Ende der Bauphase, wenn Ralph über ein Programm lief (das Verhalten
    prüft `geteilt/tests/test_bl232_verifikation_waechst_mit.py`; hier der Text beider Bahnen).
(2) BL-465: Das Briefing ließ den Berater nach jedem Befehlsblock „danach … werkbank.py consultant“ sagen; seit S28
    startet ihn die nächste Nachricht im Terminal. Den Befehl nennt er nur noch für „Aborted“.
(3) BL-466: Der Berater schrieb „Ich habe ihn committet“, der Auftrag lag aber offen. Die Zeile für den Menschen holt er
    mit `stand` direkt davor, und dass etwas committet ist, sagt er erst, wenn `git` es zeigt.
(4) BL-467: Auf „Exit 46“ am Ende der Sequenz suchte er anderthalb Minuten nach einem Fehler; es ist der normale Gang
    (der Abschluss legt die Fragen an).
"""
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parents[3]


def _lies(*teile):
    pfad = WURZEL.joinpath(*teile)
    if not pfad.is_file():
        pytest.skip(f"{pfad.name} liegt hier nicht (Installation des Projekts)")
    return pfad.read_text(encoding="utf-8-sig")


def test_die_volle_suite_nach_dem_bau_der_werkbank_in_beiden_bahnen():
    bash = _lies("bash", "entry", "vollautomatik.sh")
    pwsh = _lies("pwsh", "entry", "vollautomatik.ps1")
    assert ('elif [ "$phase" = "Bauphase" ] && team_weg_ist_programm ralph; then\n'
            '        grund="die Werkbank prüfte jede Stufe nur mit den Tests der Änderung, Kit-BL-464"') in bash
    assert ("} elseif ($Phase -eq 'Bauphase' -and (team_weg_ist_programm 'ralph')) {\n"
            '        $grund = "die Werkbank prüfte jede Stufe nur mit den Tests der Änderung, Kit-BL-464"') in pwsh


def test_das_briefing_sagt_es():
    text = " ".join(_lies("bootstrap", "consultant.md").split())
    assert ("danach in Cline „Weiter mit K<N>.“ mit den Exit-Zahlen. Seine Nachricht startet dich selbst wieder im "
            "Terminal; `{{PYTHON}} team/werkbank/werkbank.py consultant` nennst du nur für den Fall, dass Cline "
            "„Aborted“ zeigt.") in text
    assert "die Befehle fahren, danach `{{PYTHON}} team/werkbank/werkbank.py consultant`" not in text
    assert "Du fährst `stand` dafür direkt davor, nie aus dem Gedächtnis" in text
    assert "Dass etwas committet ist, sagst du erst, wenn die Ausgabe von `git` es zeigt." in text
    assert ("am Ende der Sequenz kommt das als Exit 46 an, der normale Gang und kein Halt: gleich `fakten`, nichts "
            "weiter suchen.") in text
    assert "im Terminal des Beraters mit Strg+C" in text, "der Satz aus S7c bleibt"
