"""Abnahme K30, Stufe 9 (Lücke aus K29, Entscheid des Owners Nr. 4): Bei an_sich_selbst zählt die innerste Stelle im
Projekt; Stellen in Bibliotheken zählen nicht. Scheitert ein Test an einer Bibliotheksfunktion, die er selbst
aufruft, scheitert er an sich selbst; ruft sie Code unter src/ auf, bleibt er rot. Kurzformen von Hand und echte
pytest-Läufe unter tmp_path."""
import pytest

import bausteine

ZIELE = ["tests/test_x.py"]
LIB_ABSOLUT = ("tests\\test_x.py:4: in test_a\n    (tmp / 'a' / 'b').write_text('x')\n"
               "C:\\Python312\\Lib\\pathlib.py:1047: in write_text\n    with self.open(mode='w') as f:\n"
               "E   FileNotFoundError: [Errno 2] No such file or directory\n")
LIB_RELATIV = ("tests\\test_x.py:3: in test_a\n    json.loads('{')\n"
               "..\\..\\Programs\\Python312\\Lib\\json\\decoder.py:338: in decode\n    obj, end = self.raw_decode(s)\n"
               "E   json.decoder.JSONDecodeError: Expecting property name\n")
LIB_AUS_SRC = ("tests\\test_x.py:4: in test_a\n    rechner.lies('{')\nsrc\\rechner.py:4: in lies\n"
               "    return json.loads(text)\n"
               "C:\\Python312\\Lib\\json\\decoder.py:338: in decode\n    obj, end = self.raw_decode(s)\n"
               "E   json.decoder.JSONDecodeError: Expecting property name\n")
ECHT = {
    "src/rechner.py": "import json\n\n\ndef lies(text):\n    return json.loads(text)\n",
    "tests/test_selbst.py": "import json\n\n\ndef test_a():\n    assert json.loads('{')\n",
    "tests/test_code.py": "import rechner\n\n\ndef test_a():\n    assert rechner.lies('{')\n",
    "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
}


@pytest.fixture
def ordner(tmp_path):
    for name, inhalt in ECHT.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(inhalt, encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize("text", [LIB_ABSOLUT, LIB_RELATIV])
def test_bibliothek_aus_dem_test_ist_an_sich_selbst(text):
    assert bausteine.an_sich_selbst(text, "FileNotFoundError: x", ZIELE) is True
    assert bausteine.an_sich_selbst(text, "FileNotFoundError: x", ZIELE, "C:/Users/x/repo") is True


def test_bibliothek_aus_src_bleibt_rot():
    assert bausteine.an_sich_selbst(LIB_AUS_SRC, "JSONDecodeError: x", ZIELE) is False
    assert bausteine.an_sich_selbst(LIB_AUS_SRC, "JSONDecodeError: x", ZIELE, "C:/Users/x/repo") is False


def test_echter_lauf_bibliothek_aus_dem_test(ordner):
    erg = bausteine.abnahme(ordner, ["tests/test_selbst.py"])
    assert (erg["code"], erg["gescheitert"], len(erg["an_sich"])) == (1, 1, 1)
    assert erg["an_sich"][0].startswith("test_a: ") and "JSONDecodeError" in erg["an_sich"][0]


def test_echter_lauf_bibliothek_aus_src(ordner):
    erg = bausteine.abnahme(ordner, ["tests/test_code.py"])
    assert (erg["code"], erg["gescheitert"], erg["an_sich"]) == (1, 1, [])
