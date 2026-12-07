"""Abnahme K24, Stufe 2 (BL-25): pruefe_punkt sucht über sweep.suche. Grenze ist der Rest des Fensters; nach einer
leeren Antwort folgt ein zweiter Versuch mit kurzer Denkstufe, je Versuch eine Zeile im Protokoll (versuch 1 und 2,
laden_s nur beim ersten). Sitzung und Modell sind Attrappen, Repo unter tmp_path."""
import json
import subprocess
from types import SimpleNamespace

import pytest

import bauauftrag
import frank
import lmrest
import lmsteuerung
import sweep

PLAN = "plans/team-kaskade-9-probe.md"
BUCH = "# Beutebuch\n\n## Funde\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def repo(git_repo):
    (git_repo / "src").mkdir()
    (git_repo / "plans").mkdir()
    (git_repo / "src" / "rechner.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    (git_repo / "plans" / "beutebuch.md").write_text(BUCH, encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "von")
    (git_repo / "src" / "rechner.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    _git(git_repo, "commit", "-q", "-am", "stand")
    return git_repo


class _Sitzung:
    def __init__(self, url=None):
        self.url = url

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def modell(self, schluessel):
        return 0.5


def _erg(text):
    return SimpleNamespace(text=text, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50,
                           denk_token=10, stopgrund="stop")


def _modell(monkeypatch, antworten):
    aufrufe = []

    def auftrag(url, modell, text, max_tokens=None, denkstufe=None, **_):
        aufrufe.append((text, max_tokens, denkstufe))
        antwort = antworten[len(aufrufe) - 1]
        if isinstance(antwort, BaseException):
            raise antwort
        return antwort
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(frank, "auftrag_anlegen", lambda *a, **k: (0, ""))
    return aufrufe


def _punkt(repo):
    von, stand = _git(repo, "rev-parse", "HEAD~1").strip(), _git(repo, "rev-parse", "HEAD").strip()
    return sweep.pruefe_punkt(repo, "harry", PLAN, 1, "rechner: add", ([], []), von, stand, ["src/rechner.py"])


def _protokoll(tmp_path):
    pfad = tmp_path / "protokoll-notizen" / "protokoll.jsonl"
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").splitlines()]


def test_leere_antwort_dann_kurz_gedacht(repo, monkeypatch):
    leer = lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg(""))
    aufrufe = _modell(monkeypatch, [leer, _erg("KEIN FUND")])
    assert _punkt(repo) == ("ohne", "geprüft, ohne Befund")
    text = aufrufe[0][0]
    grenze = lmsteuerung.FENSTER[bauauftrag.modell_fuer(text)] - bauauftrag.schaetze(text)
    assert [(m, d) for _, m, d in aufrufe] == [(grenze, "medium"), (grenze, "low")]
    assert grenze > bauauftrag.AUSGABE_TOKEN


def test_je_versuch_eine_zeile(repo, monkeypatch, tmp_path):
    _modell(monkeypatch, [lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg("")), _erg("KEIN FUND")])
    _punkt(repo)
    zeilen = _protokoll(tmp_path)
    assert [(z["art"], z["versuch"], z["ergebnis"]) for z in zeilen] == [("harry", 1, "fehler"), ("harry", 2, "ok")]
    assert zeilen[0]["grund"] == "Antwort unbrauchbar: leere Antwort" and zeilen[1]["grund"] == ""
    assert (zeilen[0]["laden_s"], zeilen[1]["laden_s"]) == (0.5, None)
    assert {z["quelle"] for z in zeilen} == {f"{PLAN}#punkt-1"}


def test_zweimal_leer_bleibt_ungeprueft(repo, monkeypatch, tmp_path):
    leer = [lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg("")) for _ in range(2)]
    aufrufe = _modell(monkeypatch, leer)
    assert _punkt(repo) == ("an_menschen", "an den Menschen — Antwort unbrauchbar: leere Antwort")  # K25 (BL-34)
    assert len(aufrufe) == 2 and len(_protokoll(tmp_path)) == 2


def test_erste_antwort_brauchbar_ein_versuch(repo, monkeypatch, tmp_path):
    aufrufe = _modell(monkeypatch, [_erg("KEIN FUND")])
    assert _punkt(repo) == ("ohne", "geprüft, ohne Befund")
    assert len(aufrufe) == 1
    assert [(z["versuch"], z["ergebnis"], z["prompt_token"]) for z in _protokoll(tmp_path)] == [(1, "ok", 100)]
