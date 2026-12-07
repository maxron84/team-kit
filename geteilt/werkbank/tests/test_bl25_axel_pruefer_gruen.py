"""Abnahme K29, Stufe 7 (Lücke aus K28): Mit gruen (Franks Test war ohne Änderung grün) verlangt pruefer von einem
neuen Abnahmetest nur, dass er ohne Fix rot ist; Franks Versuche entfallen, das dict bleibt leer. Ohne gruen bleibt
alles wie bisher. Echte pytest-Läufe unter tmp_path."""
import subprocess

import pytest

import axel
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
GRUEN = "from rechner import add\n\n\ndef test_add():\n    assert add(0, 0) == 0\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
ZIEL = "tests/test_hm7_add.py"


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "plans/beutebuch.md": BUCH}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


def test_pruefer_mit_gruen_verlangt_nur_rot_ohne_fix(projekt):
    pruefen, treffer = axel.pruefer(projekt, ZIEL, None, [], ["src/rechner.py"], [], gruen=True)
    assert pruefen(ROT) == [] and treffer == {}
    fehler = pruefen(GRUEN)
    assert len(fehler) == 1 and "schlägt ohne Fix nicht fehl" in fehler[0]
    assert not (projekt / ZIEL).exists()


def test_pruefer_ohne_gruen_verlangt_einen_versuch(projekt):
    pruefen, treffer = axel.pruefer(projekt, ZIEL, None, [], ["src/rechner.py"], [])
    fehler = pruefen(ROT)
    assert len(fehler) == 1 and "mit keinem von Franks Versuchen grün" in fehler[0] and treffer == {}
