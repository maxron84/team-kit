"""Abnahme K25, Stufe 26 (BL-34): Bleibt Axels Antwort zweimal leer, fragt ermittle je Versuch von Frank in Teilen;
die erste Akte in Form wird abgelegt. Ohne Antwort auch in Teilen, oder mit nur einem Versuch: Exit 7, an den Menschen, der
Status bleibt. Sitzung, Modell und neuer Test sind Attrappen, unter tmp_path."""
import json
import subprocess
from types import SimpleNamespace

import pytest

import axel
import frank
import lmsteuerung
import sweep

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
ANTWORT = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE"
AKTE = ("### Ursache\nCode: add zieht ab.\n### Warum Franks Versuche scheiterten\nDer Test verlangt False.\n"
        "### Fix-Plan\n1. add addiert.\n")
LEER = "Antwort unbrauchbar: leere Antwort"


def _versuch(nr):
    return (f"## Versuch {nr}\n\nGrund:\n\n```\nVersuch {nr}: rot\n```\n\nAntwort des Modells:\n\n```\n{ANTWORT}\n```\n\n"
            "Angewendeter Diff:\n\n```diff\nx\n```\n\nTestausgabe:\n\n```\nE   assert False\n```\n\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _projekt(git_repo, tmp_path, versuche):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "plans/beutebuch.md": BUCH, QUELLE: "def test_add():\n    assert False\n",
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    bericht = ("# Übergabe: plans/frank/hm-7.md, Stufe 1 — add\n\n" + "".join(_versuch(n) for n in versuche)
               + "## Der erste Auftrag, wörtlich\n\n```text\nx\n```\n")
    notizen = tmp_path / "protokoll-notizen"
    (notizen / "bau").mkdir(parents=True)
    (notizen / "bau" / "hm-7-stufe-1-20261105-200000.md").write_text(bericht, encoding="utf-8")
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


def _modell(monkeypatch, runden):
    texte = []

    def suche(url, modell, text):
        texte.append(text)
        return runden.pop(0)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(sweep, "suche", suche)
    monkeypatch.setattr(axel, "neuer_test", lambda *a: (None, None, "kein neuer Test: x"))
    return texte


def _leer():
    return [(_erg(""), LEER, 1.0), (_erg(""), LEER, 1.0)]


def _status(repo):
    return frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")["status"]


def test_zweimal_leer_dann_akte_aus_einem_teil(git_repo, monkeypatch, tmp_path):
    projekt = _projekt(git_repo, tmp_path, [1, 2])
    texte = _modell(monkeypatch, [_leer(), _leer(), [(_erg(AKTE), "", 1.0)]])
    code, meldung = axel.ermittle(projekt, "HM-7")
    assert (code, meldung) == (0, "HM-7: Akte AX-1, Ursache Code; kein neuer Test: x; Status Fix-Plan liegt vor")
    assert len(texte) == 3 and "=== TEIL 1 VON 2 ===" in texte[1] and "=== VERSUCH 2 ===" not in texte[1]
    pfad = tmp_path / "protokoll-notizen" / "protokoll.jsonl"
    quellen = [json.loads(z)["quelle"] for z in pfad.read_text(encoding="utf-8").splitlines()]
    assert quellen == [f"{PLAN}#akte"] * 2 + [f"{PLAN}#akte-teil-1"] * 2 + [f"{PLAN}#akte-teil-2"]


@pytest.mark.parametrize("versuche, runden, text", [([1, 2], 3, "auch in Teilen ohne Antwort"),
                                                    ([1], 1, "nicht in Teile zerlegbar")])
def test_ohne_akte_exit_7(git_repo, monkeypatch, tmp_path, versuche, runden, text):
    projekt = _projekt(git_repo, tmp_path, versuche)
    _modell(monkeypatch, [_leer() for _ in range(runden)])
    vorher = _git(projekt, "rev-parse", "HEAD")
    code, meldung = axel.ermittle(projekt, "HM-7")
    assert code == 7 and text in meldung and "an den Menschen" in meldung and LEER in meldung
    assert _status(projekt) == "an Axel übergeben" and _git(projekt, "rev-parse", "HEAD") == vorher
