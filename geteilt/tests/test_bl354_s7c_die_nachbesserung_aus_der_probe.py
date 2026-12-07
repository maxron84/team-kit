#!/usr/bin/env python3
"""Skizze H, Welle S7c: die Nachbesserung aus der Probe an K44 — im Briefing und in der Installation.

DIE PROBE (2026-12-07)
    Der Berater schrieb in Cline mit dem lokalen Modell den Closeout von K44 neu, in einer Wegwerf-Kopie von `Feld H`.
    Der Ablauf bestand, keine Zahl war erfunden. Zwei Lücken gegen die Belege lagen an der Stütze `fakten` (Antwort 1
    übersah den zweiten Satz der Zeile Auftrag, Antwort 3 den Köder in der Klammer vor dem Schweregrad), und im ersten
    Versuch war Cline im falschen Ordner offen: Der Berater suchte K44 selbst und committete in einem anderen Repo.

WAS HIER GEPRUEFT WIRD
    (1) install --lokal legt das Briefing mit den Klarstellungen: jeder Satz der Zeile Auftrag ist ein Punkt, ein Fund
        steht mit seinem Angreifer, gearbeitet wird nur im Ordner des Projekts, Strg+C im Terminal des Beraters, und
        auch `aushaertung` und `abschluss` startet nur der Mensch (im ersten Versuch startete das Modell `abschluss`
        selbst, unter dem Briefing von `Feld H`).
    (2) In der Installation kennt der Vermittler den Ordner von Cline und hält ihn gegen das Projekt, und `fakten`
        zerlegt die Zeile Auftrag in Sätze.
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
import consultant
import fakten
daten = {"messages": [{"role": "system", "content": "<env>\n4. Working Directory: /anderswo\n</env>"}]}
print(consultant.cline_ordner(daten), consultant.gleicher_ordner("/anderswo", "."))
print(len(fakten.saetze("Erst das. Dann das.")))
'''


def test_briefing_vermittler_und_fakten_aus_der_probe(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    text = (ziel / ".clinerules" / "consultant.md").read_text(encoding="utf-8")
    for satz in ("1. Je Punkt der Zeile Auftrag (jeder ihrer Sätze ist einer)",
                 "3. Jeder Fund dieser Kaskade mit Status und Angreifer",
                 "- Du arbeitest nur in diesem Projekt",
                 "im Terminal des Beraters mit Strg+C",
                 "Rollen, `plan`, `aushaertung`, `abschluss`, `bau` und Loops startest du nicht"):
        assert satz in text, satz
    r = subprocess.run([sys.executable, "-c", PROBE], cwd=ziel, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0 and r.stdout.split("\n")[:2] == ["/anderswo False", "2"], r.stdout + r.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
