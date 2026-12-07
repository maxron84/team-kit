"""Abnahme K29, Stufe 4 (Lücke aus K28): Ist der Test eines vorhandenen Auftrags ohne Änderung grün, endet Frank mit
Exit 6, ohne bau zu rufen, und der Fund geht an Axel; ein roter Test geht wie bisher zu bau. Echte pytest-Läufe unter
tmp_path, bau ist eine Attrappe."""
import subprocess

import pytest

import bau
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
LOG = "# Changelog\n\n## [Unreleased]\n\n### Fixes\n\n- **alt (HM-1, 1111111).** x\n"
TEST = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _projekt(git_repo, rechner):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": rechner, "plans/beutebuch.md": BUCH,
                         "CHANGELOG.md": LOG, QUELLE: TEST, PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


@pytest.fixture
def ohne_bau(monkeypatch):
    aufrufe = []
    monkeypatch.setattr(bau, "baue_stufe", lambda *a, **k: aufrufe.append(a) or 99)
    return aufrufe


def test_gruener_test_exit_6_ohne_bau(git_repo, ohne_bau):
    _projekt(git_repo, "def add(a, b):\n    return a + b\n")
    code, meldung = frank._behebe(git_repo, "HM-7")
    assert code == 6 and "Test ohne Änderung grün" in meldung
    assert ohne_bau == []


def test_gruener_test_geht_an_axel(git_repo, ohne_bau):
    _projekt(git_repo, "def add(a, b):\n    return a + b\n")
    code, meldung = frank.behebe(git_repo, "HM-7")
    assert code == 6 and ohne_bau == []
    buch = (git_repo / "plans/beutebuch.md").read_text(encoding="utf-8")
    assert frank.fund(buch, "HM-7")["status"] == "an Axel übergeben"
    assert _git(git_repo, "status", "--porcelain").strip() == ""


def test_roter_test_geht_wie_bisher_zu_bau(git_repo, ohne_bau):
    _projekt(git_repo, "def add(a, b):\n    return a - b\n")
    code, meldung = frank._behebe(git_repo, "HM-7")
    assert code == 99 and len(ohne_bau) == 1
