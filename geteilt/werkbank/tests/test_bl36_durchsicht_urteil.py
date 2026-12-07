"""Abnahme K29, Stufe 18 (BL-36): Eine Funktion, die nur Tests nennen, beurteilt das lokale Modell: urteil_text baut
den Auftrag mit der Funktion und den Testzeilen, lies_urteil nimmt TOT oder GEBRAUCHT aus der ersten Zeile, urteile
fragt je Funktion über sweep.suche und schreibt je Versuch eine Zeile ins Protokoll. Sitzung und Modell sind
Attrappen."""
import os
from types import SimpleNamespace

import durchsicht
import protokoll

QUELLE = 'def nur_test(x):\n    """Hilfe."""\n    return x\n\n\ndef andere():\n    pass\n'
TEST = "import a\n\n\ndef test_x():\n    assert a.nur_test(1) == 1\n    y = 2\n"


def test_urteil_text():
    text = durchsicht.urteil_text("src/a.py", "nur_test", QUELLE, [("tests/test_a.py", TEST)])
    assert text.startswith(durchsicht.URTEIL + "\n\n=== FUNKTION nur_test IN src/a.py ===\n")
    assert 'def nur_test(x):\n    """Hilfe."""\n    return x\n' in text and "def andere" not in text
    assert "=== tests/test_a.py ===\n" in text and "    assert a.nur_test(1) == 1\n" in text and "y = 2" not in text


def test_lies_urteil():
    assert durchsicht.lies_urteil("\n**TOT**: Nur Tests halten sie.\nmehr") == ("TOT", "Nur Tests halten sie.")
    assert durchsicht.lies_urteil("gebraucht - Hilfe der Tests.") == ("GEBRAUCHT", "Hilfe der Tests.")
    assert durchsicht.lies_urteil("Vielleicht.") == ("unklar", "Vielleicht.")
    assert durchsicht.lies_urteil("") == ("unklar", "")


def test_urteile_je_funktion_mit_protokoll(monkeypatch):
    geladen = []

    class Sitzung:
        def modell(self, schluessel):
            geladen.append(schluessel)
            return 0.5

    erg = SimpleNamespace(text="GEBRAUCHT: Hilfe der Tests.", einlesen_s=1.0, erzeugen_s=2.0, prompt_token=10,
                          ausgabe_token=5, denk_token=1)
    monkeypatch.setattr(durchsicht.sweep, "suche", lambda url, modell, text: [(erg, "", 1.5)])
    texte = [("src/a.py", QUELLE), ("tests/test_a.py", TEST)]
    liste = durchsicht.urteile("http://x", Sitzung(), [("src/a.py", "nur_test", ["tests/test_a.py"])], texte)
    assert liste == [("src/a.py", "nur_test", ["tests/test_a.py"], "GEBRAUCHT", "Hilfe der Tests.")]
    assert len(geladen) == 1
    (zeile,) = protokoll.lies(os.environ["WERKBANK_NOTIZEN"])
    assert (zeile["art"], zeile["quelle"], zeile["laden_s"], zeile["ergebnis"]) == (
        "durchsicht", "durchsicht#nur_test", 0.5, "ok")


def test_urteile_ohne_antwort_unklar(monkeypatch):
    class Sitzung:
        def modell(self, schluessel):
            return 0.0

    monkeypatch.setattr(durchsicht.sweep, "suche",
                        lambda url, modell, text: [(None, "Antwort unbrauchbar: leere Antwort", 1.0)])
    texte = [("src/a.py", QUELLE), ("tests/test_a.py", TEST)]
    liste = durchsicht.urteile("http://x", Sitzung(), [("src/a.py", "nur_test", ["tests/test_a.py"])], texte)
    assert liste == [("src/a.py", "nur_test", ["tests/test_a.py"], "unklar", "Antwort unbrauchbar: leere Antwort")]
