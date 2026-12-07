"""Abnahme K30, Stufe 11 (Lücke aus K29, Entscheid des Owners Nr. 4): Ersetzt der Test eines Funds die Funktion aus dem
Fund durch eine Attrappe, ist er für Frank nicht rot: rot liefert False mit dem Grund, ohne Lauf, und auftrag_anlegen
endet mit Exit 6, der Baum wie vorher. Ohne Attrappe bleibt alles wie bisher. Unter tmp_path."""
import subprocess

import pytest

import bausteine
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ATTRAPPE = ("import rechner\n\n\ndef test_add(monkeypatch):\n"
            "    monkeypatch.setattr(rechner, 'add', lambda a, b: 0)\n    assert rechner.add(2, 3) == 5\n")
ECHT = "import rechner\n\n\ndef test_add():\n    assert rechner.add(2, 3) == 5\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Erwartung**: 5.\n- **Ort des Fixes**: `src/rechner.py` (`add`)\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
ZIEL = "tests/test_hm7_add.py"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "plans/beutebuch.md": BUCH}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def _quelle(projekt, inhalt):
    (projekt / QUELLE).parent.mkdir(parents=True, exist_ok=True)
    (projekt / QUELLE).write_text(inhalt, encoding="utf-8", newline="\n")


def test_rot_zaehlt_keine_attrappe_aus_dem_fund(projekt):
    _quelle(projekt, ATTRAPPE)
    block = frank.fund(BUCH, "HM-7")["block"]
    ist_rot, ausgabe = frank.rot(projekt, QUELLE, ZIEL, block)
    assert ist_rot is False and ausgabe == f"{frank.ATTRAPPE}: rechner.add"
    assert frank.rot(projekt, QUELLE, ZIEL)[0] is True


def test_rot_ohne_attrappe_wie_bisher(projekt):
    _quelle(projekt, ECHT)
    assert frank.rot(projekt, QUELLE, ZIEL, frank.fund(BUCH, "HM-7")["block"])[0] is True


def test_auftrag_mit_test_des_red_teams_und_attrappe(projekt):
    (projekt / ZIEL).parent.mkdir(parents=True, exist_ok=True)
    (projekt / ZIEL).write_text(ATTRAPPE, encoding="utf-8", newline="\n")
    _git(projekt, "add", "-A")
    _git(projekt, "commit", "-q", "-m", "test des red teams")
    vorher = _git(projekt, "rev-parse", "HEAD")
    f = frank.fund(BUCH, "HM-7")
    code, meldung = frank.auftrag_anlegen(projekt, f, *frank.pruefe(f, projekt))
    assert code == 6 and f"{frank.ATTRAPPE}: rechner.add" in meldung
    assert _git(projekt, "rev-parse", "HEAD") == vorher and bausteine.unsauber(projekt) == []
