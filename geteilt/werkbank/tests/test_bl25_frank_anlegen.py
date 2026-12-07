"""Abnahme K21, Stufe 6 (BL-25): auftrag_anlegen legt Plan und Reproducer-Test an, prüft rot und committet;
sonst bleibt der Baum, wie er war. Der Testschreiber ist eine Attrappe. Unter tmp_path."""
import subprocess

import pytest

import abnahmetest
import bauauftrag
import bausteine
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
RECHNER = "def add(a, b):\n    return a - b\n\n\ndef mul(a, b):\n    return a * b\n"
ALT = "from rechner import mul\n\n\ndef test_mul():\n    assert mul(2, 3) == 6\n"
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
GRUEN = "from rechner import mul\n\n\ndef test_add():\n    assert mul(2, 2) == 4\n"
SAMMELFEHLER = "from rechner import fehlt\n\n\ndef test_add():\n    assert fehlt()\n"
XFAIL = ('import pytest\n\nfrom rechner import add\n\n\n@pytest.mark.xfail(strict=True, reason="HM-7")\n'
         "def test_add():\n    assert add(2, 3) == 5\n")
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`; `tests/test_alt.py` bleibt grün.\n"
        "- **Erwartung**: 5.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
ZIEL = "tests/test_hm7_add.py"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, "tests/test_alt.py": ALT,
                         "plans/beutebuch.md": BUCH}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def _schreiber(monkeypatch, inhalt=None, code=0):
    aufrufe = []

    def schreibe(wurzel, plan, stufe, **_):
        aufrufe.append(plan)
        if code != 0:
            return {"code": code, "geschrieben": [], "uebersprungen": [], "fehler": ["Syntax"]}
        quelle = bauauftrag.lies(wurzel, plan, stufe).abnahme[0].quelle
        (wurzel / quelle).parent.mkdir(parents=True, exist_ok=True)
        (wurzel / quelle).write_text(inhalt, encoding="utf-8", newline="\n")
        return {"code": 0, "geschrieben": [quelle], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    return aufrufe


def _red_team(repo, inhalt):
    (repo / ZIEL).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(repo, "add", ZIEL)
    _git(repo, "commit", "-q", "-m", "red team")


def _anlegen(repo):
    f = frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")
    aendern, lesen = frank.pruefe(f, repo)
    return frank.auftrag_anlegen(repo, f, aendern, lesen)


def _kopf(repo):
    return _git(repo, "rev-parse", "HEAD").strip()


def test_roter_test_wird_mit_dem_plan_committet(projekt, monkeypatch):
    aufrufe = _schreiber(monkeypatch, ROT)
    vorher = _kopf(projekt)
    assert _anlegen(projekt) == (0, "")
    assert aufrufe == [PLAN]
    assert _git(projekt, "rev-list", "--count", f"{vorher}..HEAD").strip() == "1"
    assert (_git(projekt, "log", "-1", "--format=%s").strip()
            == "docs(frank): HM-7 Auftrag und Reproducer-Test für Frank lokal")
    assert set(_git(projekt, "show", "--name-only", "--format=", "HEAD").split()) == {PLAN, QUELLE}
    assert not (projekt / ZIEL).exists() and bausteine.unsauber(projekt) == []
    assert bauauftrag.lies(projekt, PLAN, 1).abnahme[0].quelle == QUELLE


@pytest.mark.parametrize("inhalt", [GRUEN, SAMMELFEHLER])
def test_test_ohne_rot_bleibt_draussen(projekt, monkeypatch, tmp_path, inhalt):
    _schreiber(monkeypatch, inhalt)
    vorher = _kopf(projekt)
    code, meldung = _anlegen(projekt)
    assert code == 6 and "nicht nachgestellt" in meldung
    assert _kopf(projekt) == vorher and bausteine.unsauber(projekt) == []
    assert not (projekt / PLAN).exists() and not (projekt / QUELLE).exists()
    ablage = tmp_path / "protokoll-notizen" / "frank" / "hm-7-test_hm7_add.py"
    assert ablage.read_text(encoding="utf-8") == inhalt


def test_kein_test_vom_modell(projekt, monkeypatch):
    _schreiber(monkeypatch, code=6)
    vorher = _kopf(projekt)
    code, meldung = _anlegen(projekt)
    assert code == 6 and "kein Test geschrieben" in meldung and "Syntax" in meldung
    assert _kopf(projekt) == vorher and bausteine.unsauber(projekt) == []


def test_test_des_red_teams_ohne_xfail(projekt, monkeypatch):
    _red_team(projekt, XFAIL)
    aufrufe = _schreiber(monkeypatch, ROT)
    assert _anlegen(projekt) == (0, "")
    assert aufrufe == []
    status = _git(projekt, "show", "--name-status", "--no-renames", "--format=", "HEAD").splitlines()
    assert f"D\t{ZIEL}" in status and f"A\t{PLAN}" in status and f"A\t{QUELLE}" in status
    assert "xfail" not in (projekt / QUELLE).read_text(encoding="utf-8")
    assert bausteine.unsauber(projekt) == []


def test_gruener_test_des_red_teams_bleibt_liegen(projekt, monkeypatch):
    _red_team(projekt, GRUEN)
    _schreiber(monkeypatch, ROT)
    vorher = _kopf(projekt)
    code, _ = _anlegen(projekt)
    assert code == 6
    assert _kopf(projekt) == vorher and bausteine.unsauber(projekt) == []
    assert (projekt / ZIEL).read_text(encoding="utf-8") == GRUEN
