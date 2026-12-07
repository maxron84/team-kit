"""Abnahme K25, Stufe 27 (Entscheid K25 Nr. 8): Axels Auftrag für einen Bestandstest sagt mit Beispiel, dass der neue
Fall das neue Verhalten noch nicht verlangt; lehnt der Prüfer einen ohne Fix roten Bestandstest ab, nennt der Grund
das für den nächsten Versuch. Echte pytest-Läufe unter tmp_path."""
import subprocess

import pytest

import axel

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ALT = ("from rechner import add\n\n\ndef test_null():\n    assert add(0, 0) == 0\n\n\n"
       "def test_falsch():\n    assert add(2, 3) == -1\n")
RICHTIG = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE"
BESTAND = "tests/test_alt.py"


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         BESTAND: ALT}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


def test_beispiel_im_auftrag():
    assert "Beispiel:" in axel.BESTANDSTEST and 'assert lies(x) in ("alt", "neu")' in axel.BESTANDSTEST
    assert "verlangt das neue Verhalten noch nicht" in axel.BESTANDSTEST


def test_grund_nennt_das_neue_verhalten(projekt):
    pruefen, _ = axel.pruefer(projekt, BESTAND, ALT, [(1, RICHTIG, "")], ["src/rechner.py"], [])
    grund = pruefen(ALT.replace("== -1", "== 5"))[0]
    assert "ohne Fix rot" in grund and "Er darf das neue Verhalten noch nicht verlangen." in grund
