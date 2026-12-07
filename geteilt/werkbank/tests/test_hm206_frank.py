"""HM-206 (Rest von HM-195, Closeout K31): attrappen zählt bei setattr mit gepunkteter Zeichenkette nur das Paar
(modul, name), wie der Docstring sagt; ein anderer Name desselben Moduls zählt nicht. HM-202 bleibt erfüllt."""
import frank

ORT = "- **Ort des Fixes**: `src/messkern.py` (`karte_name`)\n"


def _test(ziel, wert):
    return f"def test_x(monkeypatch):\n    monkeypatch.setattr({ziel!r}, {wert})\n"


def test_anderer_name_desselben_moduls_zaehlt_nicht():
    assert frank.attrappen(_test("messkern.Karte", "object"), ORT) == []


def test_der_genannte_name_zaehlt():
    assert frank.attrappen(_test("messkern.karte_name", "lambda: None"), ORT) == ["messkern.karte_name"]
    assert frank.attrappen(_test("paket.messkern.karte_name", "lambda: None"), ORT) == ["messkern.karte_name"]


def test_hm202_bleibt():
    assert frank.attrappen(_test("messkern.karte_name", "'fake'"), ORT) == ["messkern.karte_name"]
