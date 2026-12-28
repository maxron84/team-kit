"""Abnahme K22, Stufe 1 (BL-25): Je Versuch prüft bau auch jede Testdatei unter tests/, die eine geänderte Datei
lädt (import <stamm>, from <stamm> import); rot geht als Grund in den nächsten Versuch. Unter tmp_path."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import bau
from modellwahl import MODELL_TURBO

ROT = {"code": 1, "gesammelt": 1}
GRUEN = {"code": 0, "ausgabe": "1 passed", "gesammelt": 1, "bestanden": 1, "gescheitert": 0,
         "fehler": 0, "uebersprungen": 0}
LAEDT = {
    "test_a_import.py": "import rechner\n\n\ndef test_x():\n    assert rechner\n",
    "test_b_from.py": "from rechner import add\n\n\ndef test_x():\n    assert add\n",
    "test_c_paket.py": "from rechner.teil import f\n",
    "test_d_liste.py": "import os, rechner\n",
    "test_e_innen.py": "def test_x():\n    import rechner as r\n    assert r\n",
}
LAEDT_NICHT = {
    "test_f_aehnlich.py": "import rechnerei\nfrom rechnerei import add\n",
    "test_g_text.py": "TEXT = 'import rechner'\n# from rechner import add\n",
    "test_h_anderes.py": "import bausteine\n",
    "hilfe_rechner.py": "import rechner\n",
}


class _Halt(Exception):
    """Der Versuch ist grün bis vor den Commit gekommen."""


def _halt():
    raise _Halt


def _dateien(wurzel, inhalte):
    (Path(wurzel) / "tests").mkdir(exist_ok=True)
    for name, inhalt in inhalte.items():
        (Path(wurzel) / "tests" / name).write_text(inhalt, encoding="utf-8")


def _lauf(wurzel, aendern):
    return SimpleNamespace(wurzel=Path(wurzel), aendern=list(aendern), neu=[], ziele=["tests/test_neu.py"],
                           diff=lambda: "", fremd_bewegt=_halt, modell=MODELL_TURBO, modelle=[MODELL_TURBO])


@pytest.fixture
def versuch(monkeypatch):
    """Ein Versuch ohne Modell; jeder Lauf über pruefe wird mitgeschrieben."""
    laeufe = []
    antwort = {"code": 0, "ausgabe": "1 passed"}

    def pruefe(wurzel, befehl, frist_s, rein=True):
        laeufe.append(list(befehl))
        return antwort["code"], antwort["ausgabe"], 0.1

    def voll(wurzel, stack="python"):  # Welle S98 (Kit-BL-697): einmal, erst nach der grünen Abnahme
        laeufe.append(["voll"])
        return 0, "1 passed", 0.1

    monkeypatch.setattr(bau.lmrest, "auftrag",
                        lambda *a, **k: SimpleNamespace(text="", ausgabe_token=1, stopgrund="stop"))
    monkeypatch.setattr(bau.aenderung, "lies", lambda text: [])
    monkeypatch.setattr(bau.aenderung, "wende_an", lambda *a: None)
    monkeypatch.setattr(bau.bausteine, "abnahme", lambda wurzel, ziele, *_, **__: dict(GRUEN))
    monkeypatch.setattr(bau.bausteine, "smoke_test", voll)
    monkeypatch.setattr(bau.bausteine, "pruefe", pruefe)
    return laeufe, antwort


def test_ladende_testdateien_kommen_dazu(tmp_path):
    _dateien(tmp_path, {**LAEDT, **LAEDT_NICHT})
    assert bau._tests_der_aenderung(tmp_path, ["src/rechner.py"]) == [f"tests/{n}" for n in sorted(LAEDT)]


def test_eigene_testdatei_zuerst_und_ohne_doppel(tmp_path):
    _dateien(tmp_path, {"test_rechner.py": "import rechner\n", "test_a_import.py": LAEDT["test_a_import.py"]})
    assert bau._tests_der_aenderung(tmp_path, ["src/rechner.py", "tests/test_a_import.py"]) == [
        "tests/test_rechner.py", "tests/test_a_import.py"]


def test_nur_geaenderte_tests_laden_nichts_dazu(tmp_path):
    _dateien(tmp_path, LAEDT)
    assert bau._tests_der_aenderung(tmp_path, ["tests/test_a_import.py"]) == ["tests/test_a_import.py"]


def test_ohne_tests_ordner_leer(tmp_path):
    assert bau._tests_der_aenderung(tmp_path, ["src/rechner.py"]) == []


def test_unlesbare_testdatei_zaehlt_nicht(tmp_path):
    _dateien(tmp_path, {"test_a_import.py": LAEDT["test_a_import.py"]})
    (tmp_path / "tests" / "test_kaputt.py").write_bytes(b"import rechner\n\xff\xfe\n")
    assert bau._tests_der_aenderung(tmp_path, ["src/rechner.py"]) == ["tests/test_a_import.py"]


def test_versuch_prueft_die_ladenden_testdateien(tmp_path, versuch):
    laeufe, _ = versuch
    _dateien(tmp_path, {**LAEDT, **LAEDT_NICHT})
    with pytest.raises(_Halt):
        bau._versuch(_lauf(tmp_path, ["src/rechner.py"]), bau._Versuch(1, None), "t", ROT, "u")
    assert len(laeufe) == 2 and laeufe[1] == ["voll"]  # Welle S98 (Kit-BL-697): danach die volle Suite
    assert laeufe[0][:4] == [sys.executable, "-m", "pytest", "-q"]
    assert [Path(t).as_posix() for t in laeufe[0][4:]] == [f"tests/{n}" for n in sorted(LAEDT)]


def test_rot_in_einer_ladenden_datei_geht_in_den_naechsten_versuch(tmp_path, versuch):
    _, antwort = versuch
    antwort.update(code=1, ausgabe="FAILED tests/test_a_import.py::test_x - assert Rueckfall")
    _dateien(tmp_path, LAEDT)
    with pytest.raises((bau._Gescheitert, _Halt)) as fehler:
        bau._versuch(_lauf(tmp_path, ["src/rechner.py"]), bau._Versuch(1, None), "t", ROT, "u")
    assert fehler.type is bau._Gescheitert
    assert "FAILED tests/test_a_import.py::test_x - assert Rueckfall" in str(fehler.value)
