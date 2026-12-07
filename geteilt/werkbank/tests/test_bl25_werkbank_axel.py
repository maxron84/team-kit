"""Abnahme K24, Stufe 16 (BL-25): Das Verb axel ruft axel.axel im aktuellen Ordner, mit oder ohne Nummer; Exit 3, 4,
1 und 130 wie bei frank, die Meldung auf stdout bei 0, sonst auf stderr. axel ist eine Attrappe."""
from pathlib import Path

import pytest

import axel
import frank
import lmsteuerung
import werkbank


def _axel(monkeypatch, ergebnis):
    aufrufe = []

    def lauf(wurzel, hm=None):
        aufrufe.append((wurzel, hm))
        if isinstance(ergebnis, BaseException):
            raise ergebnis
        return ergebnis
    monkeypatch.setattr(axel, "axel", lauf)
    return aufrufe


def test_axel_mit_und_ohne_nummer(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    aufrufe = _axel(monkeypatch, (0, "HM-7: Akte AX-1"))
    assert werkbank.main(["axel"]) == 0 and werkbank.main(["axel", "HM-7"]) == 0
    assert [hm for _, hm in aufrufe] == [None, "HM-7"]
    assert Path(aufrufe[0][0]).resolve() == tmp_path.resolve()
    assert "HM-7: Akte AX-1" in capsys.readouterr().out


@pytest.mark.parametrize("fehler, code", [(axel.AxelFalsch("Baum nicht sauber"), 3), (frank.FrankFalsch("x"), 3),
                                          (lmsteuerung.LmStudioFehler("weg"), 4), (OSError("platt"), 1),
                                          (KeyboardInterrupt(), 130)])
def test_exit_codes(monkeypatch, tmp_path, fehler, code):
    monkeypatch.chdir(tmp_path)
    _axel(monkeypatch, fehler)
    assert werkbank.main(["axel"]) == code


def test_exit_6_auf_stderr(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    _axel(monkeypatch, (6, "HM-7: keine Akte"))
    assert werkbank.main(["axel"]) == 6
    assert "HM-7: keine Akte" in capsys.readouterr().err
