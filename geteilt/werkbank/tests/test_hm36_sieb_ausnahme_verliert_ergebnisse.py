"""HM-36: eine Aufgabe, die sich nicht als Repo schreiben lässt (Ersatzzeichen in den Daten), verwirft nicht
das ganze Sieb — sie ist untauglich mit Grund, die übrigen stehen in der Sieb-Datei; `repo` endet mit Exit 3."""
import json

from k5_hilfe import baue, messstand, lms_gerufen
from test_k5_humanevalfix_canitedit import HUMANEVALFIX


def _daten(tmp_path):
    gut = json.dumps(HUMANEVALFIX[0], ensure_ascii=False)
    schlecht = dict(HUMANEVALFIX[1], task_id="Python/99")
    text = json.dumps(schlecht, ensure_ascii=True)
    text = text.replace('"declaration": "', '"declaration": "\\ud83d', 1)    # einzelnes Ersatzzeichen
    assert "\\ud83d" in text
    return baue(tmp_path, {"humanevalfix/humanevalfix.jsonl": gut + "\n" + text + "\n"})


def test_sieb_behaelt_ergebnisse(tmp_path):
    daten = _daten(tmp_path)
    sieb = tmp_path / "sieb.json"
    r = messstand(tmp_path, "sieben", "--nur", "humanevalfix", "--daten", daten, "--arbeit", tmp_path / "arbeit",
                  "--sieb", sieb)
    assert r.returncode == 0, r.stderr[-2000:]
    assert lms_gerufen(tmp_path) == ""
    liste = {a["name"]: a for a in json.loads(sieb.read_text(encoding="utf-8"))["aufgaben"]}
    assert liste["python-0"]["tauglich"] is True
    assert liste["python-99"]["tauglich"] is False and liste["python-99"]["grund"] == "Ausnahme"


def test_repo_endet_mit_exit_3(tmp_path):
    r = messstand(tmp_path, "repo", "humanevalfix", "python-99", tmp_path / "repo", "--daten", _daten(tmp_path))
    assert r.returncode == 3, (r.returncode, r.stderr[-800:])
    assert "Traceback" not in r.stderr
