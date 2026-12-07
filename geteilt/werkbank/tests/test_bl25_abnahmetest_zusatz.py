"""Abnahme K24, Stufe 3 (BL-25): anfrage_test nimmt einen Zusatz, der direkt vor dem Namen der Testdatei steht;
abnahme_lokal reicht ihn durch. Ohne Zusatz wie bisher. Ohne Karte."""
from types import SimpleNamespace

import abnahmetest

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
ZUSATZ = "=== CODE AUS DER ERWARTUNG ===\n--- src/x.py: f ---\n```python\ndef f():\n    return 1\n```\n\n"


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, name):
        return 0.0


def test_zusatz_vor_der_testdatei(tmp_path):
    auftrag = SimpleNamespace(lesen=[], aendern=[], aufgabe="`f()` liefert 1.")
    mit = abnahmetest.anfrage_test(tmp_path, auftrag, "tests/test_x.py", abnahmetest.AUFTRAG_TEST, ZUSATZ)
    ohne = abnahmetest.anfrage_test(tmp_path, auftrag, "tests/test_x.py")
    assert mit.endswith(ZUSATZ + "=== TESTDATEI ===\ntests/test_x.py\n")
    assert mit == ohne.replace("=== TESTDATEI ===", ZUSATZ + "=== TESTDATEI ===")
    assert ohne.endswith("=== DATEIEN ===\n=== TESTDATEI ===\ntests/test_x.py\n")


def test_zusatz_als_schluesselwort(tmp_path):
    auftrag = SimpleNamespace(lesen=[], aendern=[], aufgabe="x")
    assert ZUSATZ in abnahmetest.anfrage_test(tmp_path, auftrag, "tests/test_x.py", zusatz=ZUSATZ)


def test_abnahme_lokal_reicht_den_zusatz_durch(tmp_path, monkeypatch):
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    gesehen = {}

    def schreiben(url, modell, anfrage, **kw):
        gesehen["anfrage"] = anfrage
        return {"text": GUT, "fehler": [], "versuche": 1, "prompt_token": 1, "ausgabe_token": 1, "denk_token": 0,
                "einlesen_s": 0.0, "erzeugen_s": 0.0}

    monkeypatch.setattr(abnahmetest.lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    erg = abnahmetest.abnahme_lokal(w, PLAN, 1, zusatz=ZUSATZ)
    assert erg["code"] == 0
    assert ZUSATZ + "=== TESTDATEI ===\ntests/test_modul.py\n" in gesehen["anfrage"]
