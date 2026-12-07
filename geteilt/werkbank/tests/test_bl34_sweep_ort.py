"""Abnahme K25, Stufe 23 (BL-34, Entscheid des Owners bei der Aushärtung): Der Fund nennt im Ort auch die Funktionen und
Klassen oberster Ebene, die er in Reproschritten, Erwartung oder Realität in Backticks nennt (auch modul.name oder
name(...)), in der Folge der Datei; ohne solche Namen wie bisher. Unter tmp_path."""
import subprocess
from types import SimpleNamespace

import frank
import lmrest
import lmsteuerung
import sweep

CODE = "def add(a, b):\n    return a - b\n\n\ndef sub(a, b):\n    return a - b\n\n\nclass Rechner:\n    pass\n"
FUND = {"titel": "t", "Schweregrad": "mittel", "Reproschritte": ["1. `rechner.sub(2, 3)` und `Rechner`"],
        "Erwartung": ['Zusicherung "add addiert": `add(2, 3)` ist 5'], "Realität": ["`fehlt()` gibt es nicht"]}
ANTWORT = ("### add zieht ab\n- **Schweregrad**: mittel\n- **Reproschritte**:\n  1. `add(2, 3)`\n"
           "- **Erwartung**: Zusicherung \"add addiert\": 5\n- **Realität**: -1\n")


class _Sitzung:
    def __init__(self, url=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def modell(self, schluessel):
        return 0.5


def test_ort_namen_in_der_folge_der_datei():
    assert sweep.ort_namen(FUND, {"src/rechner.py": CODE}) == ["add", "sub", "Rechner"]
    ohne = dict(FUND, Reproschritte=["1. add(2, 3)"], Erwartung=["5"])
    ohne["Realität"] = ["-1"]
    assert sweep.ort_namen(ohne, {"src/rechner.py": CODE}) == []


def test_block_mit_und_ohne_namen():
    mit = sweep.block("HM-8", "harry", FUND, ["src/rechner.py"], "tests/test_hm8_rechner.py", "s", ["add", "sub"])
    assert "- **Ort des Fixes**: `src/rechner.py` (`add`, `sub`)\n" in mit
    ohne = sweep.block("HM-8", "harry", FUND, ["src/rechner.py"], "tests/test_hm8_rechner.py", "s")
    assert "- **Ort des Fixes**: `src/rechner.py`\n" in ohne


def test_pruefe_punkt_schreibt_die_namen(git_repo, monkeypatch):
    def git(*args):
        return subprocess.run(["git", "-C", str(git_repo), *args], check=True, capture_output=True, text=True,
                              encoding="utf-8").stdout
    (git_repo / "src").mkdir()
    (git_repo / "plans").mkdir()
    (git_repo / "src" / "rechner.py").write_text(CODE.replace("a - b", "a + b", 1), encoding="utf-8")
    (git_repo / "plans" / "beutebuch.md").write_text("# Beutebuch\n\n## Funde\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "von")
    (git_repo / "src" / "rechner.py").write_text(CODE, encoding="utf-8")
    git("commit", "-q", "-am", "stand")
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **k: SimpleNamespace(
        text=ANTWORT, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50, denk_token=10))
    gesehen = {}

    def anlegen(wurzel, f, aendern, lesen):
        gesehen["block"] = f["block"]
        return 0, ""
    monkeypatch.setattr(frank, "auftrag_anlegen", anlegen)
    von, stand = git("rev-parse", "HEAD~1").strip(), git("rev-parse", "HEAD").strip()
    assert sweep.pruefe_punkt(git_repo, "harry", "plans/p.md", 1, "rechner: add", ([], []), von, stand,
                              ["src/rechner.py"])[0] == "fund"
    assert "- **Ort des Fixes**: `src/rechner.py` (`add`)\n" in gesehen["block"] + "\n"
