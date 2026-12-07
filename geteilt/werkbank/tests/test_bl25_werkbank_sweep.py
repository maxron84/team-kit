"""Abnahme K23, Stufe 7 (BL-25): Die Verben harry und marv rufen sweep.sweep im aktuellen Ordner, mit --plan und
--von; Exit 3, 4 und 130 wie bei frank. sweep.sweep ist eine Attrappe."""
import os
from pathlib import Path

import lmsteuerung
import sweep
import werkbank


def _attrappe(monkeypatch, ergebnis=(0, "Harry lokal: fertig"), fehler=None):
    aufrufe = []

    def lauf(wurzel, rolle, plan=None, von=None):
        aufrufe.append((wurzel, rolle, plan, von))
        if fehler is not None:
            raise fehler
        return ergebnis
    monkeypatch.setattr(sweep, "sweep", lauf)
    return aufrufe


def test_harry_ohne_schalter(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    aufrufe = _attrappe(monkeypatch)
    assert werkbank.main(["harry"]) == 0
    assert aufrufe == [(Path(os.getcwd()), "harry", None, None)]
    assert "Harry lokal: fertig" in capsys.readouterr().out


def test_marv_mit_plan_und_stand(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    aufrufe = _attrappe(monkeypatch, (0, "Marv lokal: fertig"))
    assert werkbank.main(["marv", "--plan", "plans/p.md", "--von", "abc1234"]) == 0
    assert aufrufe == [(Path(os.getcwd()), "marv", "plans/p.md", "abc1234")]


def test_code_des_laufs_kommt_durch(monkeypatch, capsys):
    _attrappe(monkeypatch, (4, "Harry lokal: Halt bei Punkt 2 von 3, LM Studio nicht erreichbar"))
    assert werkbank.main(["harry"]) == 4
    assert "Halt bei Punkt 2 von 3" in capsys.readouterr().err


def test_falsch_exit_3(monkeypatch, capsys):
    _attrappe(monkeypatch, fehler=sweep.SweepFalsch("Baum nicht sauber: erst committen oder aufräumen"))
    assert werkbank.main(["marv"]) == 3
    assert "werkbank: marv: Baum nicht sauber" in capsys.readouterr().err


def test_lm_studio_exit_4(monkeypatch, capsys):
    _attrappe(monkeypatch, fehler=lmsteuerung.LmStudioFehler("Sperre belegt"))
    assert werkbank.main(["harry"]) == 4
    assert "werkbank: harry: LM Studio: Sperre belegt" in capsys.readouterr().err


def test_strg_c_exit_130(monkeypatch):
    _attrappe(monkeypatch, fehler=KeyboardInterrupt())
    assert werkbank.main(["harry"]) == 130
