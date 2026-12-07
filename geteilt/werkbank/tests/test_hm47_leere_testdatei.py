"""HM-47: Exit 5 (nichts gesammelt) der Tests der geänderten Dateien ist kein Fehlschlag des Modells."""
import pytest

import bau
from test_bl22_schnell_je_versuch import ROT, _Halt, _lauf, _testdateien, versuch  # noqa: F401


def test_code_5_der_geaenderten_tests_ist_nicht_rot(tmp_path, versuch):
    _, antwort = versuch
    antwort.update(code=5, ausgabe="no tests ran")
    _testdateien(tmp_path, "test_rechner.py")
    with pytest.raises(_Halt):
        bau._versuch(_lauf(tmp_path, ["src/rechner.py"]), bau._Versuch(1, None), "t", ROT, "u")


def test_code_2_bleibt_rot(tmp_path, versuch):
    _, antwort = versuch
    antwort.update(code=2, ausgabe="interrupted")
    _testdateien(tmp_path, "test_rechner.py")
    with pytest.raises(bau._Gescheitert):
        bau._versuch(_lauf(tmp_path, ["src/rechner.py"]), bau._Versuch(1, None), "t", ROT, "u")
