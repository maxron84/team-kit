"""Abnahme K21, Stufe 7 (BL-25): behebe führt einen Fund durch Auftrag, bau, volle Suite und Dreisatz; frank
nimmt alle offenen nacheinander. Testschreiber und bau sind Attrappen (den echten Lauf prüft Stufe 8). Unter
tmp_path."""
import subprocess

import pytest

import abnahmetest
import bau
import bauauftrag
import bausteine
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
RECHNER = "def add(a, b):\n    return a - b\n\n\ndef mul(a, b):\n    return a * b\n"
ALT = "from rechner import mul\n\n\ndef test_mul():\n    assert mul(2, 3) == 6\n"
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n"
        "### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n\n"
        "### HM-9 — ohne Datei\n- **Status**: an Frank übergeben\n- **Reproducer-Test**: `tests/test_hm9_x.py`\n")
LOG = "# Changelog\n\n## [Unreleased]\n\n### Fixes\n\n- **alt (HM-1, 1111111).** x\n"
PLAN = "plans/frank/hm-7.md"
GUT = RECHNER.replace("a - b", "a + b")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo, monkeypatch):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, "tests/test_alt.py": ALT,
                         "plans/beutebuch.md": BUCH, "CHANGELOG.md": LOG}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")

    def schreibe(wurzel, plan, stufe, **_):
        quelle = bauauftrag.lies(wurzel, plan, stufe).abnahme[0].quelle
        (wurzel / quelle).parent.mkdir(parents=True, exist_ok=True)
        (wurzel / quelle).write_text(ROT, encoding="utf-8", newline="\n")
        return {"code": 0, "geschrieben": [quelle], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    return git_repo


def _bau(neu, code=0):
    """Attrappe für bau.baue_stufe: schreibt src/rechner.py, legt die Abnahme an und committet wie bau."""
    def baue(plan, stufe, trocken=False, wurzel=None, entfernt=False):
        if code != 0:
            return code
        auftrag = bauauftrag.lies(wurzel, plan, stufe)
        (wurzel / "src/rechner.py").write_text(neu, encoding="utf-8", newline="\n")
        a = auftrag.abnahme[0]
        (wurzel / a.ziel).write_bytes((wurzel / a.quelle).read_bytes())
        bausteine.committe(wurzel, ["src/rechner.py", a.ziel], bau._nachricht(auftrag, 0.0, [], ["lokal/m"]))
        return 0
    return baue


def _status(repo, hm):
    text = (repo / "plans/beutebuch.md").read_text(encoding="utf-8")
    return text.split(f"### {hm} ")[1].split("- **Status**: ")[1].split("\n")[0]


def _betreffe(repo, n):
    return _git(repo, "log", f"-{n}", "--format=%s").splitlines()


def test_ein_fund_ganz(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau(GUT))
    code, meldung = frank.behebe(projekt, "HM-7")
    assert code == 0 and "HM-7 erledigt" in meldung
    assert _betreffe(projekt, 3) == ["docs: HM-7 erledigt, CHANGELOG (HM-7)",
                                     "fix(uat): `rechner`: add zieht ab (HM-7)",
                                     "docs(frank): HM-7 Auftrag und Reproducer-Test für Frank lokal"]
    fix = _git(projekt, "rev-parse", "--short=7", "HEAD~1").strip()
    assert _status(projekt, "HM-7") == f"erledigt (Frank-Fix, {fix})"
    assert _status(projekt, "HM-9") == "an Frank übergeben"
    zeile = frank.changelog_zeile(frank.fund(BUCH, "HM-7"), fix)
    assert "### Fixes\n\n" + zeile + "\n- **alt" in (projekt / "CHANGELOG.md").read_text(encoding="utf-8")
    assert set(_git(projekt, "show", "--name-only", "--format=", "HEAD").split()) == {"CHANGELOG.md",
                                                                                     "plans/beutebuch.md"}
    assert bausteine.unsauber(projekt) == []


def test_bau_scheitert_status_bleibt(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau("", code=6))
    code, meldung = frank.behebe(projekt, "HM-7")
    assert code == 6 and "nicht behoben (bau Exit 6)" in meldung and PLAN in meldung
    assert "docs(frank): HM-7 Auftrag und Reproducer-Test für Frank lokal" in _betreffe(projekt, 2)
    assert _status(projekt, "HM-7") in ("an Frank übergeben", "an Axel übergeben")  # seit K24 an Axel
    assert (projekt / "CHANGELOG.md").read_text(encoding="utf-8") == LOG


def test_wiederaufnahme_nimmt_den_vorhandenen_auftrag(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau("", code=6))
    assert frank.behebe(projekt, "HM-7")[0] == 6
    if _status(projekt, "HM-7") != "an Frank übergeben":  # seit K24 geht der Fund nach Exit 6 an Axel
        _git(projekt, "checkout", "HEAD~1", "--", "plans/beutebuch.md")
        _git(projekt, "commit", "-q", "-m", "zurück an Frank")
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", None)
    monkeypatch.setattr(bau, "baue_stufe", _bau(GUT))
    assert frank.behebe(projekt, "HM-7")[0] == 0
    assert _git(projekt, "log", "--format=%s").count("docs(frank): HM-7") == 1


def test_volle_suite_rot_nimmt_den_fix_zurueck(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau(GUT.replace("a * b", "a + b")))
    code, meldung = frank.behebe(projekt, "HM-7")
    assert code == 6 and "volle Suite nach dem Fix rot" in meldung
    assert "docs(frank): HM-7 Auftrag und Reproducer-Test für Frank lokal" in _betreffe(projekt, 2)
    assert _status(projekt, "HM-7") in ("an Frank übergeben", "an Axel übergeben")  # seit K24 an Axel
    assert "a - b" in (projekt / "src/rechner.py").read_text(encoding="utf-8")


def test_unsauberer_baum(projekt):
    (projekt / "neu.txt").write_text("x", encoding="utf-8")
    with pytest.raises(frank.FrankFalsch, match="Baum nicht sauber"):
        frank.behebe(projekt, "HM-7")


def test_alle_offenen_der_reihe_nach(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau(GUT))
    code, meldung = frank.frank(projekt)
    assert code == 3 and "HM-9" in meldung and "HM-7 erledigt" in meldung
    assert _status(projekt, "HM-7").startswith("erledigt (Frank-Fix, ")
    assert _status(projekt, "HM-9") == "an Frank übergeben"


def test_nichts_zu_tun(projekt):
    (projekt / "plans/beutebuch.md").write_text(BUCH.replace("an Frank übergeben", "überholt"), encoding="utf-8")
    assert frank.frank(projekt) == (0, "nichts zu tun: kein Fund mit Status an Frank übergeben")
