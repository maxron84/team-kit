"""Abnahme K27, Stufe 2 (Lücke aus K26): Steht ein SEARCH-Teil nicht in der Datei, nennt der Grund die erste
abweichende Zeile gegen die ähnlichste Stelle (die meisten gleichen Zeilen, bei Gleichstand die erste), mit beiden
Zeilen in repr; hinter dem Dateiende steht (Dateiende); ohne ähnliche Stelle bleibt der alte Satz."""
import pytest

import aenderung

AUFRAEUMEN = ("    def _aufraeumen(self):\n"
              "        for schluessel in list(self.benutzt):\n"
              "            try:\n"
              "                entladen(self.lms, schluessel)\n"
              "            except LmStudioFehler:\n"
              "                pass\n")


def test_erste_abweichung_an_der_aehnlichsten_stelle():
    assert aenderung.erste_abweichung("a\nb\nc\nd\n", "b\nX\nd\n") == (2, "X", 3, "c")
    falsch = AUFRAEUMEN.replace("entladen(self.lms, schluessel)", "entladen(self.lms, anderes)")
    datei = "import os\n\n\n" + AUFRAEUMEN
    assert aenderung.erste_abweichung(datei, falsch) == (
        4, "                entladen(self.lms, anderes)", 7, "                entladen(self.lms, schluessel)")


def test_gleichstand_dateiende_und_keine_stelle():
    assert aenderung.erste_abweichung("x\ny\nx\nz\n", "x\nQ\n") == (2, "Q", 2, "y")
    assert aenderung.erste_abweichung("a\nb\n", "a\nb\nc\n") == (3, "c", 3, None)
    assert aenderung.erste_abweichung("a\nb\n", "  a\n  b\n") is None


def test_grund_nennt_beide_zeilen():
    text = aenderung.abweichung_text("eins\nzwei\ndrei\n", "eins\nzwo\ndrei\n")
    assert text == ("SEARCH-Teil steht so nicht in der Datei; erste Abweichung in Zeile 2 des SEARCH-Teils: "
                    "'zwo', in der Datei Zeile 2: 'zwei'")
    assert aenderung.abweichung_text("a\n", "a\nb\n").endswith("in der Datei Zeile 2: (Dateiende)")
    assert aenderung.abweichung_text("a\n", "q\n") == "SEARCH-Teil steht so nicht in der Datei"
    lang = aenderung.abweichung_text("x\n" + "y" * 300 + "\n", "x\n" + "z" * 300 + "\n")
    assert "'" + "z" * 120 + "'" in lang and "z" * 121 not in lang and "y" * 121 not in lang


def test_wende_an_nennt_die_abweichung(tmp_path):
    (tmp_path / "m.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    block = aenderung.Block(1, "m.py", "def f():\n    return 2\n", "def f():\n    return 3\n")
    with pytest.raises(aenderung.Unbrauchbar) as fehler:
        aenderung.wende_an(tmp_path, [block], ["m.py"], [])
    assert str(fehler.value) == ("Block 1 (m.py): SEARCH-Teil steht so nicht in der Datei; erste Abweichung in Zeile "
                                 "2 des SEARCH-Teils: '    return 2', in der Datei Zeile 2: '    return 1'")
    assert (tmp_path / "m.py").read_text(encoding="utf-8") == "def f():\n    return 1\n"
