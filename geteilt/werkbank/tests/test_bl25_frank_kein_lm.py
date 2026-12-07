"""Abnahme K24, Stufe 5 (BL-25): Kein Test erreicht das echte LM Studio. tests/conftest.py lässt lms und Schnittstelle
ins Leere zeigen, frank.KEIN_LM steht in jeder Meldung davon; _urteil lehnt einen solchen Lauf ab, der Testschreiber
kennt die Regel. Echte pytest-Läufe unter tmp_path mit einer Kopie von tests/conftest.py."""
import os
import subprocess
from pathlib import Path

import pytest

import bausteine
import frank

SRC = Path(__file__).resolve().parent.parent
KONFTEST = (Path(__file__).resolve().parent / "conftest.py").read_text(encoding="utf-8")
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src", "' + SRC.as_posix() + '"]\n'
LM = "import lmsteuerung\n\n\ndef test_x():\n    with lmsteuerung.Sitzung() as s:\n        assert s.modell('m') == 0.0\n"
ROT = "def test_x():\n    assert 1 == 2\n"


def test_conftest_sperrt_lm_studio_mit_kein_lm():
    assert frank.KEIN_LM == "kein-lm-studio-im-test"
    assert frank.KEIN_LM in os.environ["WERKBANK_LMS"] and frank.KEIN_LM in os.environ["WERKBANK_URL"]
    assert not Path(os.environ["WERKBANK_LMS"]).exists()


def test_urteil_lehnt_lm_studio_ab():
    lm = {"code": 1, "gescheitert": 1, "an_sich": [],
          "ausgabe": f"E   lmsteuerung.LmStudioFehler: lms nicht gefunden: C:/x/{frank.KEIN_LM}/lms"}
    assert "erreicht LM Studio" in frank._urteil(lm)
    assert frank._urteil({"code": 1, "gescheitert": 1, "an_sich": [], "ausgabe": "E   assert 1 == 2"}) is None


def test_testschreiber_kennt_die_regel():
    assert "Nie das echte LM Studio" in frank.TESTSCHREIBER and "monkeypatch" in frank.TESTSCHREIBER


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "tests/conftest.py": KONFTEST, "src/rechner.py": "x = 1\n"}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


def test_pruefer_lehnt_einen_test_mit_echtem_lm_studio_ab(projekt):
    ergebnis = frank._pruefer(projekt, "tests/test_hm7_x.py")(LM)
    assert len(ergebnis) == 1 and "erreicht LM Studio" in ergebnis[0]
    assert frank._pruefer(projekt, "tests/test_hm7_x.py")(ROT) == []
    assert bausteine.unsauber(projekt) == []
