"""Abnahme K24, Stufe 12 (BL-25): Axels neuer Test zählt nur, wenn er mit einem von Franks Versuchen grün ist: ein
Abnahmetest scheitert ohne Fix an einer Prüfung, ein Bestandstest ist ohne Fix grün und behält jede Testfunktion.
Versuche als SEARCH/REPLACE wie im Bericht; echte pytest-Läufe unter tmp_path, der Baum bleibt sauber."""
import subprocess

import pytest

import axel
import bausteine

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
RECHNER = "def add(a, b):\n    return a - b\n"
ALT = ("from rechner import add\n\n\ndef test_null():\n    assert add(0, 0) == 0\n\n\n"
       "def test_falsch():\n    assert add(2, 3) == -1\n")
NEU_BESTAND = ALT.replace("    assert add(2, 3) == -1\n", "    assert add(2, 3) in (-1, 5)\n")
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
GRUEN = "from rechner import add\n\n\ndef test_add():\n    assert add(3, 3) == 0\n"
FALSCH = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a * b\n>>>>>>> REPLACE"
RICHTIG = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE"
KAPUTT = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return nichts\n=======\n    return 1\n>>>>>>> REPLACE"
ZIEL = "tests/test_hm7_add.py"
BESTAND = "tests/test_alt.py"


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, BESTAND: ALT}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


def test_abnahmetest_rot_ohne_fix_gruen_mit_einem_versuch(projekt):
    pruefen, treffer = axel.pruefer(projekt, ZIEL, None, [(1, KAPUTT, ""), (2, FALSCH, ""), (3, RICHTIG, "")],
                                    ["src/rechner.py"], [])
    assert pruefen(ROT) == [] and treffer == {"versuch": 3}
    assert bausteine.unsauber(projekt) == [] and not (projekt / ZIEL).exists()
    assert (projekt / "src/rechner.py").read_text(encoding="utf-8") == RECHNER


def test_abnahmetest_ohne_rot_oder_ohne_gruenen_versuch(projekt):
    pruefen, treffer = axel.pruefer(projekt, ZIEL, None, [(2, FALSCH, "")], ["src/rechner.py"], [])
    assert "keinem von Franks Versuchen grün" in pruefen(ROT)[0] and treffer == {}
    assert "zeigt den Fehler" in pruefen(GRUEN)[0]
    assert bausteine.unsauber(projekt) == []


def test_bestandstest_gruen_ohne_und_mit_versuch(projekt):
    pruefen, treffer = axel.pruefer(projekt, BESTAND, ALT, [(1, RICHTIG, "")], ["src/rechner.py"], [])
    assert pruefen(NEU_BESTAND) == [] and treffer == {"versuch": 1}
    assert (projekt / BESTAND).read_text(encoding="utf-8") == ALT and bausteine.unsauber(projekt) == []


def test_bestandstest_rot_ohne_fix_oder_ohne_testfunktion(projekt):
    pruefen, _ = axel.pruefer(projekt, BESTAND, ALT, [(1, RICHTIG, "")], ["src/rechner.py"], [])
    assert "ohne Fix rot" in pruefen(ALT.replace("== -1", "== 5"))[0]
    nur_null = "from rechner import add\n\n\ndef test_null():\n    assert True\n"
    assert "Testfunktion des alten Tests fehlt" in pruefen(nur_null)[0]
    assert (projekt / BESTAND).read_text(encoding="utf-8") == ALT and bausteine.unsauber(projekt) == []


def test_gleiche_tests():
    assert axel.gleiche_tests(ALT, NEU_BESTAND)
    assert axel.gleiche_tests(ALT, NEU_BESTAND + "\n\ndef test_neu():\n    assert 1\n")
    assert not axel.gleiche_tests(ALT, ROT) and not axel.gleiche_tests(ALT, "def (:")
