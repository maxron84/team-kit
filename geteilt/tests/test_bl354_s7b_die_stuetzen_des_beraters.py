#!/usr/bin/env python3
"""Skizze H, Welle S7b: die Stützen des Beraters ohne Modell und sein Briefing für Cline.

DER ENTSCHEID (Owner, 2026-12-07, vor S7b)
    „Kit-Fassung nach Feld H (Recommended)“: Das Briefing des Beraters kommt als eigene Fassung des Kits, aus
    `.clinerules/consultant.md` von `Feld H` übernommen und angepasst (Owner statt Name, die Pfade des Kits, die
    Stützen als `werkbank.py stand` und `werkbank.py fakten`); `install --lokal` legt sie, wenn sie fehlt.

WAS HIER GEPRUEFT WIRD
    (1) install --lokal legt `.clinerules/consultant.md`, gefüllt und ohne Platzhalter; ein Update lässt eine
        vorhandene Fassung stehen.
    (2) In der Installation: die Hilfe nennt `stand` und `fakten`, beide laufen ohne Modell.
"""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402
import test_bl354_s5d_die_werkzeuge_der_werkbank as h5d  # noqa: E402


def _briefing(ziel):
    return (ziel / ".clinerules" / "consultant.md").read_text(encoding="utf-8")


def test_lokal_legt_das_briefing_des_beraters_und_ein_update_laesst_es_stehen(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    text = _briefing(ziel)
    assert "{{" not in text, [z for z in text.splitlines() if "{{" in z][:3]
    for satz in ("python3 team/werkbank/werkbank.py stand", "team/werkbank/werkbank.py fakten <plan>",
                 "./architekt.sh abschluss <plan>", "Kit-Meldungen dieser Kaskade:", "## Antworten im Closeout",
                 "`src/` und `tests/` änderst du nie"):
        assert satz in text, satz
    assert "Max" not in text.split() and "Käfig" not in text
    (ziel / ".clinerules" / "consultant.md").write_text(text + "\nEigene Regel des Projekts.\n", encoding="utf-8")
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "Briefing angepasst")
    rc, aus = h5a._installiere(ziel, "--update", "--lokal")
    assert rc == 0, aus
    assert _briefing(ziel).endswith("Eigene Regel des Projekts.\n"), "Das Briefing gehört dem Projekt."
    assert ".clinerules/consultant.md liegt schon" in aus, aus[-1500:]


def test_die_stuetzen_laufen_in_der_installation_ohne_modell(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    werkbank = "team/werkbank/werkbank.py"
    r = h5d._werkbank(ziel, tmp_path, werkbank, "--hilfe")
    assert r.returncode == 0 and "\n  stand  " in r.stdout and "\n  fakten <plan>" in r.stdout, r.stdout[-800:]
    r = h5d._werkbank(ziel, tmp_path, werkbank, "stand")
    assert r.returncode == 0 and "Kein aktiver Plan einer Kaskade in .ralph-plan" in r.stdout, r.stdout + r.stderr
    r = h5d._werkbank(ziel, tmp_path, werkbank, "fakten", "plans/backlog.md")
    assert r.returncode == 2 and "Kein Plan einer Kaskade" in r.stdout, r.stdout + r.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
