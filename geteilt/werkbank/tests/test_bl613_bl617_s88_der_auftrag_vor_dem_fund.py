"""Skizze H, Welle S88 (Kit-BL-613 bis Kit-BL-617): Der Auftrag des Menschen gilt vor einem Fund.

DER ANLASS (2026-12-26, Kaskade 2 in `Feld N`)
    Marv verlangte von einer Funktion, eine Eingabe abzulehnen, die laut Auftrag eine andere ablehnt, mit einer Meldung,
    die dort wörtlich steht. Franks Fix dafür machte zwei Abnahmetests rot und wurde zurückgenommen. Axel sah weder sie
    noch den Auftrag und nannte einen von ihnen als Ursache; stand riet darauf „A (empfohlen) — der Frank-Fix passt ihn
    an“, und der Berater trug es vor, mit dem Verhalten des zurückgenommenen Fixes, als zeigte es das Programm. Der
    Owner wählte A; der Frank-Fix lief nicht mehr. Am nächsten Morgen, auf die Frage, ob die Fixes ins Kit sollen: „Ja“.
    In derselben Kaskade brach der erste Fix zu einem anderen Fund denselben Test, der zweite kam ohne aus: Ein roter
    Abnahmetest allein beweist keinen Fehlalarm.

WAS HIER GEPRUEFT WIRD
    (1) BL-613, zusagen: welche rot gewordenen Abnahmetests wörtlich etwas aus dem Auftrag prüfen, und wann ein Fund dem
        Auftrag widerspricht.
    (2) BL-613, frankfix, stand, fakten: Kein Frank-Fix passt so einen Test an; der Berater bekommt die richtige Frage,
        und frankfix --verwerfen HM-<n> trägt die Antwort ein.
    (3) BL-614, axel: Axel sieht die Tests und den Auftrag dazu; nennt er so einen Test als Ursache, fragt das Kit einmal
        nach und legt sonst Ursache Fund ab.
    (4) BL-615, sweep: Harry und Marv sehen, wer ihre Dateien benutzt, und melden nichts, was ein Aufrufer abfängt.
    (5) BL-616: Der Berater sagt über das Programm, was es heute tut.
    (6) BL-617, handabnahme: nummerierte Schritte ohne Codeblock zählen, und jeder zweite Aufruf nennt ein Ergebnis.
"""
import re
import subprocess
from pathlib import Path

import axel
import bauauftrag
import fakten
import frank
import frankfix
import handabnahme
import pytest
import stand
import sweep
import zusagen
from test_bl25_axel_fall import _erg, _modell, _protokoll
from test_bl487_s43_handabnahme import _antworten, _kaskade
from test_bl536_s58_das_diagramm import _commit, _schreibe

KIT = Path(zusagen.__file__).resolve().parents[2]
AUFTRAG = """Plan: Kaskade 2 — Mengen prüfen
Auftrag: Das Programm prüfe die Menge, die der Mensch eintippt.

---

## Entscheide

- Null Stück ist keine gültige Menge, das gehört in die Meldungen.

## Schnittstelle

- `src/menge.py`: `menge_aus_text(text)` gibt die Zahl zurück; ohne Zahl `ValueError` mit der Meldung
  „Keine Menge: {text}“.
- `src/pruefung.py`: `pruefe(text)` liest die Menge mit `menge_aus_text`; ist sie 0, `ValueError` mit der Meldung
  „Null Stück kauft niemand“.
- `src/anzeige.py`: `zeige(zahl)` gibt die Menge als Text aus, etwa „12 Stück“.
"""
MENGE = ('def menge_aus_text(text):\n    if not text.strip("-").isdigit():\n'
         '        raise ValueError(f"Keine Menge: {text}")\n    return int(text)\n')
PRUEFUNG = ('import menge\n\n\ndef pruefe(text):\n    zahl = menge.menge_aus_text(text)\n    if zahl == 0:\n'
            '        raise ValueError("Null Stück kauft niemand")\n    return zahl\n')
K2_STUFE2 = '''import pytest

import pruefung

MELDUNG = "Null Stück kauft niemand"


def test_null_wird_abgelehnt():
    with pytest.raises(ValueError, match="Null Stück kauft niemand"):
        pruefung.pruefe("0")


def test_die_meldung_ueber_einen_namen():
    with pytest.raises(ValueError) as e:
        pruefung.pruefe("0")
    assert MELDUNG in str(e.value)


def test_ohne_zahl():
    with pytest.raises(ValueError, match="Keine Menge: zwölf"):
        pruefung.pruefe("zwölf")


def test_fuenf():
    eingabe = "Null Stück kauft niemand"
    with pytest.raises(ValueError):
        pruefung.pruefe(eingabe)
    assert pruefung.pruefe("5") == 5
'''
BUCH = """# Beutebuch

## Funde

### HM-1 — Null umgeht die Prüfung
- **Status**: erledigt (Frank-Fix, 1234567)
- **Reproducer-Test**: `tests/test_hm1_pruefung.py`

### HM-2 — Null ohne Prüfung angenommen
- **Angreifer**: Marv (lokal)
- **Schweregrad**: hoch
- **Status**: an Mensch eskaliert
- **Reproschritte**: 1. `menge_aus_text('0')` aufrufen
- **Erwartung**: Zusicherung "Null Stück ist keine gültige Menge": `ValueError` mit „Keine Menge: 0“
- **Realität**: Die Funktion gibt 0 zurück.
- **Ort des Fixes**: `src/menge.py` (`menge_aus_text`)
- **Reproducer-Test**: `tests/test_hm2_menge.py`
"""
AKTE = """# AX-2 — Null ohne Prüfung angenommen (Bezug: HM-2)

## Root-Cause

Ursache: Test (tests/test_k2_stufe2.py). Er verlangt eine Meldung, die der Fund nicht zusagt.

## Schrittweiser Fix-Plan

1. In `tests/test_k2_stufe2.py` die Meldung ändern.
"""
MELDUNG = """# Frank lokal: HM-2, Exit 6

HM-2: volle Suite nach dem Fix rot (Code 1), Fix zurückgenommen
E   AssertionError: Regex pattern did not match.
=========================== short test summary info ============================
FAILED tests/test_k2_stufe2.py::test_null_wird_abgelehnt - AssertionError: Regex
FAILED tests/test_hm1_pruefung.py::test_hm1
2 failed, 7 passed in 0.31s
"""
FRANKFIX = "Fund: HM-2\nGeänderte Datei: tests/test_k2_stufe2.py\n"
ZITAT = "Null Stück kauft niemand"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _notiz(tmp_path, text=MELDUNG, hm="hm-2"):
    ordner = tmp_path / "protokoll-notizen" / "axel"
    ordner.mkdir(parents=True, exist_ok=True)
    (ordner / f"{hm}.md").write_text(text, encoding="utf-8")


@pytest.fixture
def projekt(git_repo, tmp_path):
    """Das Projekt nach dem Fehlalarm: HM-2 eskaliert, AX-2 nennt den Abnahmetest, Franks Meldung liegt da."""
    repro = "import menge\n\n\ndef test_hm2():\n    assert menge.menge_aus_text('0') is None\n"
    for name, inhalt in {"pyproject.toml": '[tool.pytest.ini_options]\npythonpath = ["src"]\n',
                         "src/menge.py": MENGE, "src/pruefung.py": PRUEFUNG, "plans/beutebuch.md": BUCH,
                         "plans/ermittlungsakten/AX-2.md": AKTE, "tests/test_k2_stufe2.py": K2_STUFE2,
                         "tests/test_hm1_pruefung.py": "def test_hm1():\n    assert True\n",
                         "plans/team-kaskade-2-mengen/auftrag.md": AUFTRAG,
                         "plans/team-kaskade-2-mengen/stufe-2/tests/test_k2_stufe2.py": K2_STUFE2,
                         "plans/frank/hm-2/stufe-1/tests/test_hm2_menge.py": repro}.items():
        _schreibe(git_repo, name, inhalt)
    f = frank.fund(BUCH, "HM-2")
    _schreibe(git_repo, frank.plan_pfad("HM-2"), frank.plan_text(f, ["src/menge.py"], [], git_repo))
    _commit(git_repo, "projekt nach dem Fehlalarm")
    _notiz(tmp_path)
    return git_repo


def _akte(repo, ursache):
    _schreibe(repo, "plans/ermittlungsakten/AX-2.md", AKTE.replace("Test (tests/test_k2_stufe2.py)", ursache))
    if _git(repo, "status", "--short"):
        _commit(repo, "akte")


# --- (1) BL-613: was ein Abnahmetest wörtlich aus dem Auftrag prüft ---------------------------------------------------

def test_rote_faelle_der_ausgabe():
    assert zusagen.rote(MELDUNG) == [("tests/test_k2_stufe2.py", "test_null_wird_abgelehnt"),
                                     ("tests/test_hm1_pruefung.py", "test_hm1")]
    assert zusagen.rote("ERROR tests/test_a.py\nFAILED tests/test_a.py::test_b[0]\nFAILED tests/test_a.py::test_b[1]\n"
                        ) == [("tests/test_a.py", None), ("tests/test_a.py", "test_b")]


def test_die_zitate_je_fall(projekt):
    auftrag = "plans/team-kaskade-2-mengen/auftrag.md"
    assert zusagen.zitate(projekt, "tests/test_k2_stufe2.py") == [
        ("test_null_wird_abgelehnt", ZITAT, auftrag), ("test_die_meldung_ueber_einen_namen", ZITAT, auftrag),
        ("test_ohne_zahl", "Keine Menge: {text}", auftrag)], "match=, ein Name, ein Platzhalter; keine bloße Eingabe"
    assert zusagen.zitate(projekt, "tests/test_k2_stufe2.py", ["test_fuenf"]) == []
    assert zusagen.zitate(projekt, "tests/test_hm1_pruefung.py") == [], "kein Abnahmetest einer Kaskade"
    _schreibe(projekt, "tests/test_k2_stufe2.py", "def kaputt(:\n")
    assert zusagen.zitate(projekt, "tests/test_k2_stufe2.py") == []


def test_ein_spaeterer_auftrag_zaehlt_mit(projekt):
    """plan passt einen vorhandenen Test an: Sein neuer Text steht im Auftrag der späteren Kaskade."""
    _schreibe(projekt, "plans/team-kaskade-3-anders/auftrag.md",
              "## Schnittstelle\n\n- `src/pruefung.py`: ist die Menge 0, die Meldung „Bitte mindestens eins“.\n")
    _schreibe(projekt, "plans/team-kaskade-1-alt/auftrag.md", "## Schnittstelle\n\n- „Ganz früher Text“\n")
    assert zusagen.auftraege(projekt, "tests/test_k2_stufe2.py") == [
        "plans/team-kaskade-3-anders/auftrag.md", "plans/team-kaskade-2-mengen/auftrag.md"]
    _schreibe(projekt, "tests/test_k2_stufe2.py", K2_STUFE2.replace(ZITAT, "Bitte mindestens eins"))
    assert zusagen.zitate(projekt, "tests/test_k2_stufe2.py", ["test_null_wird_abgelehnt"]) == [
        ("test_null_wird_abgelehnt", "Bitte mindestens eins", "plans/team-kaskade-3-anders/auftrag.md")]


@pytest.mark.parametrize("text, im_test, ja", [
    ("Null Stück kauft niemand", "ValueError: Null  Stück\nkauft niemand", True),
    ("Rang {i}. <name>", "Rang 3. Ada", True), ("Summe", "<td>Summe</td>", True), ("Summe", "Summen", False),
    ("Preis (netto)", "Preis (netto) 5", True), ("Preis (netto)", "Preis netto", False)])
def test_wann_ein_text_dasteht(text, im_test, ja):
    assert bool(zusagen._muster(text).search(im_test)) is ja


def test_ein_platzhalter_allein_zaehlt_nicht():
    assert zusagen._muster("{text}") is None and zusagen._muster("{a}: {b}") is None


def test_match_mit_masken(projekt):
    _schreibe(projekt, "plans/team-kaskade-2-mengen/auftrag.md", "## Schnittstelle\n\n- Meldung „Preis (netto) fehlt“\n")
    _schreibe(projekt, "tests/test_k2_stufe2.py",
              'import pytest\n\n\ndef test_a():\n    with pytest.raises(ValueError, match=r"Preis \\(netto\\) fehlt"):\n'
              "        pass\n")
    assert [z for _, z, _ in zusagen.zitate(projekt, "tests/test_k2_stufe2.py")] == ["Preis (netto) fehlt"]


@pytest.mark.parametrize("ursache, ja", [("Fund", True), ("Test (tests/test_k2_stufe2.py)", True), ("Code", False),
                                         ("Test (tests/test_hm1_pruefung.py)", False)])
def test_wann_ein_fund_dem_auftrag_widerspricht(projekt, ursache, ja):
    assert [(d, f, t) for d, f, t, _ in zusagen.gebrochen(projekt, "HM-2")] == [
        ("tests/test_k2_stufe2.py", "test_null_wird_abgelehnt", ZITAT)]
    _akte(projekt, ursache)
    assert zusagen.widerspricht(projekt, "HM-2") is ja


def test_ohne_franks_meldung_kein_urteil(projekt, tmp_path):
    for text in ("# Frank lokal: HM-2, Exit 6\n\nHM-2: Test ohne Änderung grün\n",
                 MELDUNG.replace("volle Suite nach dem Fix rot (Code 1), Fix zurückgenommen", "nicht behoben"),
                 MELDUNG.replace("tests/test_k2_stufe2.py::test_null_wird_abgelehnt", "tests/test_x.py::test_y")):
        _notiz(tmp_path, text)
        assert zusagen.gebrochen(projekt, "HM-2") == [] and not zusagen.widerspricht(projekt, "HM-2")
        assert zusagen.hinweis(projekt, "HM-2") == ""


def test_ein_test_der_nachweislich_falsch_ist_bleibt_anpassbar(projekt, monkeypatch):
    """Die Entscheidung des Owners zu S70 gilt weiter: Schreibt die Attrappe erfundene Felder fest, darf der Frank-Fix."""
    assert zusagen.geschuetzt(projekt, "HM-2", "tests/test_k2_stufe2.py") == [ZITAT]
    monkeypatch.setattr(zusagen.dienstfelder, "erfundene_felder", lambda test, wurzel: ["standingGroups"])
    assert zusagen.geschuetzt(projekt, "HM-2", "tests/test_k2_stufe2.py") == []
    assert zusagen.gebrochen(projekt, "HM-2") == [] and zusagen.abschnitt(projekt, MELDUNG) == ""
    assert "A (empfohlen) — der Frank-Fix passt ihn an" in frankfix.freigabe_hinweis(projekt, "HM-2")


def test_ohne_meldung_schuetzen_alle_faelle(projekt, tmp_path):
    (tmp_path / "protokoll-notizen" / "axel" / "hm-2.md").unlink()
    assert zusagen.geschuetzt(projekt, "HM-2", "tests/test_k2_stufe2.py") == [ZITAT, "Keine Menge: {text}"]


# --- (2) BL-613: was der Berater liest, und der Weg hinaus -------------------------------------------------------------

def test_der_hinweis_zum_fehlalarm(projekt):
    satz = zusagen.hinweis(projekt, "HM-2")
    for teil in (("tests/test_k2_stufe2.py::test_null_wird_abgelehnt rot; das Kit hat ihn zurückgenommen, und heute "
                  "sind sie grün"), f"wörtlich verlangt: „{ZITAT}“", "Das Programm tut heute also, was der Auftrag sagt",
                 "nicht, was es mit Franks Fix tat", "A (empfohlen) — HM-2 nicht weiter verfolgen; B — das Programm soll",
                 "Auf A fährst du selbst: python3 team/werkbank/werkbank.py frankfix --verwerfen HM-2"):
        assert teil in satz, teil
    _akte(projekt, "Code")
    satz = zusagen.hinweis(projekt, "HM-2")
    assert "Ob der Fund oder nur der Fix falsch ist, sagt das nicht" in satz and "nicht weiter verfolgen; B" not in satz
    assert "Zeigt es ihm etwas Falsches oder stürzt es ab, frag ihn: A (empfohlen) — die nächste Kaskade" in satz
    assert "Merkt er nichts, weil eine andere Stelle den Fall abfängt, ist B empfohlen." in satz
    for status in ("an Axel übergeben", "Fix-Plan liegt vor", "überholt (x)"):
        _schreibe(projekt, "plans/beutebuch.md", BUCH.replace("an Mensch eskaliert", status))
        assert zusagen.hinweis(projekt, "HM-2") == "", status


def test_kein_frank_fix_passt_den_test_an(projekt):
    assert frankfix.freigabe_hinweis(projekt, "HM-2") == "", "bis S87: A (empfohlen) — der Frank-Fix passt ihn an"
    with pytest.raises(frankfix.FrankfixFalsch) as e:
        frankfix.freigabe_pruefen(projekt, "HM-2", ["tests/test_k2_stufe2.py"])
    assert (f"tests/test_k2_stufe2.py prüft wörtlich, was der Auftrag verlangt („{ZITAT}“); ihn ändert nur ein neuer "
            "Auftrag (Kit-BL-613)") in str(e.value) and "frankfix --verwerfen HM-2" in str(e.value)
    _schreibe(projekt, frankfix.pfad(), FRANKFIX)
    _commit(projekt, "docs(plan): Frank-Fix angelegt")
    assert "Kit-BL-613" in frankfix.vorpruefung(projekt) and frankfix.main([], projekt) == frankfix.EXIT_FALSCH
    assert _git(projekt, "status", "--short") == "", "der wartende Frank-Fix aus dem Feld ändert nichts"


def test_verwerfen_traegt_den_entscheid_ein(projekt, capsys):
    _schreibe(projekt, frankfix.pfad(), FRANKFIX)
    _commit(projekt, "docs(plan): Frank-Fix angelegt")
    assert frankfix.main(["--verwerfen", "hm-2"], projekt) == 0
    status = "überholt (vom Menschen nicht weiter verfolgt, AX-2)"
    assert f"HM-2: {status}, committet; aus plans/frankfix.md genommen." in capsys.readouterr().out
    assert frank.fund((projekt / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-2")["status"] == status
    assert not (projekt / frankfix.pfad()).exists() and _git(projekt, "status", "--short") == ""
    assert _git(projekt, "log", "-1", "--format=%s").strip() == f"docs(beute): HM-2 {status}"
    assert frankfix.main(["--verwerfen", "HM-2"], projekt) == frankfix.EXIT_FALSCH
    assert "HM-2 ist schon überholt" in capsys.readouterr().err
    assert frankfix.main(["--verwerfen", "HM-9"], projekt) == frankfix.EXIT_FALSCH


def test_verwerfen_laesst_andere_eintraege_und_einen_unsauberen_baum(projekt, capsys):
    rest = "Aus: notizen/marv/x.md\n"
    _schreibe(projekt, frankfix.pfad(), f"{FRANKFIX}\n{rest}")
    assert frankfix.main(["--verwerfen", "HM-2"], projekt) == frankfix.EXIT_FALSCH
    assert "Baum nicht sauber" in capsys.readouterr().err
    _commit(projekt, "docs(plan): Frank-Fix angelegt")
    assert frankfix.main(["--verwerfen", "HM-2"], projekt) == 0
    text = (projekt / frankfix.pfad()).read_text(encoding="utf-8")
    assert "HM-2" not in text and rest.strip() in text and _git(projekt, "status", "--short") == ""


def test_stand_stellt_die_richtige_frage(projekt, capsys):
    _kaskade(projekt, 1)
    _antworten(projekt, 1, "A")
    stand.stand(projekt)
    aus = capsys.readouterr().out
    zeile = next(z for z in aus.splitlines() if z.startswith("Kein Frank-Fix für HM-2: "))
    assert "A (empfohlen) — HM-2 nicht weiter verfolgen" in zeile
    assert "Frank-Fix mit Freigabe" not in aus and "Akte AX-2: Ursache: Test" not in aus
    assert "Eskaliert: Jeden Fund vorher gegen die Entscheide" not in aus, "das hat das Kit schon getan"


def test_fakten_nennen_keinen_fehler_des_programms(projekt, monkeypatch, capsys):
    rot = {"quelle": "plans/frank/x.py", "gruen": False, "rot": True, "ausgabe": "1 failed in 0.02s"}
    assert fakten.franks_zeile("tests/test_hm2_menge.py", rot).endswith("Der Fehler besteht.")
    assert "Sie verlangt, was dem Auftrag widerspricht" in fakten.franks_zeile("tests/test_hm2_menge.py", rot, True)
    monkeypatch.setattr(fakten, "WURZEL", projekt)
    monkeypatch.chdir(projekt)
    fund = {"nummer": "HM-2", "schweregrad": "hoch", "status": "an Mensch eskaliert", "titel": "Null", "angreifer": "Marv"}
    f = {"n": 2, "funde": [fund], "plan": "plans/team-kaskade-2-mengen.md", "seit": 0, "protokoll": [], "fragen": ""}
    for name in ("behoben_bewiesen", "logs", "notizen_der_rollen"):
        monkeypatch.setattr(fakten, name, lambda *_: [])
    monkeypatch.setattr(fakten, "vorige", lambda *_: None)
    fakten.antwort_5(f)
    aus = capsys.readouterr().out
    assert "- Fund HM-2: an Mensch eskaliert. Franks Fix für HM-2 machte" in aus and "--verwerfen HM-2" in aus


# --- (3) BL-614: Axel -------------------------------------------------------------------------------------------------

TEST = "### Ursache\nTest tests/test_k2_stufe2.py: verlangt mehr.\n### Warum Franks Versuche scheiterten\nx\n### Fix-Plan\n1. y\n"
FUND = TEST.replace("Test tests/test_k2_stufe2.py: verlangt mehr.", "Fund: Die 0 lehnt pruefe ab, so steht es im Auftrag.")
CODE = TEST.replace("Test tests/test_k2_stufe2.py: verlangt mehr.", "Code: Es geht auch ohne den Test zu brechen.")


@pytest.fixture
def fall(projekt):
    _schreibe(projekt, "plans/beutebuch.md", BUCH.replace("an Mensch eskaliert", frank.AN_AXEL))
    (projekt / "plans/ermittlungsakten/AX-2.md").unlink()
    _commit(projekt, "docs(beute): HM-2 an Axel")
    return projekt


def _antworten_von(monkeypatch, *texte):
    """sweep.suche antwortet der Reihe nach mit texte; liefert die Anfragen."""
    _modell(monkeypatch, [])
    anfragen, rest = [], list(texte)

    def suche(url, modell, text):
        anfragen.append(text)
        return [(_erg(rest.pop(0)), "", 1.0)]
    monkeypatch.setattr(axel.sweep, "suche", suche)
    return anfragen


def test_axel_sieht_die_tests_und_den_auftrag(fall, monkeypatch):
    anfragen = _antworten_von(monkeypatch, FUND)
    code, meldung = axel.ermittle(fall, "HM-2")
    assert code == 0 and "Ursache Fund" in meldung and meldung.endswith(f"Status {frank.AN_MENSCH}")
    text, = anfragen
    for teil in ("=== ABNAHMETESTS, DIE FRANKS FIX ROT MACHTE ===", "Nenne keinen von ihnen als Ursache Test.",
                 "--- tests/test_k2_stufe2.py ---", "def test_null_wird_abgelehnt():",
                 f"Wörtlich aus dem Auftrag: „{ZITAT}“", "=== WAS DER AUFTRAG DAZU SAGT ===",
                 "- `src/menge.py`: `menge_aus_text(text)`", "- `src/pruefung.py`: `pruefe(text)`",
                 "Frag zuerst, was jemand am Programm merkt", "=== WER DIESE DATEIEN BENUTZT ===",
                 "--- src/pruefung.py ---"):
        assert teil in text, teil
    assert "def test_fuenf" not in text and "`src/anzeige.py`" not in text, "nur, was dazugehört"
    assert "tests/test_hm1_pruefung.py ---" not in text, "ein Reproducer ist kein Abnahmetest"
    assert zusagen.widerspricht(fall, "HM-2") and "nicht weiter verfolgen" in zusagen.hinweis(fall, "HM-2")


@pytest.mark.parametrize("zweite, ursache, status", [(CODE, "Code", frank.FIX_PLAN), (FUND, "Fund", frank.AN_MENSCH),
                                                     (TEST, "Fund", frank.AN_MENSCH), ("Hm.", "Fund", frank.AN_MENSCH)])
def test_ein_geschuetzter_test_ist_keine_ursache(fall, monkeypatch, tmp_path, zweite, ursache, status):
    anfragen = _antworten_von(monkeypatch, TEST, zweite)
    code, meldung = axel.ermittle(fall, "HM-2")
    assert code == 0 and f"Ursache {ursache}" in meldung and meldung.endswith(f"Status {status}"), meldung
    assert len(anfragen) == 2 and anfragen[1].startswith(anfragen[0])
    assert ("=== DEINE LETZTE ANTWORT GILT NICHT ===\nSie nennt tests/test_k2_stufe2.py als Ursache. Der Test prüft "
            f"wörtlich, was der Mensch im Auftrag verlangt: „{ZITAT}“.") in anfragen[1]
    assert [z["quelle"].split("#")[1] for z in _protokoll(tmp_path)] == ["akte", "akte-2"]
    akte = (fall / "plans/ermittlungsakten/AX-1.md").read_text(encoding="utf-8")
    assert ("das Kit lässt das nicht gelten (Kit-BL-613)" in akte) is (zweite in (TEST, "Hm."))


def test_ohne_roten_abnahmetest_bleibt_axels_anfrage(fall, monkeypatch, tmp_path):
    _notiz(tmp_path, "# Frank lokal: HM-2, Exit 6\n\nHM-2: nicht behoben (bau Exit 6)\n")
    anfragen = _antworten_von(monkeypatch, CODE)
    axel.ermittle(fall, "HM-2")
    assert len(anfragen) == 1 and "ABNAHMETESTS, DIE FRANKS FIX" not in anfragen[0]
    assert "=== WER DIESE DATEIEN BENUTZT ===" not in anfragen[0], "sonst wie bisher"


def test_die_akte_des_kits_ist_in_form():
    akte = axel.lies_akte(zusagen.akte_fund("tests/test_k2_stufe2.py", [ZITAT]))
    assert (akte["ursache"], akte["test"]) == ("Fund", None)


def test_zu_gross_fuer_eine_zweite_anfrage(fall, monkeypatch):
    anfragen = _antworten_von(monkeypatch, TEST)
    echt = bauauftrag.modell_fuer
    monkeypatch.setattr(axel.bauauftrag, "modell_fuer",
                        lambda text: None if "GILT NICHT" in text else echt(text))
    code, meldung = axel.ermittle(fall, "HM-2")
    assert code == 0 and "Ursache Fund" in meldung and len(anfragen) == 1


# --- (4) BL-615: Harry und Marv sehen, wer ihre Dateien benutzt -------------------------------------------------------

ANZEIGE = 'import pruefung\n\n\ndef zeige(text):\n    try:\n        return pruefung.pruefe(text)\n    except ValueError as e:\n        return str(e)\n'
FREMD = "def menge_aus_text_alt():\n    return 1\n"


def _dateien(abschnitt):
    return re.findall(r"^--- (\S+) ---\n(.*)$", abschnitt, re.MULTILINE)


def test_die_aufrufer_ueber_zwei_stufen(projekt):
    _schreibe(projekt, "src/anzeige.py", ANZEIGE)
    _schreibe(projekt, "src/fremd.py", FREMD)
    text = sweep.rufer(projekt, {"src/menge.py": MENGE})
    assert text.startswith(f"\n{sweep.RUFER}\n") and "Fängt ein Aufrufer den Fall ab, ist es keiner." in text
    assert _dateien(text) == [("src/pruefung.py", "```python"), ("src/anzeige.py", "```python")], "die nächsten zuerst"
    assert "return pruefung.pruefe(text)" in text and "menge_aus_text_alt" not in text, "nur ganze Namen"
    assert sweep.rufer(projekt, {"src/anzeige.py": ANZEIGE}) == "", "niemand ruft sie auf"
    assert sweep.rufer(projekt / "leer", {"src/menge.py": MENGE}) == ""


def test_ein_grosser_aufrufer_nur_mit_den_teilen_die_ihn_nennen(projekt):
    gross = PRUEFUNG + "\n\ndef anderes():\n    return 1\n" + "# x\n" * 200
    _schreibe(projekt, "src/pruefung.py", gross)
    _schreibe(projekt, "src/anzeige.py", ANZEIGE)
    text = sweep.rufer(projekt, {"src/menge.py": MENGE}, hoechstens=250)
    assert "def pruefe(text):" in text and "def anderes" not in text
    assert _dateien(text)[1] == ("src/anzeige.py", "(benutzt sie auch, hier zu lang)"), "der Rest nur mit Namen"


def test_sie_stehen_nicht_mehr_in_der_anfrage(projekt, monkeypatch):
    """Seit Welle S89 (Kit-BL-622) stehen sie erst in der Gegenprobe eines Funds, sonst denkt die Rolle zu lang."""
    _schreibe(projekt, "plans/plan.md", "x\n")
    _commit(projekt, "plan")
    anfragen = _antworten_von(monkeypatch, "KEIN FUND")
    kopf = _git(projekt, "rev-parse", "HEAD").strip()
    art, _ = sweep.pruefe_punkt(projekt, "marv", "plans/plan.md", 1, "menge.menge_aus_text: gibt die Zahl zurück.",
                                ([], []), kopf, kopf, ["src/menge.py", "src/pruefung.py"])
    assert art == "ohne" and len(anfragen) == 1
    assert "--- src/pruefung.py ---" not in anfragen[0] and "WER DIESE DATEIEN BENUTZT" not in anfragen[0]


# --- (6) BL-617: die Schritte der Handabnahme --------------------------------------------------------------------------

IM_BROWSER = ("## Schritte\n1. Im Ordner des Projekts: `php -S localhost:8000 -t src` (Strg+C beendet es).\n"
              "2. Im Browser `http://localhost:8000/` öffnen: Du siehst die Liste.\n"
              "3. Menge `12`, Text `Milch` eintragen und speichern.\n   Du siehst eine neue Zeile.\n")


def test_nummerierte_schritte_ohne_codeblock():
    assert len(handabnahme.punkte(IM_BROWSER)) == 3 and "neue Zeile" in handabnahme.punkte(IM_BROWSER)[2]
    assert handabnahme.schritte(IM_BROWSER) == [["php -S localhost:8000 -t src"], [], []], "12 und Milch sind Eingaben"
    assert handabnahme.schritte_fehler(IM_BROWSER) == []
    viele = "## Schritte\n" + "".join(f"{i}. Klick {i}\n" for i in range(1, 8))
    assert handabnahme.schritte_fehler(viele) == ["7 Schritte, höchstens 5"]
    attrappe = "## Schritte\n1. Fahr `bash -c 'echo x'`.\n"
    assert handabnahme.schritte_fehler(attrappe) == [
        "Schritt 1: bash -c gehört in einen Test, nicht zum Ausprobieren"]
    block = "## Schritte\n1. Start:\n\n```bash\nbash src/x.sh\n```\n2. Klick.\n"
    assert handabnahme.schritte(block) == [["bash src/x.sh"]] and handabnahme.schritte("## Schritte\n\nText\n") == []


def test_jeder_zweite_aufruf_nennt_ein_ergebnis(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    erster = capsys.readouterr().out
    assert "1. Schreib unter „## Schritte“" in erster and "Die Schritte passen" not in erster
    handabnahme.main([], git_repo)
    ohne = capsys.readouterr().out
    assert "Geprüft ist noch nichts: Unter „## Schritte“ steht kein Schritt." in ohne and "1. Schreib unter" in ohne
    pfad = git_repo / handabnahme.datei(1)
    text = pfad.read_text(encoding="utf-8")
    pfad.write_text(text.replace("## Schritte\n", IM_BROWSER), encoding="utf-8")
    handabnahme.main([], git_repo)
    zweiter = capsys.readouterr().out
    assert "Die Schritte passen: Leg sie ihm vor" in zweiter and "3. Leg sie ihm so vor" in zweiter
    assert "**Wie war es?**" in zweiter and "4. Seine Antwort schreibst du wörtlich" in zweiter
    assert "1. Schreib unter" not in zweiter and "Was die Kaskaden zusagen" not in zweiter, "nur noch das Ergebnis"
    pfad.write_text(text.replace("## Schritte\n", IM_BROWSER + "4. a\n5. b\n6. c\n"), encoding="utf-8")
    handabnahme.main([], git_repo)
    falsch = capsys.readouterr().out
    assert "6 Schritte, höchstens 5" in falsch and "1. Schreib unter" in falsch


# --- (5) BL-616 und die Regeln des Beraters ----------------------------------------------------------------------------

def _text(*teile):
    pfad = KIT.joinpath(*teile)
    if not pfad.is_file():
        pytest.skip(f"{pfad.name} liegt hier nicht (Installation des Projekts)")
    return " ".join(pfad.read_text(encoding="utf-8").split())


def test_die_regeln_des_beraters():
    regeln = _text("bootstrap", "consultant.md")
    for teil in ("Sagt `stand` „Kein Frank-Fix für HM-<n>“ oder nennen die Belege „Der Auftrag gilt vor dem Fund“",
                 "Kein Fix passt den Test an, und du stellst genau die Frage, die dort steht (Kit-BL-613).",
                 "Was du dem Menschen über das Programm sagst, gilt für das Programm von heute",
                 "ist der zurückgenommen, tut das Programm das nicht (Kit-BL-616).", "`--verwerfen HM-<n>`"):
        assert teil in regeln, teil
