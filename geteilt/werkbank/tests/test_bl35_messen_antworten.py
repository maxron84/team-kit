"""Abnahme K28, Stufe 10 (BL-35): _ein_lauf zählt im Protokoll des inneren bau die Versuche mit leerer und mit
abgeschnittener Antwort (Grund mit Antwort unbrauchbar), auch in Teilen, und legt beide Zahlen in die Zeile; ohne
solche Versuche je 0."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "messstand"))
import messen  # noqa: E402
import protokoll  # noqa: E402

LEER = "Versuch 1: Antwort unbrauchbar: leere Antwort"
AB = "Versuch 2: Antwort unbrauchbar: Antwort abgeschnitten (finish_reason length bei max_tokens 900)"
TEIL = "Versuch 3, Teil 1 von 2 (a): Antwort unbrauchbar: leere Antwort"


def test_antworten_zaehlt():
    zeilen = [{"grund": LEER}, {"grund": AB}, {"grund": TEIL}, {"grund": "Versuch 4: Abnahme rot"}, {"grund": None}, {}]
    assert messen._antworten(zeilen, "leere Antwort") == 2
    assert messen._antworten(zeilen, "Antwort abgeschnitten") == 1
    assert messen._antworten([{"grund": "leere Antwort"}], "leere Antwort") == 0


def test_ein_lauf_legt_die_zahlen_in_die_zeile(tmp_path, monkeypatch):
    def bau(repo, env, trocken):
        ordner = Path(env["WERKBANK_NOTIZEN"])
        ordner.mkdir(parents=True, exist_ok=True)
        zeilen = [{"art": "bau", "versuch": 1, "grund": LEER, "exit": 6},
                  {"art": "bau", "versuch": 2, "grund": AB, "exit": 6},
                  {"art": "bau", "versuch": 3, "grund": None, "exit": 0, "commit": "abc"}]
        (ordner / protokoll.DATEINAME).write_text("".join(json.dumps(z) + "\n" for z in zeilen), encoding="utf-8")
        return 0, "", ""

    monkeypatch.setattr(messen.modell, "baue_repo", lambda a, repo: Path(repo).mkdir(parents=True))
    monkeypatch.setattr(messen.sieb, "_bau", bau)
    a = SimpleNamespace(benchmark="quixbugs", name="addiere", art="fix", teil="")
    code, _err, zeile = messen._ein_lauf(a, 1, tmp_path, {})
    assert code == 0
    assert (zeile["leer"], zeile["abgeschnitten"], zeile["versuche"], zeile["commit"]) == (1, 1, 3, "abc")


def test_ohne_unbrauchbare_je_null(tmp_path, monkeypatch):
    def bau(repo, env, trocken):
        ordner = Path(env["WERKBANK_NOTIZEN"])
        ordner.mkdir(parents=True, exist_ok=True)
        (ordner / protokoll.DATEINAME).write_text(json.dumps({"art": "bau", "versuch": 1, "exit": 0}) + "\n",
                                                  encoding="utf-8")
        return 0, "", ""

    monkeypatch.setattr(messen.modell, "baue_repo", lambda a, repo: Path(repo).mkdir(parents=True))
    monkeypatch.setattr(messen.sieb, "_bau", bau)
    _code, _err, zeile = messen._ein_lauf(SimpleNamespace(benchmark="b", name="n", art="fix", teil=""), 1, tmp_path, {})
    assert (zeile["leer"], zeile["abgeschnitten"]) == (0, 0)
