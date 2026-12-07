#!/usr/bin/env python3
"""Skizze H, Welle S7d: die Zahlen in „Für Menschen“ — in der Installation.

DER ENTSCHEID (Owner, 2026-12-07, vor S7d)
    „Zahlen prüfen (Recommended)“: In der zweiten Probe an K44 schrieb das Modell in `abschluss --lokal` eine Zahl,
    die die Antworten nicht tragen (20,5 statt 27,5 Sekunden); die Prüfung kannte nur die Form. Jetzt prüft
    `abschluss` jede Zahl in „Für Menschen“ gegen die Antworten 1 bis 5 (Runden erlaubt, Zahlen über zwölf in
    Ziffern); passt eine nicht, folgt ein neuer Versuch mit dem Fehler, nach drei bleibt der Abschnitt offen.

WAS HIER GEPRUEFT WIRD
    install --lokal legt eine Werkbank, deren `abschluss` die Zahlen prüft und deren Vorgabe für das Modell Ziffern
    aus den Antworten verlangt; die Form für den Berater in `fakten` sagt dasselbe.
"""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

PROBE = r'''
import sys
sys.path.insert(0, "team/werkbank")
import abschluss
import fakten
print(abschluss.zahlenfehler("Die Bauschritte dauerten 20,5 Sekunden.", "Summe: 27,5 s"))
print(abschluss.zahlenfehler("Die Bauschritte dauerten 27,5 Sekunden.", "Summe: 27,5 s"))
print("Ziffern" in abschluss.AUFTRAG_MENSCHEN, "Ziffern" in fakten.FORM)
'''


def test_die_installation_prueft_die_zahlen_in_fuer_menschen(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    r = subprocess.run([sys.executable, "-c", PROBE], cwd=ziel, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.split("\n")[:3] == ["['Zahl 20,5 steht nicht in den Antworten 1 bis 5']", "[]", "True True"], \
        r.stdout + r.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
