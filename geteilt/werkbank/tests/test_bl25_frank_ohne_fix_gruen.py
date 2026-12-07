"""Abnahme K29, Stufe 3 (Lücke aus K28): ohne_fix_gruen nennt die Ausgabe des Laufs nur, wenn die Quelle unter
plans/frank/ liegt, der Reproducer unter tests/ fehlt und jeder Test grün ist; sonst None, und der Reproducer bleibt
weg. Echte pytest-Läufe unter tmp_path."""
import subprocess

import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
TEST = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
REPRO = "tests/test_hm7_add.py"


def _projekt(git_repo, rechner):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": rechner, "plans/beutebuch.md": BUCH,
                         QUELLE: TEST, PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


def test_ohne_fix_gruen_nur_bei_gruenem_test(git_repo):
    _projekt(git_repo, "def add(a, b):\n    return a + b\n")
    assert frank.ohne_fix_gruen(git_repo, "HM-7", REPRO) is not None
    assert frank.ohne_fix_gruen(git_repo, "HM-7", None) is None
    assert frank.ohne_fix_gruen(git_repo, "HM-8", REPRO) is None
    assert not (git_repo / REPRO).exists()


def test_ohne_fix_gruen_bei_rotem_test_none(git_repo):
    _projekt(git_repo, "def add(a, b):\n    return a - b\n")
    assert frank.ohne_fix_gruen(git_repo, "HM-7", REPRO) is None
    assert not (git_repo / REPRO).exists()


def test_mit_reproducer_unter_tests_none(git_repo):
    _projekt(git_repo, "def add(a, b):\n    return a + b\n")
    (git_repo / REPRO).parent.mkdir(parents=True, exist_ok=True)
    (git_repo / REPRO).write_text(TEST, encoding="utf-8", newline="\n")
    assert frank.ohne_fix_gruen(git_repo, "HM-7", REPRO) is None
    assert (git_repo / REPRO).read_text(encoding="utf-8") == TEST
