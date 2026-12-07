"""HM-53: Die Abnahme-Ausgabe ist Klartext, auch wenn die Umgebung des Anwenders Farbe erzwingt."""
from pathlib import Path

import pytest

import bausteine

ROT = 'def test_rot():\n    assert "a" == "b", "Meldung"\n'


@pytest.mark.parametrize("name,wert", [("FORCE_COLOR", "1"), ("PY_COLORS", "1"), ("PYTEST_ADDOPTS", "--color=yes")])
def test_abnahme_ohne_farbcodes(tmp_path, monkeypatch, name, wert):
    monkeypatch.setenv(name, wert)
    monkeypatch.delenv("NO_COLOR", raising=False)
    pfad = Path(tmp_path) / "tests" / "test_rot.py"
    pfad.parent.mkdir(parents=True)
    pfad.write_text(ROT, encoding="utf-8")
    erg = bausteine.abnahme(tmp_path, ["tests/test_rot.py"])
    assert erg["code"] == 1
    assert "Meldung" in erg["ausgabe"]
    assert "\x1b[" not in erg["ausgabe"]


def test_rein_entfernt_farbvariablen_smoke_behaelt_sie(monkeypatch):
    for n in ("FORCE_COLOR", "PY_COLORS", "PYTEST_ADDOPTS"):
        monkeypatch.setenv(n, "1")
    rein = bausteine._umgebung(rein=True)
    assert not {"FORCE_COLOR", "PY_COLORS", "PYTEST_ADDOPTS"} & set(rein)
    assert "FORCE_COLOR" in bausteine._umgebung(rein=False)
