"""Abnahme K25, Stufe 21 (BL-34): Bleibt die Antwort zu einem Punkt zweimal leer, fragt pruefe_punkt in Teilen (je
Teil über suche, Protokoll mit Quelle #punkt-<i>-teil-<k>); ein Fund in einem Teil gilt für den Punkt; ohne Antwort
auch in Teilen oder ohne Teile: an_menschen; ein Fehler ohne Ergebnis bleibt ungeprueft. Jede leere Antwort steht als
Notiz. Sitzung, Modell und auftrag_anlegen sind Attrappen, Repo unter tmp_path."""
import json
import subprocess
from types import SimpleNamespace

import pytest

import frank
import lmrest
import lmsteuerung
import sweep

PLAN = "plans/team-kaskade-9-probe.md"
VON = "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n    return a - b\n"
FUND = ("### add zieht ab\n- **Schweregrad**: mittel\n- **Reproschritte**:\n  1. add(2, 3)\n"
        "- **Erwartung**: Zusicherung \"add addiert\": 5\n- **Realität**: -1\n")
LEER = "Antwort unbrauchbar: leere Antwort"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _repo(git_repo, von, stand):
    (git_repo / "src").mkdir()
    (git_repo / "plans").mkdir()
    (git_repo / "src" / "rechner.py").write_text(von, encoding="utf-8")
    (git_repo / "plans" / "beutebuch.md").write_text("# Beutebuch\n\n## Funde\n", encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "von")
    (git_repo / "src" / "rechner.py").write_text(stand, encoding="utf-8")
    _git(git_repo, "commit", "-q", "-am", "stand")
    return git_repo


@pytest.fixture
def repo(git_repo):
    return _repo(git_repo, VON, VON.replace("a + b", "a - b"))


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
    return SimpleNamespace(text=text, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50,
                           denk_token=10, stopgrund="stop", roh=text, denken="d")


def _leer():
    return lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg(""))


def _modell(monkeypatch, antworten):
    aufrufe = []

    def auftrag(url, modell, text, max_tokens=None, denkstufe=None, **_):
        aufrufe.append(text)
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
    return sweep.pruefe_punkt(repo, "harry", PLAN, 1, "rechner: add und sub", ([], []), von, stand,
                              ["src/rechner.py"])


def _protokoll(tmp_path):
    pfad = tmp_path / "protokoll-notizen" / "protokoll.jsonl"
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").splitlines()]


def test_fund_in_einem_teil(repo, monkeypatch, tmp_path):
    aufrufe = _modell(monkeypatch, [_leer(), _leer(), _erg(FUND), _erg("KEIN FUND")])
    assert _punkt(repo)[0] == "fund"
    assert len(aufrufe) == 4 and "=== TEIL 1 VON 2 ===" in aufrufe[2] and "=== TEIL 2 VON 2 ===" in aufrufe[3]
    quellen = [z["quelle"] for z in _protokoll(tmp_path)]
    assert quellen == [f"{PLAN}#punkt-1"] * 2 + [f"{PLAN}#punkt-1-teil-1", f"{PLAN}#punkt-1-teil-2"]
    assert (tmp_path / "protokoll-notizen" / "harry" / "team-kaskade-9-probe-punkt-1-leer-2.md").is_file()


def test_auch_in_teilen_ohne_antwort(repo, monkeypatch, tmp_path):
    aufrufe = _modell(monkeypatch, [_leer() for _ in range(6)])
    assert _punkt(repo) == ("an_menschen", f"an den Menschen — auch in Teilen ohne Antwort (Teil 1 von 2): {LEER}")
    assert len(aufrufe) == 6 and len(_protokoll(tmp_path)) == 6
    assert (tmp_path / "protokoll-notizen" / "harry" / "team-kaskade-9-probe-punkt-1-teil-1-leer-2.md").is_file()


def test_ohne_teile_an_menschen(git_repo, monkeypatch):
    repo = _repo(git_repo, "def add(a, b):\n    return a + b\n", "def add(a, b):\n    return a - b\n")
    aufrufe = _modell(monkeypatch, [_leer(), _leer()])
    assert _punkt(repo) == ("an_menschen", f"an den Menschen — {LEER}") and len(aufrufe) == 2


def test_fehler_ohne_ergebnis_bleibt_ungeprueft(repo, monkeypatch):
    aufrufe = _modell(monkeypatch, [lmrest.AntwortUnbrauchbar("LM Studio antwortet mit HTTP 500: x")])
    assert _punkt(repo) == ("ungeprueft", "nicht geprüft — Antwort unbrauchbar: LM Studio antwortet mit HTTP 500: x")
    assert len(aufrufe) == 1
