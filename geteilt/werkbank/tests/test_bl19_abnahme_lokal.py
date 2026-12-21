"""Abnahme K13, Stufe 6 (BL-19): abnahme_lokal lässt das lokale Modell jeden fehlenden Abnahmetest einer
Stufe schreiben, schreibt ihn exklusiv und genau eine Protokollzeile je Test. Ohne Karte: Attrappen von
Server und lms; Plan und Dateien unter tmp_path."""
import json
from pathlib import Path

import pytest

import abnahmetest
import bauauftrag
import lmrest
import protokoll
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/team-kaskade-9-probe.md"
QUELLE = "plans/team-kaskade-9-probe/stufe-1/tests/test_modul.py"
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
OHNE = "def test_a():\n    x = 1\n"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _wurzel(tmp_path):
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\npythonpath = ["src"]\n',
                                      encoding="utf-8")  # S63 (Kit-BL-550): wie die Karte tests.md
    return w


def _lms(tmp_path, monkeypatch):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    return zustand


def _lauf(tmp_path, monkeypatch, w, antworten):
    zustand = _lms(tmp_path, monkeypatch)
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        erg = abnahmetest.abnahme_lokal(w, PLAN, 1)
        anfragen = list(a.anfragen)
    return erg, anfragen, json.loads(zustand.read_text())


def _protokoll(tmp_path):
    return protokoll.lies(tmp_path / "protokoll-notizen")


def test_schreibt_fehlenden_test(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)
    erg, anfragen, lms = _lauf(tmp_path, monkeypatch, w, [GUT, "OK"])
    assert (erg["code"], erg["geschrieben"], erg["fehler"]) == (0, [QUELLE], [])
    assert (w / QUELLE).read_bytes() == GUT.encode("utf-8")
    assert len(anfragen) in (1, 2)  # K15: dazu der Gegenleser
    anfrage = anfragen[0]
    # Welle S10a (Kit-BL-400): vor dem Zusatz stehen die Karten des Wissens für den Testschreiber
    auftrag = bauauftrag.lies(w, PLAN, 1)
    assert anfrage["koerper"]["messages"][0]["content"][0]["text"] == abnahmetest.anfrage_test(
        w, auftrag, "tests/test_modul.py", zusatz=abnahmetest._wissen(w, auftrag.aufgabe))
    assert [x[1] for x in lms["aufrufe"] if x[:1] == ["load"]] == [MODELL_TURBO]
    (z,) = _protokoll(tmp_path)
    assert (z["art"], z["quelle"], z["modell"], z["ergebnis"], z["exit"], z["versuch"], z["prompt_token"]) == (
        "aushaertung", PLAN + "#stufe-1", MODELL_TURBO, "ok", 0, 1, 100 * len(anfragen))


def test_vorhandener_test_bleibt(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)
    (w / QUELLE).parent.mkdir(parents=True)
    (w / QUELLE).write_text("ALT\n", encoding="utf-8")
    erg, anfragen, lms = _lauf(tmp_path, monkeypatch, w, [GUT])
    assert (erg["code"], erg["geschrieben"], erg["fehler"]) == (0, [], [])
    assert (w / QUELLE).read_text(encoding="utf-8") == "ALT\n"
    assert anfragen == [] and lms["aufrufe"] == [] and _protokoll(tmp_path) == []


def test_drei_versuche_ohne_form(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)
    erg, anfragen, lms = _lauf(tmp_path, monkeypatch, w, [OHNE] * 3)
    assert (erg["code"], erg["geschrieben"], erg["fehler"]) == (6, [], ["Ohne Zusicherung: test_a"])
    assert len(anfragen) == 3 and not (w / QUELLE).exists()
    (z,) = _protokoll(tmp_path)
    assert (z["ergebnis"], z["exit"], z["versuch"], z["grund"], z["prompt_token"]) == (
        "fehler", 6, 3, "Ohne Zusicherung: test_a", 300)


def test_server_weg_ist_code_4(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)

    def weg(url, modell, anfrage, **_):
        raise lmrest.ServerNichtErreichbar("weg")

    monkeypatch.setattr(abnahmetest, "test_schreiben", weg)
    erg, anfragen, lms = _lauf(tmp_path, monkeypatch, w, [])
    assert (erg["code"], erg["geschrieben"], erg["fehler"]) == (4, [], ["weg"])
    assert not (w / QUELLE).exists()
    (z,) = _protokoll(tmp_path)
    assert (z["ergebnis"], z["exit"], z["versuch"]) == ("fehler", 4, None)


def test_zu_grosse_anfrage_laedt_nichts(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)
    zustand = _lms(tmp_path, monkeypatch)
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda text: None)
    with pytest.raises(bauauftrag.AuftragFalsch):
        abnahmetest.abnahme_lokal(w, PLAN, 1)
    assert json.loads(zustand.read_text())["aufrufe"] == [] and _protokoll(tmp_path) == []
