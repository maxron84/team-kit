"""Abnahme K31, Stufe 21: werkbank.py plan <auftrag> ruft planer.lauf im aktuellen Ordner: die Meldung auf stdout bei
0, sonst auf stderr mit dem Code; PlanFalsch Exit 3, LM Studio Exit 4, OSError Exit 1, Strg+C Exit 130."""
import pytest

import lmsteuerung
import planer
import werkbank


def test_lauf_im_aktuellen_ordner(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    gesehen = []
    monkeypatch.setattr(planer, "lauf", lambda wurzel, auftrag: gesehen.append((wurzel, auftrag)) or (0, "Plan da"))
    assert werkbank.main(["plan", "plans/team-kaskade-20-x/auftrag.md"]) == 0
    assert gesehen[0][0].resolve() == tmp_path.resolve() and gesehen[0][1] == "plans/team-kaskade-20-x/auftrag.md"
    assert "Plan da" in capsys.readouterr().out


def test_code_6_auf_stderr(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(planer, "lauf", lambda wurzel, auftrag: (6, "Schnitt nicht in Form"))
    assert werkbank.main(["plan", "a"]) == 6
    assert "Schnitt nicht in Form" in capsys.readouterr().err


@pytest.mark.parametrize("fehler, code, text", [
    (planer.PlanFalsch("den Plan gibt es schon"), 3, "werkbank: plan: den Plan gibt es schon"),
    (lmsteuerung.LmStudioFehler("weg"), 4, "werkbank: plan: LM Studio: weg"),
    (PermissionError("gesperrt"), 1, "werkbank: plan: gesperrt"),
    (KeyboardInterrupt(), 130, ""),
])
def test_fehler(tmp_path, monkeypatch, capsys, fehler, code, text):
    monkeypatch.chdir(tmp_path)

    def wirft(wurzel, auftrag):
        raise fehler

    monkeypatch.setattr(planer, "lauf", wirft)
    assert werkbank.main(["plan", "a"]) == code
    assert text in capsys.readouterr().err
