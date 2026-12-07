"""Abnahme K29, Stufe 22 (BL-36): Das Verb durchsicht ruft die Suche, durchsicht umbenennen das Umbenennen, je im
Arbeitsordner; die Meldung steht auf stdout, der Exit-Code ist der des Werkzeugs; DurchsichtFalsch ist Exit 3, LM
Studio Exit 4, OSError Exit 1, Strg+C Exit 130; ein anderes Wort ist ein Aufruffehler (Exit 2)."""
from pathlib import Path

import pytest

import durchsicht
import lmsteuerung
import werkbank


def test_verb_ruft_suche_und_umbenennen(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)
    aufrufe = []
    monkeypatch.setattr(durchsicht, "suche", lambda w: aufrufe.append(("suche", w)) or (6, "Durchsicht: 1 alte Namen"))
    monkeypatch.setattr(durchsicht, "umbenennen", lambda w: aufrufe.append(("umbenennen", w)) or (0, "Umbenennen: x"))
    assert werkbank.main(["durchsicht"]) == 6
    assert werkbank.main(["durchsicht", "umbenennen"]) == 0
    assert [a for a, _ in aufrufe] == ["suche", "umbenennen"]
    assert all(Path(w).resolve() == tmp_path.resolve() for _, w in aufrufe)
    aus = capsys.readouterr().out
    assert "Durchsicht: 1 alte Namen" in aus and "Umbenennen: x" in aus


def test_fehler_der_durchsicht(monkeypatch, capsys):
    def falsch(w):
        raise durchsicht.DurchsichtFalsch("offen: HM-3; erst Frank und Axel")

    def weg(w):
        raise lmsteuerung.LmStudioFehler("weg")

    def platte(w):
        raise OSError("Platte voll")

    def abbruch(w):
        raise KeyboardInterrupt

    monkeypatch.setattr(durchsicht, "umbenennen", falsch)
    assert werkbank.main(["durchsicht", "umbenennen"]) == 3
    assert "werkbank: durchsicht: offen: HM-3" in capsys.readouterr().err
    for ausnahme, code in ((weg, 4), (platte, 1), (abbruch, 130)):
        monkeypatch.setattr(durchsicht, "suche", ausnahme)
        assert werkbank.main(["durchsicht"]) == code


def test_anderes_wort_ist_ein_aufruffehler():
    with pytest.raises(SystemExit) as fehler:
        werkbank.main(["durchsicht", "loeschen"])
    assert fehler.value.code == 2
