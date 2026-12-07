import subprocess

from frank import EXIT_FALSCH, auftrag_anlegen, fund, pruefe

_XFAIL_ZWEI = (
    "import pytest\n"
    "\n"
    "@pytest.mark.xfail(strict=True)\n"
    "def test_alpha():\n"
    "    assert False\n"
    "\n"
    "@pytest.mark.xfail(strict=True)\n"
    "def test_beta():\n"
    "    assert False\n"
)


def _vorbereiten(git_repo, reproducer_name):
    wurzel = git_repo
    src = wurzel / "src"
    src.mkdir(parents=True, exist_ok=True)
    (src / "bausteine.py").write_text("def foo():\n    return 1\n", encoding="utf-8")

    tests = wurzel / "tests"
    tests.mkdir(parents=True, exist_ok=True)
    (tests / reproducer_name).write_text(_XFAIL_ZWEI, encoding="utf-8")

    plans = wurzel / "plans"
    plans.mkdir(parents=True, exist_ok=True)
    beutebuch = (
        "### HM-118: Eigene Reproducer-Datei mit mehreren xfail-Dekoratoren\n"
        "- **Status**: an Frank übergeben\n"
        f"- **Reproducer-Test**: `tests/{reproducer_name}`\n"
        f"- **Dateien**: `src/bausteine.py`, `tests/{reproducer_name}`\n"
    )
    (plans / "beutebuch.md").write_text(beutebuch, encoding="utf-8")

    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "setup"], check=True, capture_output=True)

    f = fund((plans / "beutebuch.md").read_text(encoding="utf-8"), "HM-118")
    aendern, lesen = pruefe(f, wurzel)
    return wurzel, f, aendern, lesen


def test_own_reproducer_with_xfail_decorators_not_rejected(git_repo):
    """Eine Reproducer-Datei, deren Name test_hm118_ beginnt, gehört ganz zum
    Fund; `auftrag_anlegen` lehnt sie nicht ab."""
    wurzel, f, aendern, lesen = _vorbereiten(git_repo, "test_hm118_frank.py")
    code, meldung = auftrag_anlegen(wurzel, f, aendern, lesen)
    assert code == 0


def test_foreign_file_with_xfail_decorators_still_rejected(git_repo):
    """Eine Datei ohne den Fundnamen, die mehrere Tests und eine xfail-Marke
    enthält, wird weiterhin mit Exit 3 abgelehnt und der Baum bleibt sauber."""
    wurzel, f, aendern, lesen = _vorbereiten(git_repo, "test_foreign.py")
    code, meldung = auftrag_anlegen(wurzel, f, aendern, lesen)
    assert code == EXIT_FALSCH
    status = subprocess.run(
        ["git", "-C", str(wurzel), "status", "--porcelain"],
        capture_output=True, text=True
    ).stdout.strip()
    assert status == ""
