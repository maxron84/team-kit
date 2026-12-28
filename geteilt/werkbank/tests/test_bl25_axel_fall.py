"""Abnahme K24, Stufe 15 (BL-25): Ein Fall liest Fund, Franks Plan, seine Meldung und den neuesten Bericht, fragt
Axel über sweep.suche (je Versuch eine Zeile im Protokoll) und legt Akte und neuen Test ab; ohne Akte in Form Exit 6,
der Status bleibt. axel nimmt alle Fälle mit Status an Axel übergeben und nennt die offenen. Sitzung, Modell und
neuer Test sind Attrappen, unter tmp_path."""
import json
import subprocess
from types import SimpleNamespace

import pytest

import axel
import bausteine
import frank
import lmsteuerung
import sweep

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n\n"
        "### HM-8 — anderes\n- **Status**: an Frank übergeben\n- **Reproducer-Test**: `tests/test_hm8_x.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
ALTER_TEST = "def test_add():\n    assert False\n"
ANTWORT = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE"
BERICHT = ("# Übergabe: plans/frank/hm-7.md, Stufe 1 — add\n\n## Versuch 1\n\nGrund:\n\n```\nVersuch 1: rot\n```\n\n"
           f"Antwort des Modells:\n\n```\n{ANTWORT}\n```\n\nAngewendeter Diff:\n\n```diff\nx\n```\n\n"
           "Testausgabe:\n\n```\nE   assert False\n```\n\n## Der erste Auftrag, wörtlich\n\n```text\nx\n```\n")
AKTE = ("### Ursache\nCode: add zieht ab.\n### Warum Franks Versuche scheiterten\nDer Test verlangt False.\n"
        "### Fix-Plan\n1. add addiert.\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo, tmp_path):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "plans/beutebuch.md": BUCH, QUELLE: ALTER_TEST,
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    notizen = tmp_path / "protokoll-notizen"
    (notizen / "bau").mkdir(parents=True)
    (notizen / "bau" / "hm-7-stufe-1-20261104-200000.md").write_text(BERICHT, encoding="utf-8")
    (notizen / "axel").mkdir()
    (notizen / "axel" / "hm-7.md").write_text("# Frank lokal: HM-7, Exit 6\n\nFrank: nicht behoben\n", encoding="utf-8")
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


def _erg(text):
    return SimpleNamespace(text=text, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50, denk_token=10)


def _modell(monkeypatch, runde, neu=(None, None, "kein neuer Test: x")):
    gesehen = {}

    def suche(url, modell, text):
        gesehen["text"] = text
        return runde

    def neuer_test(wurzel, url, sitzung, f, auftrag, akte, alt, liste, *rest):  # K29: dazu gruen
        gesehen.update(akte=akte, alt=alt, liste=liste)
        return neu
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(sweep, "suche", suche)
    monkeypatch.setattr(axel, "neuer_test", neuer_test)
    return gesehen


def _status(repo, hm="HM-7"):
    return frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), hm)["status"]


def _protokoll(tmp_path):
    pfad = tmp_path / "protokoll-notizen" / "protokoll.jsonl"
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").splitlines()]


def test_ein_fall_mit_akte(projekt, monkeypatch, tmp_path):
    gesehen = _modell(monkeypatch, [(_erg(AKTE), "", 3.0)])
    code, meldung = axel.ermittle(projekt, "HM-7")
    assert (code, meldung) == (0, "HM-7: Akte AX-1, Ursache Code; kein neuer Test: x; Status Fix-Plan liegt vor")
    for teil in ("=== FUND ===", "Frank: nicht behoben", "=== ABNAHMETEST tests/test_hm7_add.py ===",
                 "=== VERSUCH 1 ===", "return a + b", "E   assert False", "--- src/rechner.py ---"):
        assert teil in gesehen["text"], teil
    assert gesehen["alt"] == ALTER_TEST and [n for n, _, _ in gesehen["liste"]] == [1]
    assert _status(projekt) == "Fix-Plan liegt vor" and bausteine.unsauber(projekt) == []
    assert (projekt / "plans/ermittlungsakten/AX-1.md").read_text(encoding="utf-8").startswith("# AX-1 — ")
    zeile, = _protokoll(tmp_path)
    assert (zeile["art"], zeile["quelle"], zeile["versuch"], zeile["laden_s"], zeile["ergebnis"]) == (
        "axel", f"{PLAN}#akte", 1, 0.5, "ok")


def test_neuer_test_kommt_an_seinen_ort(projekt, monkeypatch):
    rot = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
    _modell(monkeypatch, [(_erg(AKTE.replace("Code: add zieht ab.", "Test tests/test_hm7_add.py: verlangt False.")),
                           "", 1.0)],
            neu=("tests/test_hm7_add.py", rot, "tests/test_hm7_add.py: rot ohne Fix, grün mit Franks Versuch 1"))
    code, meldung = axel.ermittle(projekt, "HM-7")
    assert code == 0 and "Ursache Test" in meldung
    assert (projekt / QUELLE).read_text(encoding="utf-8") == rot


def test_antwort_nicht_in_form(projekt, monkeypatch, tmp_path):
    """Welle S98 (Kit-BL-697): Axel fragt einmal nach; danach entscheidet der Mensch, statt dass der Lauf anhält."""
    _modell(monkeypatch, [(_erg("Keine Ahnung."), "", 1.0)])
    vorher = _git(projekt, "rev-parse", "HEAD")
    code, meldung = axel.ermittle(projekt, "HM-7")
    ablage = tmp_path / "protokoll-notizen" / "axel" / "hm-7-antwort.md"
    assert code == 7 and "keine Akte" in meldung and "auch nach dem Hinweis" in meldung and str(ablage) in meldung
    assert ablage.read_text(encoding="utf-8") == "Keine Ahnung."
    assert _status(projekt) == "an Axel übergeben" and _git(projekt, "rev-parse", "HEAD") == vorher


def test_zweimal_leer(projekt, monkeypatch, tmp_path):
    leer = "Antwort unbrauchbar: leere Antwort"
    _modell(monkeypatch, [(_erg(""), leer, 1.0), (_erg(""), leer, 1.0)])
    code, meldung = axel.ermittle(projekt, "HM-7")
    assert code == 7 and leer in meldung  # K25 (BL-34): ein Versuch, nicht zerlegbar, Exit 7
    assert [(z["versuch"], z["ergebnis"]) for z in _protokoll(tmp_path)] == [(1, "fehler"), (2, "fehler")]


def test_falscher_status_und_baum(projekt, monkeypatch):
    _modell(monkeypatch, [(_erg(AKTE), "", 1.0)])
    with pytest.raises(axel.AxelFalsch, match="nicht an Axel übergeben"):
        axel.ermittle(projekt, "HM-8")
    (projekt / "neu.txt").write_text("x", encoding="utf-8")
    with pytest.raises(axel.AxelFalsch, match="Baum nicht sauber"):
        axel.ermittle(projekt, "HM-7")


def test_alle_faelle(projekt, monkeypatch):
    aufrufe = []

    def ermittle(wurzel, hm):
        aufrufe.append(hm)
        return (6, f"{hm}: keine Akte") if hm == "HM-9" else (0, f"{hm}: Akte")
    monkeypatch.setattr(axel, "ermittle", ermittle)
    buch = projekt / "plans/beutebuch.md"
    buch.write_text(buch.read_text(encoding="utf-8") + "\n### HM-9 — b\n- **Status**: an Axel übergeben\n",
                    encoding="utf-8")
    assert axel.axel(projekt) == (6, "HM-7: Akte\nHM-9: keine Akte\noffen: HM-9")
    assert axel.axel(projekt, " hm-7 ") == (0, "HM-7: Akte")
    assert aufrufe == ["HM-7", "HM-9", "HM-7"]


def test_nichts_zu_tun(projekt):
    buch = projekt / "plans/beutebuch.md"
    buch.write_text(buch.read_text(encoding="utf-8").replace("an Axel übergeben", "an Frank übergeben"),
                    encoding="utf-8")
    assert axel.axel(projekt) == (0, "nichts zu tun: kein Fund mit Status an Axel übergeben")
