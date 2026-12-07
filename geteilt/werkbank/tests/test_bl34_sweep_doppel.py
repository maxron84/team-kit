"""Abnahme K25, Stufe 22 (BL-34, Entscheid K25 Nr. 7): Ein Fund mit gleicher Zusage und gleichem Ort wie ein offener
Fund ist ein Doppel: eine Notiz, das Beutebuch bleibt, kein neuer Fund. Erledigte Funde, andere Zusage oder anderer
Ort zählen nicht. Sitzung, Modell und auftrag_anlegen sind Attrappen, Repo unter tmp_path."""
import subprocess
from types import SimpleNamespace

import frank
import lmrest
import lmsteuerung
import sweep

PLAN = "plans/team-kaskade-9-probe.md"
FUND = ("### add zieht ab\n- **Schweregrad**: mittel\n- **Reproschritte**:\n  1. add(2, 3)\n"
        "- **Erwartung**: Zusicherung \"add  ADDIERT\": 5\n- **Realität**: -1\n")


def _buch(status, zusage="add addiert", ort="`src/rechner.py`"):
    return ("# Beutebuch\n\n## Funde\n\n### HM-5 — alt\n"
            f"- **Status**: {status}\n- **Erwartung**: Zusicherung \"{zusage}\": 5\n"
            f"- **Ort des Fixes**: {ort}\n- **Reproducer-Test**: `tests/test_hm5_rechner.py`\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


class _Sitzung:
    def __init__(self, url=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def modell(self, schluessel):
        return 0.5


def _punkt(git_repo, monkeypatch, buch):
    (git_repo / "src").mkdir()
    (git_repo / "plans").mkdir()
    (git_repo / "src" / "rechner.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    (git_repo / "plans" / "beutebuch.md").write_text(buch, encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "von")
    (git_repo / "src" / "rechner.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    _git(git_repo, "commit", "-q", "-am", "stand")
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **k: SimpleNamespace(
        text=FUND, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50, denk_token=10))
    monkeypatch.setattr(frank, "auftrag_anlegen", lambda *a, **k: (0, ""))
    von, stand = _git(git_repo, "rev-parse", "HEAD~1").strip(), _git(git_repo, "rev-parse", "HEAD").strip()
    return sweep.pruefe_punkt(git_repo, "marv", PLAN, 1, "rechner: add", ([], []), von, stand, ["src/rechner.py"])


def test_doppel_eines_offenen_funds(git_repo, monkeypatch, tmp_path):
    buch = _buch("an Frank übergeben")
    art, zeile = _punkt(git_repo, monkeypatch, buch)
    notiz = tmp_path / "protokoll-notizen" / "marv" / "team-kaskade-9-probe-punkt-1.md"
    assert (art, zeile) == ("vermutung", f"Doppel von HM-5: {notiz}")
    assert "Doppel von HM-5" in notiz.read_text(encoding="utf-8")
    assert (git_repo / "plans" / "beutebuch.md").read_text(encoding="utf-8") == buch
    assert _git(git_repo, "status", "--porcelain") == ""


def test_zusage_und_status_ohne_doppel():
    fund = {"Erwartung": ['Zusicherung "add  ADDIERT": 5']}
    assert sweep.zusage('x Zusicherung "Add\n addiert": 5') == "add addiert"
    assert sweep.doppel(_buch("Fix-Plan liegt vor"), fund, ["src/rechner.py"]) == "HM-5"
    assert sweep.doppel(_buch("erledigt (Frank-Fix, 1234567)"), fund, ["src/rechner.py"]) is None
    assert sweep.doppel(_buch("an Frank übergeben", zusage="add zieht ab"), fund, ["src/rechner.py"]) is None
    assert sweep.doppel(_buch("an Frank übergeben", ort="`src/andere.py`"), fund, ["src/rechner.py"]) is None


def test_anderer_fund_wird_fund(git_repo, monkeypatch):
    assert _punkt(git_repo, monkeypatch, _buch("an Frank übergeben", zusage="add zieht ab"))[0] == "fund"
