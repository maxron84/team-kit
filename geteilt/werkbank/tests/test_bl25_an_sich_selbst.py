"""Abnahme K22, Stufe 2 (BL-25): bausteine.abnahme nennt unter an_sich jeden Test, der an sich selbst scheitert:
Die innerste Stelle liegt in der Testdatei, und die Meldung ist keine Prüfung. Echte pytest-Läufe unter tmp_path."""
import pytest

import bausteine

KURZ_TYPFEHLER = ("tests\\test_x.py:3: in test_a\n    assert 'a' / 'b'\n"
                  "E   TypeError: unsupported operand type(s) for /: 'str' and 'str'\n")
KURZ_IM_CODE = ("tests\\test_x.py:4: in test_a\n    rechner.teile(1, 0)\nsrc\\rechner.py:2: in teile\n"
                "    return a / b\nE   ZeroDivisionError: division by zero\n")
KURZ_ABSOLUT = "C:\\Users\\x\\repo\\tests\\test_x.py:3: in test_a\n    f()\nE   NameError: name 'f' is not defined\n"
ECHT = {
    "test_assert.py": "def test_a():\n    assert 1 == 2\n",
    "test_raises.py": "import pytest\n\n\ndef test_a():\n    with pytest.raises(ValueError):\n        pass\n",
    "test_typfehler.py": "def test_a():\n    assert 'a' / 'b'\n",
    "test_bibliothek.py": "import json\n\n\ndef test_a():\n    assert json.loads('{')\n",
}


@pytest.fixture
def ordner(tmp_path):
    (tmp_path / "tests").mkdir()
    for name, inhalt in ECHT.items():
        (tmp_path / "tests" / name).write_text(inhalt, encoding="utf-8")
    return tmp_path


def test_ausnahme_in_der_testdatei_ist_an_sich_selbst():
    assert bausteine.an_sich_selbst(KURZ_TYPFEHLER, "TypeError: unsupported operand", ["tests/test_x.py"]) is True


def test_absoluter_pfad_zaehlt_auch():
    assert bausteine.an_sich_selbst(KURZ_ABSOLUT, "NameError: name 'f' is not defined", ["tests/test_x.py"]) is True


def test_ausnahme_im_geprueften_code_ist_rot():
    assert bausteine.an_sich_selbst(KURZ_IM_CODE, "ZeroDivisionError: division by zero", ["tests/test_x.py"]) is False


@pytest.mark.parametrize("nachricht", ["assert 1 == 2", "AssertionError: Grund", "Failed: DID NOT RAISE ValueError"])
def test_pruefungen_sind_nie_an_sich_selbst(nachricht):
    assert bausteine.an_sich_selbst(KURZ_TYPFEHLER, nachricht, ["tests/test_x.py"]) is False


def test_andere_testdatei_und_leere_ausgabe_zaehlen_nicht():
    assert bausteine.an_sich_selbst(KURZ_TYPFEHLER, "TypeError: x", ["tests/test_y.py"]) is False
    assert bausteine.an_sich_selbst("", "TypeError: x", ["tests/test_x.py"]) is False


@pytest.mark.parametrize("name, erwartet", [
    ("test_assert.py", []),
    ("test_raises.py", []),
    ("test_typfehler.py", ["test_a: TypeError: unsupported operand type(s) for /: 'str' and 'str'"]),
])
def test_abnahme_nennt_nur_tests_die_an_sich_selbst_scheitern(ordner, name, erwartet):
    erg = bausteine.abnahme(ordner, [f"tests/{name}"])
    assert (erg["code"], erg["gescheitert"]) == (1, 1)
    assert erg["an_sich"] == erwartet


def test_bibliothek_die_der_test_aufruft_zaehlt_zum_test(ordner):
    """K30, Entscheid des Owners Nr. 4: json.loads im Test scheitert an sich selbst; die Stelle in der Bibliothek zählt
    nicht, die innerste Stelle im Projekt ist der Test."""
    erg = bausteine.abnahme(ordner, ["tests/test_bibliothek.py"])
    assert (erg["code"], erg["gescheitert"]) == (1, 1)
    assert len(erg["an_sich"]) == 1
    assert erg["an_sich"][0].startswith("test_a: ") and "JSONDecodeError" in erg["an_sich"][0]


def test_gruener_lauf_ohne_an_sich(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_gruen.py").write_text("def test_a():\n    assert 1 == 1\n", encoding="utf-8")
    erg = bausteine.abnahme(tmp_path, ["tests/test_gruen.py"])
    assert (erg["code"], erg["an_sich"]) == (0, [])
