"""Abnahme K22, Stufe 5 (BL-25): Die Vorlage des Testschreibers ist wählbar; abnahme_lokal reicht Vorlage,
Gegenleser und Prüfung an anfrage_test und test_schreiben weiter, ohne Angabe wie bisher. Ohne Karte."""
from types import SimpleNamespace

import pytest

import abnahmetest

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Modul\n\n"
            "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul.py\n```\n")
QUELLE = "plans/team-kaskade-9-probe/stufe-1/tests/test_modul.py"
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, name):
        return 0.0


@pytest.fixture
def lauf(tmp_path, monkeypatch):
    """Wurzel mit Plan; test_schreiben als Attrappe, die Anfrage und Schlüsselwörter mitschreibt."""
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "src").mkdir()
    (w / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (w / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    gesehen = {}

    def schreiben(url, modell, anfrage, **kw):
        gesehen.update(kw, anfrage=anfrage)
        return {"text": GUT, "fehler": [], "versuche": 1, "prompt_token": 1, "ausgabe_token": 1, "denk_token": 0,
                "einlesen_s": 0.0, "erzeugen_s": 0.0}

    monkeypatch.setattr(abnahmetest.lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    return w, gesehen


def test_vorlage_des_testschreibers_waehlbar(tmp_path):
    auftrag = SimpleNamespace(lesen=[], aendern=[], aufgabe="`f()` liefert 1.")
    eigene = abnahmetest.anfrage_test(tmp_path, auftrag, "tests/test_x.py", "EIGENER SCHREIBER")
    assert eigene.startswith("EIGENER SCHREIBER\n\n=== AUFGABE ===\n`f()` liefert 1.")
    assert abnahmetest.anfrage_test(tmp_path, auftrag, "tests/test_x.py").startswith(abnahmetest.AUFTRAG_TEST + "\n\n")


def test_abnahme_lokal_reicht_alles_weiter(lauf):
    w, gesehen = lauf

    def pruefen(test):
        return []

    erg = abnahmetest.abnahme_lokal(w, PLAN, 1, vorlage="EIGENER SCHREIBER", gegenleser="EIGENER GEGENLESER",
                                    pruefen=pruefen)
    assert (erg["code"], erg["geschrieben"]) == (0, [QUELLE])
    assert gesehen["anfrage"].startswith("EIGENER SCHREIBER\n\n=== AUFGABE ===\n")
    assert (gesehen["gegenleser"], gesehen["pruefen"]) == ("EIGENER GEGENLESER", pruefen)


def test_ohne_angabe_wie_bisher(lauf):
    w, gesehen = lauf
    erg = abnahmetest.abnahme_lokal(w, PLAN, 1)
    assert erg["code"] == 0
    assert gesehen["anfrage"].startswith(abnahmetest.AUFTRAG_TEST + "\n\n=== AUFGABE ===\n")
    assert (gesehen["gegenleser"], gesehen["pruefen"]) == (abnahmetest.AUFTRAG_GEGENLESER, None)
