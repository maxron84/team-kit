"""Abnahme K25, Stufe 12 (BL-34): Endet bau für Frank mit Exit 7 (zu lang, auch in Teilen), geht der Fund wie bei
Exit 6 an Axel, nach einem Fix-Plan an den Menschen; Meldung, Notiz und Commit nennen Exit 7, der Code bleibt 7.
Testschreiber und bau sind Attrappen, unter tmp_path."""
import subprocess

import pytest

import abnahmetest
import bau
import bauauftrag
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
LOG = "# Changelog\n\n## [Unreleased]\n\n### Fixes\n\n- **alt (HM-1, 1111111).** x\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo, monkeypatch):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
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


def _status(repo):
    return frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")["status"]


def test_exit_7_geht_an_axel(projekt, monkeypatch, tmp_path):
    monkeypatch.setattr(bau, "baue_stufe", lambda *a, **k: bau.EXIT_ZU_LANG)
    code, meldung = frank.behebe(projekt, "HM-7")
    assert code == 7 and "nicht behoben (bau Exit 7)" in meldung and "HM-7: Status an Axel übergeben" in meldung
    assert _status(projekt) == "an Axel übergeben"
    assert _git(projekt, "log", "-1", "--format=%s").strip() == "docs(beute): HM-7 an Axel übergeben (Frank lokal Exit 7)"
    notiz = (tmp_path / "protokoll-notizen" / "axel" / "hm-7.md").read_text(encoding="utf-8")
    assert notiz.startswith("# Frank lokal: HM-7, Exit 7\n\n")


def test_andere_codes_wie_bisher(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", lambda *a, **k: 4)
    code, _ = frank.behebe(projekt, "HM-7")
    assert code == 4 and _status(projekt) == "an Frank übergeben"
