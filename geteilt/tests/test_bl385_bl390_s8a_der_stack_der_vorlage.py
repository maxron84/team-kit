#!/usr/bin/env python3
"""Skizze H, Welle S8a (BL-385, BL-390): Die Vorlage von werkbank.toml gilt für bau, und sie nennt bash.

DER FUND (2026-12-08)
    Beim Lesen für S8a: install --lokal legt werkbank.toml aus der Vorlage, und die trägt stack = "python". wege.stack
    nahm ausdrücklich nur dart und flutter; ein ausdrückliches python endete mit „stack = python: erlaubt sind python,
    dart, flutter“, und bau mit Exit 3, bevor eine Stufe begann. Es hätte den ersten Bau jedes neuen Projekts
    getroffen, auch den von `Feld J`. Gekommen war es mit Welle S5a; bis dahin lief bau nur in `Feld H`, dessen
    werkbank.toml dem Projekt gehört.

WAS HIER GEPRUEFT WIRD
    In einer Installation mit --lokal liest die Werkbank den Stack aus der gelegten werkbank.toml als python, und
    der Kommentar der Vorlage nennt bash als Stack.
"""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

PROBE = "import sys; sys.path.insert(0, 'team/werkbank'); import wege; print(wege.stack('.'))"


def test_die_vorlage_von_werkbank_toml_gilt_fuer_bau(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    toml = (ziel / "werkbank.toml").read_text(encoding="utf-8")
    assert 'stack = "python"' in toml and "python (Vorgabe), bash, js, php, flutter, pwsh oder dart" in toml  # S75a, S84a, S113
    r = subprocess.run([sys.executable, "-c", PROBE], cwd=ziel, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0 and r.stdout.strip() == "python", r.stdout + r.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
