"""Abnahme K30, Stufe 19 (BL-37): werkbank.py consultant ruft consultant.lauf mit dem aktuellen Ordner auf und gibt
dessen Exit-Code zurück; Exit 3 bei ConsultantFalsch, 4 bei LM Studio, 1 bei OSError (Port belegt), 130 bei Strg+C.
consultant.lauf als Attrappe."""
import pytest

import consultant
import lmsteuerung
import werkbank

FEHLER = [(consultant.ConsultantFalsch("x"), 3), (lmsteuerung.LmStudioFehler("x"), 4), (OSError("Port belegt"), 1),
          (KeyboardInterrupt(), 130)]


def test_verb_gibt_den_code_von_lauf(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    gesehen = []
    monkeypatch.setattr(consultant, "lauf", lambda wurzel: gesehen.append(wurzel) or (0, "consultant beendet"))
    assert werkbank.main(["consultant"]) == 0
    assert gesehen == [tmp_path] and "consultant beendet" in capsys.readouterr().out


@pytest.mark.parametrize("fehler, code", FEHLER)
def test_verb_fehler(monkeypatch, fehler, code):
    def lauf(wurzel):
        raise fehler

    monkeypatch.setattr(consultant, "lauf", lauf)
    assert werkbank.main(["consultant"]) == code
