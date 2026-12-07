"""Abnahme K21, Stufe 8 (BL-25): das Verb frank. Ein echter Lauf mit bau gegen die Attrappe des Servers; der
Reproducer-Test liegt schon als xfail vom Red Team da, das Modell schreibt nur den Fix. Unter tmp_path."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import werkbank
from attrappe_server import Attrappe, stueck

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
RECHNER = "def add(a, b):\n    return a - b\n\n\ndef mul(a, b):\n    return a * b\n"
ALT = "from rechner import mul\n\n\ndef test_mul():\n    assert mul(2, 3) == 6\n"
XFAIL = ('import pytest\n\nfrom rechner import add\n\n\n@pytest.mark.xfail(strict=True, reason="HM-7")\n'
         "def test_add():\n    assert add(2, 3) == 5\n")
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
LOG = "# Changelog\n\n## [Unreleased]\n\n### Fixes\n\n- **alt (HM-1, 1111111).** x\n"
FIX = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, "tests/test_alt.py": ALT,
                         "tests/test_hm7_add.py": XFAIL, "plans/beutebuch.md": BUCH, "CHANGELOG.md": LOG}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def test_echter_lauf(projekt, tmp_path):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    with Attrappe("eigen", stuecke=_strom(FIX)) as a:
        env.update(WERKBANK_URL=a.url, WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
        r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "frank"], cwd=projekt, env=env,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stderr[-600:]
    assert "HM-7 erledigt" in r.stdout
    assert _git(projekt, "log", "-3", "--format=%s").splitlines() == [
        "docs: HM-7 erledigt, CHANGELOG (HM-7)", "fix(uat): `rechner`: add zieht ab (HM-7)",
        "docs(frank): HM-7 Auftrag und Reproducer-Test für Frank lokal"]
    fix = _git(projekt, "rev-parse", "--short=7", "HEAD~1").strip()
    buch = (projekt / "plans/beutebuch.md").read_text(encoding="utf-8")
    assert f"- **Status**: erledigt (Frank-Fix, {fix})" in buch
    assert "Werkbank-Plan: plans/frank/hm-7.md, Stufe 1" in _git(projekt, "log", "-1", "--format=%B", "HEAD~1")
    assert "a + b" in (projekt / "src/rechner.py").read_text(encoding="utf-8")
    assert "xfail" not in (projekt / "tests/test_hm7_add.py").read_text(encoding="utf-8")
    assert _git(projekt, "status", "--porcelain").strip() == ""


def test_unbekannter_fund_exit_3(projekt, monkeypatch, capsys):
    monkeypatch.chdir(projekt)
    assert werkbank.main(["frank", "HM-70"]) == 3
    assert "HM-70 steht nicht im Beutebuch" in capsys.readouterr().err


def test_nichts_zu_tun_exit_0(projekt, monkeypatch, capsys):
    (projekt / "plans/beutebuch.md").write_text(BUCH.replace("an Frank übergeben", "überholt"), encoding="utf-8")
    monkeypatch.chdir(projekt)
    assert werkbank.main(["frank"]) == 0
    assert "nichts zu tun" in capsys.readouterr().out
