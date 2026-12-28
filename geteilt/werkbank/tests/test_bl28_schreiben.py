"""Abnahme K15, Stufe 6 (BL-28): test_schreiben prüft mit aufgabe und wurzel die Importe und lässt den
Test gegenlesen; ein gültiger Einwand gibt einen neuen Versuch. abnahme_lokal reicht Aufgabe, Wurzel
und neu weiter. Ohne Karte: Server- und lms-Attrappe."""
import json
from pathlib import Path

import abnahmetest
import abschluss
import protokoll
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
ANFRAGE = "Schreib den Abnahmetest.\n"
AUFGABE = "`f()` liefert 1."
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
FALSCH = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 2\n"
BAUANTRAG = "import bauantrag\n\n\ndef test_eins():\n    assert bauantrag.f() == 1\n"
EINWAND = 'test_eins: "`f()` liefert 1." der Test erwartet 2'
PLAN = "plans/team-kaskade-9-probe.md"
QUELLE = "plans/team-kaskade-9-probe/stufe-1/tests/test_modul.py"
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


def _schreiben(antworten, **extra):
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        erg = abnahmetest.test_schreiben(a.url, MODELL_TURBO, ANFRAGE, **extra)
        anfragen = list(a.anfragen)
    return erg, [x["koerper"]["messages"][0]["content"][0]["text"] for x in anfragen]


def test_gegenleser_sagt_ok(tmp_path):
    w = _wurzel(tmp_path)
    erg, texte = _schreiben([GUT, "OK"], aufgabe=AUFGABE, wurzel=w)
    assert (erg["text"], erg["fehler"], erg["versuche"]) == (GUT, [], 1)
    assert texte == [ANFRAGE, abnahmetest.anfrage_gegenleser(AUFGABE, GUT)]
    assert (erg["prompt_token"], erg["ausgabe_token"], erg["denk_token"]) == (200, 40, 10)


def test_einwand_mit_zitat_gibt_einen_neuen_versuch(tmp_path):
    w = _wurzel(tmp_path)
    erg, texte = _schreiben([FALSCH, EINWAND, GUT, "OK"], aufgabe=AUFGABE, wurzel=w)
    assert (erg["text"], erg["versuche"], len(texte)) == (GUT, 2, 4)
    assert texte[2] == abschluss.wiederholung_menschen(ANFRAGE, FALSCH.strip(), [EINWAND], MODELL_TURBO)


def test_einwand_ohne_zitat_zaehlt_nicht(tmp_path):
    w = _wurzel(tmp_path)
    erg, texte = _schreiben([GUT, 'test_eins: "steht nicht in der Aufgabe" x'], aufgabe=AUFGABE, wurzel=w)
    assert (erg["text"], erg["versuche"], len(texte)) == (GUT, 1, 2)


def test_unbekanntes_modul_ohne_gegenleser(tmp_path):
    w = _wurzel(tmp_path)
    erg, texte = _schreiben([BAUANTRAG, GUT, "OK"], aufgabe=AUFGABE, wurzel=w)
    assert (erg["text"], erg["versuche"], len(texte)) == (GUT, 2, 3)
    assert texte[1] == abschluss.wiederholung_menschen(
        ANFRAGE, BAUANTRAG.strip(), ["Unbekanntes Modul: bauantrag"], MODELL_TURBO)


def test_ein_gegenleser_ohne_antwort_kostet_keinen_guten_test(tmp_path):
    """Bis Welle S98 warf eine leere Antwort des Gegenlesers den Test weg; jetzt fragt das Kit ihn einmal nach, und ohne
    Antwort gilt der Test (Kit-BL-698)."""
    w = _wurzel(tmp_path)
    erg, texte = _schreiben([GUT, "", "OK"], aufgabe=AUFGABE, wurzel=w)
    assert (erg["text"], erg["versuche"], len(texte)) == (GUT, 1, 3) and texte[1] == texte[2] != ANFRAGE
    erg, texte = _schreiben([GUT, "", ""], aufgabe=AUFGABE, wurzel=w)
    assert (erg["text"], erg["versuche"], len(texte)) == (GUT, 1, 3)


def test_ohne_aufgabe_wie_bisher():
    erg, texte = _schreiben([GUT])
    assert (erg["text"], erg["versuche"], texte) == (GUT, 1, [ANFRAGE])


def test_abnahme_lokal_reicht_aufgabe_wurzel_und_neu_weiter(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in (BAUANTRAG, GUT, "OK")]) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        erg = abnahmetest.abnahme_lokal(w, PLAN, 1)
        anfragen = list(a.anfragen)
    assert (erg["code"], erg["geschrieben"], erg["fehler"]) == (0, [QUELLE], [])
    assert (w / QUELLE).read_text(encoding="utf-8") == GUT and len(anfragen) == 3
    (z,) = protokoll.lies(tmp_path / "protokoll-notizen")
    assert (z["ergebnis"], z["versuch"], z["prompt_token"]) == ("ok", 2, 300)
