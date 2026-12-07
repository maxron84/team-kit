#!/usr/bin/env python3
"""Skizze H, Welle S7a: der Berater (consultant) in der Werkbank des Kits — mit dem Vermittler, ohne Käfig.

DIE ENTSCHEIDE (Owner, 2026-12-07, vor S7)
    „Ohne Käfig“ — anders als empfohlen: consultant mit dem Vermittler (LM Studio, mit --entfernt OpenRouter) und
    die zwei Stützen ohne Modell ziehen ein, der Käfig bleibt in `Feld H`. „Nach dem Bau, an K44 (Recommended)“:
    Die Probe mit dem lokalen Modell folgt nach dem Bau. S7a bringt den Berater, S7b die Stützen.

WAS HIER GEPRUEFT WIRD
    (1) install --lokal legt consultant.py, keinen Käfig.
    (2) Durchs Programm, ohne Karte und ohne Netz: ohne LM Studio Exit 4, mit --entfernt ohne Schlüssel Exit 3;
        die Hilfe nennt den Berater und keinen Käfig.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402
import test_bl354_s5d_die_werkzeuge_der_werkbank as h5d  # noqa: E402


def test_lokal_legt_den_berater_ohne_kaefig(tmp_path):
    h5a._nur_im_kit()
    quelle = h5a._werkbank_quelle()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    werkbank = ziel / "team" / "werkbank"
    assert (werkbank / "consultant.py").read_bytes() == (quelle / "consultant.py").read_bytes()
    assert not (werkbank / "kaefig.py").exists(), "Der Käfig bleibt in Feld H."
    assert "team/werkbank/consultant.py" in (ziel / "team" / ".kit-stand").read_text(encoding="utf-8")


def test_ohne_lm_studio_endet_der_berater_mit_exit_4(tmp_path):
    repo = h5d._repo(tmp_path)
    r = h5d._verb(repo, tmp_path, "consultant")
    assert r.returncode == 4, r.stdout + r.stderr
    assert "werkbank: consultant: LM Studio:" in r.stderr, r.stderr
    assert "Käfig" not in r.stdout + r.stderr


def test_ueber_openrouter_ohne_schluessel_endet_er_mit_exit_3(tmp_path):
    repo = h5d._repo(tmp_path)
    r = h5d._verb(repo, tmp_path, "consultant", "--entfernt")
    assert r.returncode == 3, r.stdout + r.stderr
    assert "werkbank: consultant: OpenRouter:" in r.stderr and "OPENROUTER_API_KEY" in r.stderr, r.stderr


def test_die_hilfe_nennt_den_berater_ohne_kaefig(tmp_path):
    r = h5d._verb(tmp_path, tmp_path, "--hilfe")
    assert r.returncode == 0, r.stderr
    assert "  consultant                    Berater in Cline" in r.stdout and "Ohne Kaefig" in r.stdout
    assert "bubblewrap" not in r.stdout and "Kaefig (K42)" not in r.stdout


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
