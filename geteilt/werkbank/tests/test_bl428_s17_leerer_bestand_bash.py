"""Kit-BL-428, Skizze H, Welle S17: Ein leerer Bestand ist auch bei stack = "bash" nicht rot.

Gemeldet am 2026-12-12 aus dem Feld, Meldung
plans/meldungen/2026-12-12-bau-leerer-bestand-bei-stack-bash-gilt-als-rot-pytest-code-5.md: In einem frischen Projekt
mit stack = "bash" und leerem tests/ lehnte `werkbank.py bau <plan> 1` mit „Bestand rot (Code 5): no tests ran“ ab,
bevor das Modell lief. Die Ausnahme für einen leeren Bestand (Welle S5a) galt nur für python, obwohl die Tests eines
Produkts in Bash pytest bleiben.

Geprüft wird: (1) bau baut die erste Stufe eines Bash-Projekts ohne Tests, mit und ohne Ordner tests/; (2) ein roter
Bestand bleibt auch bei bash rot; (3) welche Stacks pytest fahren.
"""
import shutil
from pathlib import Path

import pytest

import bau
import bausteine
from test_bau import PLAN, Umg, _commit, _schreibe, eigen
from test_kit_s8a_bash import ALT_SH, GUT_SH, PLAN_SH, QUELLE_SH, SKRIPT, TEST_NEU, _toml

BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")


def _frisch(git_repo, tests=None):
    """Ein Projekt in Bash wie frisch eingerichtet: src/status.sh und ein Plan mit Abnahmequelle; Tests nur die
    genannten."""
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _toml(git_repo, "bash")
    _schreibe(git_repo, SKRIPT, ALT_SH)
    for name, text in (tests or {}).items():
        _schreibe(git_repo, name, text)
    _schreibe(git_repo, PLAN, PLAN_SH)
    _schreibe(git_repo, QUELLE_SH, TEST_NEU)
    _commit(git_repo, "projekt in bash")
    return git_repo


@BASH
@pytest.mark.parametrize("mit_ordner", (True, False))
def test_die_erste_stufe_eines_bash_projekts_ohne_tests(tmp_path, git_repo, mit_ordner):
    _frisch(git_repo)
    if mit_ordner:
        (git_repo / "tests").mkdir()
    umg = Umg(tmp_path, git_repo)
    with eigen(GUT_SH) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Bestand leer (noch keine Tests)" in r.stdout + r.stderr
    assert "echo neu" in (Path(git_repo) / SKRIPT).read_text(encoding="utf-8")


@BASH
def test_ein_roter_bestand_bleibt_auch_bei_bash_rot(tmp_path, git_repo):
    _frisch(git_repo, {"tests/test_kaputt.py": "def test_x():\n    assert False\n"})
    umg = Umg(tmp_path, git_repo)
    with eigen(GUT_SH) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_ABGELEHNT, r.stdout + r.stderr
    assert "Bestand rot (Code 1)" in r.stderr


@pytest.mark.parametrize("stack,soll", [("python", True), ("bash", True), ("Bash", True), (None, True),
                                        ("dart", False), ("flutter", True)])  # Flutter seit Welle S92
def test_welche_stacks_pytest_fahren(stack, soll):
    assert bausteine.mit_pytest(stack) is soll
