"""Abnahme K29, Stufe 10 (Lücke aus K28): Ist Franks Test ohne Änderung grün, fragt Axel mit anfrage_gruen und den
erledigten Funden an derselben Datei; ein Doppel unter ihnen setzt den Fund auf überholt. Ist der Test rot, fragt
Axel wie bisher. Sitzung und Modell sind Attrappen, unter tmp_path."""
import subprocess
from types import SimpleNamespace

import pytest

import axel
import frank
import lmsteuerung
import sweep

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n"
        "### HM-4 — `rechner`: add rechnet falsch\n- **Status**: erledigt (Frank-Fix, abc1234)\n"
        "- **Erwartung**: add(2, 3) ist 5.\n- **Ort des Fixes**: `src/rechner.py` (`add`)\n"
        "- **Reproducer-Test**: `tests/test_hm4_add.py`\n\n"
        "### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
TEST = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"


def _akte(ursache):
    return (f"### Ursache\n{ursache}\n### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung grün.\n"
            "### Fix-Plan\n1. Nichts zu ändern.\n")


@pytest.fixture
def projekt(git_repo, tmp_path):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a + b\n",
                         "plans/beutebuch.md": BUCH, QUELLE: TEST,
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    notiz = tmp_path / "protokoll-notizen" / "axel" / "hm-7.md"
    notiz.parent.mkdir(parents=True, exist_ok=True)
    notiz.write_text("# Frank lokal: HM-7, Exit 6\n\nHM-7: Test ohne Änderung grün\n", encoding="utf-8")
    return git_repo


class _Sitzung:
    def __init__(self, url=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def modell(self, schluessel):
        return 0.5


def _modell(monkeypatch, antwort):
    gesehen = []
    erg = SimpleNamespace(text=antwort, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50,
                          denk_token=10)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(sweep, "suche", lambda url, modell, text: gesehen.append(text) or [(erg, "", 1.0)])
    return gesehen


def _status(repo):
    return frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")["status"]


def test_doppel_unter_den_kandidaten_wird_ueberholt(projekt, monkeypatch):
    gesehen = _modell(monkeypatch, _akte("Doppel HM-4: Der Fix zu HM-4 hält die Erwartung schon."))
    code, meldung = axel.ermittle(projekt, "HM-7")
    assert code == 0, meldung
    assert _status(projekt) == "überholt (Doppel von HM-4, AX-1)"
    (text,) = gesehen
    assert text.startswith(axel.AXEL_GRUEN)
    assert "=== ERLEDIGTE FUNDE AN DENSELBEN DATEIEN ===\n### HM-4 — `rechner`: add rechnet falsch\n" in text
    akte = (projekt / "plans/ermittlungsakten/AX-1.md").read_text(encoding="utf-8")
    assert "Ursache: Doppel (HM-4)." in akte


def test_roter_test_fragt_wie_bisher(projekt, monkeypatch):
    (projekt / "src/rechner.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(projekt), "commit", "-q", "-am", "rot"], check=True, capture_output=True)
    gesehen = _modell(monkeypatch, _akte("Code: add zieht ab."))
    code, meldung = axel.ermittle(projekt, "HM-7")
    assert code == 0, meldung
    assert gesehen[0].startswith(axel.AXEL) and not gesehen[0].startswith(axel.AXEL_GRUEN)
    assert _status(projekt) == "Fix-Plan liegt vor"
