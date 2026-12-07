"""Abnahme K23, Stufe 5 (BL-25): ein Fokus-Punkt. Das Modell sucht mit den geänderten Dateien des Punkts; ein Fund
steht am Ende des Beutebuchs und wird über frank.auftrag_anlegen zum Auftrag für Frank, ohne roten Test eine Notiz
und das Beutebuch wie vorher. Sitzung, Modell und auftrag_anlegen sind Attrappen, Repo unter tmp_path."""
import json
import subprocess
from types import SimpleNamespace

import pytest

import frank
import lmrest
import lmsteuerung
import sweep

PLAN = "plans/team-kaskade-9-probe.md"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — alt\n- **Status**: erledigt (Frank-Fix, 1234567)\n"
        "- **Reproducer-Test**: `tests/test_hm7_x.py`\n")
FUND = ("### `rechner`: add zieht ab\n- **Schweregrad**: mittel\n- **Reproschritte**:\n  1. add(2, 3)\n"
        "- **Erwartung**: Zusicherung \"add addiert\": 5\n- **Realität**: -1\n")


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


def _modell(monkeypatch, antwort):
    anfragen = []

    def auftrag(url, modell, text, **_):
        anfragen.append(text)
        return SimpleNamespace(text=antwort, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50,
                               denk_token=10)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return anfragen


def _anlegen(monkeypatch, ergebnis):
    aufrufe = []

    def auftrag_anlegen(wurzel, f, aendern, lesen):
        aufrufe.append((f["hm"], aendern, lesen))
        if isinstance(ergebnis, BaseException):
            raise ergebnis
        return ergebnis
    monkeypatch.setattr(frank, "auftrag_anlegen", auftrag_anlegen)
    return aufrufe


def _punkt(repo, punkt="rechner: add", rolle="harry"):
    von, stand = _git(repo, "rev-parse", "HEAD~1").strip(), _git(repo, "rev-parse", "HEAD").strip()
    return sweep.pruefe_punkt(repo, rolle, PLAN, 1, punkt, (["so gewollt"], ["leere Eingabe"]), von, stand,
                              ["src/rechner.py"])


def test_fund_wird_auftrag_fuer_frank(repo, monkeypatch):
    _modell(monkeypatch, FUND)
    aufrufe = _anlegen(monkeypatch, (0, ""))
    assert _punkt(repo) == ("fund", "Fund HM-8")
    assert aufrufe == [("HM-8", ["src/rechner.py"], [])]
    text = (repo / "plans" / "beutebuch.md").read_text(encoding="utf-8")
    assert text.startswith(BUCH + "\n### HM-8 — `rechner`: add zieht ab\n- **Angreifer**: Harry (lokal)\n")
    assert text.endswith("- **Ort des Fixes**: `src/rechner.py`\n- **Reproducer-Test**: `tests/test_hm8_rechner.py`\n")
    assert _git(repo, "log", "-1", "--format=%s").strip() == "docs(beute): Harry lokal: HM-8 — `rechner`: add zieht ab"
    assert _git(repo, "status", "--porcelain") == ""


def test_auftrag_nennt_naht_diff_und_datei(repo, monkeypatch):
    anfragen = _modell(monkeypatch, "KEIN FUND")
    _anlegen(monkeypatch, (0, ""))
    _punkt(repo)
    assert len(anfragen) == 1 and anfragen[0].startswith(sweep.HARRY)
    for teil in ("=== NAHT ===\nrechner: add", "- so gewollt", "-    return a + b", "+    return a - b",
                 "--- src/rechner.py ---"):
        assert teil in anfragen[0], teil
    assert "ZUSATZPUNKTE" not in anfragen[0]


def test_kein_fund(repo, monkeypatch):
    _modell(monkeypatch, "KEIN FUND")
    aufrufe = _anlegen(monkeypatch, (0, ""))
    assert _punkt(repo) == ("ohne", "geprüft, ohne Befund")
    assert aufrufe == []


def test_ohne_roten_test_eine_notiz(repo, monkeypatch, tmp_path):
    _modell(monkeypatch, FUND)
    _anlegen(monkeypatch, (6, "HM-8: der Test schlägt ohne Fix nicht fehl"))
    notiz = tmp_path / "protokoll-notizen" / "marv" / "team-kaskade-9-probe-punkt-1.md"
    assert _punkt(repo, rolle="marv") == ("vermutung", f"Vermutung: {notiz}")
    assert "kein roter Test (Code 6)" in notiz.read_text(encoding="utf-8")
    assert (repo / "plans" / "beutebuch.md").read_text(encoding="utf-8") == BUCH
    assert _git(repo, "status", "--porcelain") == ""


def test_antwort_nicht_in_form_eine_notiz(repo, monkeypatch, tmp_path):
    _modell(monkeypatch, "Ich glaube, da ist etwas.")
    aufrufe = _anlegen(monkeypatch, (0, ""))
    assert _punkt(repo)[0] == "vermutung" and aufrufe == []
    notiz = tmp_path / "protokoll-notizen" / "harry" / "team-kaskade-9-probe-punkt-1.md"
    assert "Antwort nicht in Form" in notiz.read_text(encoding="utf-8")


def test_punkt_ohne_datei_bleibt_ungeprueft(repo, monkeypatch):
    anfragen = _modell(monkeypatch, FUND)
    assert _punkt(repo, punkt="die Hilfe der Werkbank")[0] == "ungeprueft"
    assert anfragen == []


def test_protokoll_je_suche(repo, monkeypatch, tmp_path):
    _modell(monkeypatch, "KEIN FUND")
    _anlegen(monkeypatch, (0, ""))
    _punkt(repo, rolle="marv")
    zeile = (tmp_path / "protokoll-notizen" / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()[-1]
    eintrag = json.loads(zeile)
    assert (eintrag["art"], eintrag["quelle"], eintrag["ergebnis"], eintrag["prompt_token"]) == (
        "marv", "plans/team-kaskade-9-probe.md#punkt-1", "ok", 100)


def test_strg_c_im_testschreiber_raeumt_auf(repo, monkeypatch):
    _modell(monkeypatch, FUND)
    _anlegen(monkeypatch, KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        _punkt(repo)
    assert (repo / "plans" / "beutebuch.md").read_text(encoding="utf-8") == BUCH


@pytest.mark.parametrize("ergebnis, fehler", [((4, "LM Studio weg"), lmsteuerung.LmStudioFehler),
                                              ((130, "abgebrochen"), KeyboardInterrupt)])
def test_lm_studio_weg_und_abbruch_im_testschreiber(repo, monkeypatch, ergebnis, fehler):
    _modell(monkeypatch, FUND)
    _anlegen(monkeypatch, ergebnis)
    with pytest.raises(fehler):
        _punkt(repo)
    assert _git(repo, "status", "--porcelain") == ""
