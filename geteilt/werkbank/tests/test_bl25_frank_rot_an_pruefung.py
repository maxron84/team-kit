"""Abnahme K22, Stufe 6 (BL-25): Frank lokal zählt einen Test nur rot, wenn er an einer Prüfung scheitert und nicht
an sich selbst; der Testschreiber bekommt eigene Vorlagen und diese Prüfung, ein nicht roter Test wird neu
geschrieben. Testschreiber als Attrappe, echte pytest-Läufe unter tmp_path."""
import subprocess

import pytest

import abnahmetest
import bausteine
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
RECHNER = "def add(a, b):\n    return a - b\n"
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
GRUEN = "from rechner import add\n\n\ndef test_add():\n    assert add(3, 3) == 0\n"
SELBST = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) / 'x' == 5\n"
SAMMELFEHLER = "from rechner import fehlt\n\n\ndef test_add():\n    assert fehlt()\n"
XFAIL_SELBST = ('import pytest\n\nfrom rechner import add\n\n\n@pytest.mark.xfail(strict=True, reason="HM-7")\n'
                "def test_add():\n    assert add(2, 3) / 'x' == 5\n")
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n"
        "- **Erwartung**: 5.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
ZIEL = "tests/test_hm7_add.py"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, "plans/beutebuch.md": BUCH}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def _anlegen(repo):
    f = frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")
    aendern, lesen = frank.pruefe(f, repo)
    return frank.auftrag_anlegen(repo, f, aendern, lesen)


def test_vorlagen_fuer_frank():
    assert "Je Zusage der Zeile Erwartung genau ein assert" in frank.TESTSCHREIBER
    assert 'fehlt: "' in frank.GEGENLESER and 'test_name: "' in frank.GEGENLESER


def test_pruefer_rot_an_einer_pruefung_ist_leer(projekt):
    assert frank._pruefer(projekt, ZIEL)(ROT) == []
    assert not (projekt / ZIEL).exists() and bausteine.unsauber(projekt) == []


@pytest.mark.parametrize("inhalt, grund", [(SELBST, "an sich selbst"), (GRUEN, "zeigt den Fehler"),
                                           (SAMMELFEHLER, "sammelt nicht")])
def test_pruefer_nennt_den_grund(projekt, inhalt, grund):
    ergebnis = frank._pruefer(projekt, ZIEL)(inhalt)
    assert len(ergebnis) == 1 and grund in ergebnis[0]
    assert not (projekt / ZIEL).exists() and bausteine.unsauber(projekt) == []


def test_testschreiber_bekommt_vorlagen_und_pruefung(projekt, monkeypatch):
    gesehen = {}

    def schreibe(wurzel, plan, stufe, **kw):
        gesehen.update(kw)
        (wurzel / QUELLE).parent.mkdir(parents=True, exist_ok=True)
        (wurzel / QUELLE).write_text(ROT, encoding="utf-8", newline="\n")
        return {"code": 0, "geschrieben": [QUELLE], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    code, _ = _anlegen(projekt)
    assert code == 0
    assert (gesehen["vorlage"], gesehen["gegenleser"]) == (frank.TESTSCHREIBER, frank.GEGENLESER)
    assert gesehen["pruefen"](ROT) == [] and len(gesehen["pruefen"](SELBST)) == 1


def test_test_des_red_teams_der_an_sich_selbst_scheitert(projekt, monkeypatch):
    (projekt / ZIEL).parent.mkdir(parents=True, exist_ok=True)
    (projekt / ZIEL).write_text(XFAIL_SELBST, encoding="utf-8", newline="\n")
    _git(projekt, "add", ZIEL)
    _git(projekt, "commit", "-q", "-m", "red team")
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", None)
    vorher = _git(projekt, "rev-parse", "HEAD")
    code, meldung = _anlegen(projekt)
    assert code == 6 and "nicht nachgestellt" in meldung and "an sich selbst" in meldung
    assert _git(projekt, "rev-parse", "HEAD") == vorher and bausteine.unsauber(projekt) == []
    assert (projekt / ZIEL).read_text(encoding="utf-8") == XFAIL_SELBST
