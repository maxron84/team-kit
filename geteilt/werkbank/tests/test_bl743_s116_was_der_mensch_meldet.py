"""Skizze H, Welle S116 (Kit-BL-743): Was der Mensch selbst meldet, erklärt das Kit nicht zum Fehlalarm.

DER ANLASS (2026-12-29, die erste Kaskade in PowerShell)
    Im Auftrag stand „Nächster Geburtstag: {name} wird {alter} am {TT.MM.JJJJ}.“ Das Programm zeigte dort das Datum der
    Geburt, und der Abnahmetest verlangte es so. Der Mensch meldete: Da muss der Tag stehen, an dem Anna Geburtstag hat.
    Franks Fix war richtig und machte nur den alten Test rot. Axel nannte ihn als Ursache; das Kit ließ es nicht gelten,
    weil der Test die Zeile aus dem Auftrag prüft, und auf die zweite Frage schrieb Axel „Fund. Die Erwartung
    widerspricht dem Code, der mit Absicht …“. stand riet, so einen Fund auf überholt zu setzen, und der Berater trug es
    dem Menschen als A vor.

WAS HIER GEPRUEFT WIRD
    (1) zusagen: Ein Text mit Platzhalter schützt den Test nicht vor dem, was der Mensch an dieser Stelle anders
        erwartet; jeder andere Text und jeder Fund von Harry oder Marv bleibt, wie er war.
    (2) axel: Er liest, wer den Fund meldete, und darf den Test nennen; der Mensch bekommt die Frage aus Welle S70.
    (3) testanpassung und bau: Der freigegebene Test prüft danach alles, was er wörtlich aus dem Auftrag prüfte.
    (4) stand, frankfix und der Berater empfehlen nie, einen selbst gemeldeten Fund auf überholt zu setzen.
"""
import subprocess
from pathlib import Path

import axel
import frank
import frankfix
import pytest
import stand
import testanpassung
import zusagen
from test_bl25_axel_fall import _erg, _modell, _protokoll
from test_bl487_s43_handabnahme import _antworten, _kaskade
from test_bl536_s58_das_diagramm import _commit, _schreibe

WERKBANK = Path(zusagen.__file__).resolve().parent  # im Kit geteilt/werkbank, im Projekt team/werkbank
BRIEFING = WERKBANK.parents[1] / "bootstrap" / "consultant.md"
TEST = "tests/test_k1_stufe3.py"
ZEILE = "Nächster Geburtstag: {name} wird {alter} am {TT.MM.JJJJ}."
AUFTRAG = f"""Plan: Kaskade 1 — Geburtstage
Auftrag: Das Programm zeigt, wer als Nächstes Geburtstag hat und wie alt er wird.

## Entscheide

- Freigabe A: eintragen und den nächsten Geburtstag zeigen.

## Schnittstelle

- `src/menue.py`: `zeige(liste, heute)` gibt eine Zeile „{ZEILE}“, gerechnet zum heutigen Datum; bei keinem Eintrag
  „Die Liste ist leer.“
"""
MENUE = ('def zeige(liste, heute):\n    if not liste:\n        return "Die Liste ist leer."\n    name, geboren = liste[0]\n'
         '    alter = int(heute[-4:]) - int(geboren[-4:])\n'
         '    return f"Nächster Geburtstag: {name} wird {alter} am {geboren}."\n')
STUFE3 = '''import menue


def test_leere_liste():
    assert menue.zeige([], "24.12.2026") == "Die Liste ist leer."


def test_naechster_geburtstag():
    text = menue.zeige([("Anna", "25.12.1990")], "24.12.2026")
    assert "Nächster Geburtstag: Anna wird 36 am 25.12.1990." in text


def test_bis_zum_ende():
    assert "Nächster Geburtstag: Ben wird 41 am 31.12.1985." in menue.zeige([("Ben", "31.12.1985")], "24.12.2026")
    assert menue.zeige([], "24.12.2026") == "Die Liste ist leer."
'''
BUCH = """# Beutebuch

## Funde

### HM-3 — Falsches Datum beim nächsten Geburtstag
- **Angreifer**: Mensch (Frank-Fix)
- **Schweregrad**: mittel
- **Status**: an Axel übergeben
- **Reproschritte**: 1. `zeige([("Anna", "12.05.1985")], "29.12.2026")`
- **Erwartung**: Zusicherung "Nächster Geburtstag: Anna wird 42 am 12.05.2027.": Das Datum ist der Tag, an dem der
  Geburtstag stattfindet, nicht das Geburtsdatum
- **Realität**: Das Menü zeigt „Nächster Geburtstag: Anna wird 42 am 12.05.1985.“
- **Ort des Fixes**: `src/menue.py`
- **Reproducer-Test**: `tests/test_hm3_menue.py`
"""
BERICHT = f"""# Übergabe: plans/frank/hm-3.md, Stufe 1

## Versuch 1

Grund:

```
Versuch 1: Abnahme grün, aber die Tests der geänderten Dateien sind rot (Code 1)
=========================== short test summary info ===========================
FAILED {TEST}::test_naechster_geburtstag - AssertionError: ...
1 failed, 14 passed in 2.30s
```

Antwort des Modells:

```
datei: src/menue.py
```

Testausgabe:

```
FAILED {TEST}::test_naechster_geburtstag - AssertionError: ...
```

## Der erste Auftrag
"""
REPRO = 'import menue\n\n\ndef test_hm3():\n    assert "12.05.2027" in menue.zeige([("Anna", "12.05.1985")], "29.12.2026")\n'
NENNT = f"### Ursache\nTest {TEST}: verlangt das Geburtsdatum.\n### Warum Franks Versuche scheiterten\nx\n### Fix-Plan\n1. y\n"
FUND = NENNT.replace(f"Test {TEST}: verlangt das Geburtsdatum.", "Fund: Die Erwartung widerspricht dem Code.")
MARV = "Marv (lokal)"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _notiz(tmp_path, name, text):
    pfad = tmp_path / "protokoll-notizen" / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")


@pytest.fixture
def projekt(git_repo, tmp_path):
    """Das Feld, bevor Axel urteilt: Franks Versuch war richtig und scheiterte am alten Test."""
    for name, inhalt in {"pyproject.toml": '[tool.pytest.ini_options]\npythonpath = ["src"]\n', "src/menue.py": MENUE,
                         "plans/beutebuch.md": BUCH, TEST: STUFE3, "plans/team-kaskade-1-geburtstage/auftrag.md": AUFTRAG,
                         f"plans/team-kaskade-1-geburtstage/stufe-3/{TEST}": STUFE3,
                         "plans/frank/hm-3/stufe-1/tests/test_hm3_menue.py": REPRO}.items():
        _schreibe(git_repo, name, inhalt)
    f = frank.fund(BUCH, "HM-3")
    _schreibe(git_repo, frank.plan_pfad("HM-3"), frank.plan_text({**f, "status": frank.OFFEN}, ["src/menue.py"], [], git_repo))
    _commit(git_repo, "docs(beute): HM-3 an Axel")
    _notiz(tmp_path, "axel/hm-3.md", "# Frank lokal: HM-3, Exit 6\n\nHM-3: nicht behoben (bau Exit 6)\n")
    _notiz(tmp_path, "bau/hm-3-stufe-1-20261229-161150.md", BERICHT)
    return git_repo


def _buch(repo, *ersatz):
    text = BUCH
    for alt, neu in ersatz:
        assert alt in text, alt
        text = text.replace(alt, neu)
    _schreibe(repo, "plans/beutebuch.md", text)
    return frank.fund(text, "HM-3")


# --- (1) was der Auftrag offen lässt ----------------------------------------------------------------------------------

def test_wer_den_fund_meldete(projekt):
    assert zusagen.vom_menschen(frank.fund(BUCH, "HM-3"))
    assert not zusagen.vom_menschen(_buch(projekt, ("Mensch (Frank-Fix)", MARV))) and not zusagen.vom_menschen(None)
    aus_rot = _buch(projekt, ("Falsches Datum beim nächsten Geburtstag\n", f"x\n- **Stand**: ({frankfix.ROT} {TEST})\n"))
    assert not zusagen.vom_menschen(aus_rot), "den machte das Kit aus einem roten Test"


@pytest.mark.parametrize("text, erwartung, ja", [
    (ZEILE, None, True),
    ("Die Liste ist leer.", 'Zusicherung "Die Liste ist leer.": fehlt', False),
    (ZEILE, 'Zusicherung "Anna hat am 12.05.2027 Geburtstag."', False),
    ("{name}", None, False)])
def test_ein_platzhalter_laesst_den_wert_offen(projekt, text, erwartung, ja):
    """Ein Text ohne Platzhalter steht fest, auch wenn der Mensch ihn nennt; und seine Erwartung zeigt dieselbe Zeile."""
    zeilen = BUCH[BUCH.index("Zusicherung"):BUCH.index("\n- **Realität**")]
    f = _buch(projekt, *([(zeilen, erwartung)] if erwartung else []))
    assert zusagen.offen(f, text) is ja


def test_der_alte_test_ist_nicht_mehr_geschuetzt(projekt):
    assert zusagen.geschuetzt(projekt, "HM-3", TEST) == [], "der rote Fall steht im Bericht von bau"
    _buch(projekt, ("Mensch (Frank-Fix)", MARV))
    assert zusagen.geschuetzt(projekt, "HM-3", TEST) == [ZEILE], "für Harry und Marv bleibt es, wie es war"


def test_ohne_bericht_und_mit_mehr_im_selben_fall(projekt, tmp_path):
    bericht = tmp_path / "protokoll-notizen/bau/hm-3-stufe-1-20261229-161150.md"
    bericht.write_text(BERICHT.replace("test_naechster_geburtstag", "test_bis_zum_ende"), encoding="utf-8")
    assert zusagen.geschuetzt(projekt, "HM-3", TEST) == [], "was der Fall sonst prüft, hält testanpassung fest"
    bericht.write_text(BERICHT.replace("test_naechster_geburtstag", "test_leere_liste"), encoding="utf-8")
    assert zusagen.geschuetzt(projekt, "HM-3", TEST) == ["Die Liste ist leer."], "der Fix brach etwas anderes"
    bericht.unlink()
    assert zusagen.geschuetzt(projekt, "HM-3", TEST) == [], "niemand weiß den Fall: Es ist die Zeile, die er meldet"


def test_auch_nach_einer_roten_vollen_suite(projekt, tmp_path):
    """Bricht erst die volle Suite, sieht Axel den Fall nicht als Zusage, und der Fund widerspricht dem Auftrag nicht."""
    text = (f"# Frank lokal: HM-3, Exit 6\n\nHM-3: {zusagen.ZURUECKGENOMMEN} (Code 1), Fix zurückgenommen\n"
            f"FAILED {TEST}::test_naechster_geburtstag - AssertionError\n")
    _notiz(tmp_path, "axel/hm-3.md", text)
    f = _buch(projekt, (frank.AN_AXEL, frank.AN_MENSCH))
    assert zusagen.gebrochen(projekt, "HM-3") == [] and zusagen.abschnitt(projekt, text, ["src/menue.py"], f) == ""
    f = _buch(projekt, (frank.AN_AXEL, frank.AN_MENSCH), ("Mensch (Frank-Fix)", MARV))
    assert [t for _, _, t, _ in zusagen.gebrochen(projekt, "HM-3")] == [ZEILE]
    assert "Nenne keinen von ihnen als Ursache Test." in zusagen.abschnitt(projekt, text, ["src/menue.py"], f)


# --- (2) Axel ---------------------------------------------------------------------------------------------------------

def _antworten_von(monkeypatch, *texte):
    _modell(monkeypatch, [])
    anfragen, rest = [], list(texte)

    def suche(url, modell, text):
        anfragen.append(text)
        return [(_erg(rest.pop(0)), "", 1.0)]
    monkeypatch.setattr(axel.sweep, "suche", suche)
    return anfragen


def test_axel_darf_den_alten_test_nennen(projekt, monkeypatch, tmp_path):
    """Bis S115 fragte das Kit noch einmal, und die Akte sagte „Ursache: Fund“."""
    anfragen = _antworten_von(monkeypatch, NENNT, FUND)
    code, meldung = axel.ermittle(projekt, "HM-3")
    assert code == 0 and "Ursache Test" in meldung and meldung.endswith(f"Status {frank.AN_MENSCH}"), meldung
    assert len(anfragen) == 1 and [z["quelle"].split("#")[1] for z in _protokoll(tmp_path)] == ["akte"]
    frage = frankfix.freigabe_hinweis(projekt, "HM-3")
    assert f"Axel nennt {TEST} als Ursache" in frage and "A (empfohlen) — der Frank-Fix passt ihn an" in frage
    assert frankfix.freigabe_pruefen(projekt, "HM-3", [TEST])["hm"] == "HM-3"


@pytest.mark.parametrize("wer, ja", [("Mensch (Frank-Fix)", True), (MARV, False)])
def test_axel_liest_wer_den_fund_meldete(projekt, monkeypatch, wer, ja):
    _buch(projekt, ("Mensch (Frank-Fix)", wer))
    if _git(projekt, "status", "--short"):
        _commit(projekt, "von Marv")
    anfragen = _antworten_von(monkeypatch, FUND)
    axel.ermittle(projekt, "HM-3")
    assert (axel.GEMELDET in anfragen[0]) is ja
    assert anfragen[0].index("=== FUND ===") < anfragen[0].index("=== FRANKS MELDUNG ===")


# --- (3) der freigegebene Test ----------------------------------------------------------------------------------------

def test_der_text_um_den_wert_herum_bleibt(projekt):
    richtig = STUFE3.replace("25.12.1990.", "25.12.2026.").replace("31.12.1985.", "31.12.2026.")
    assert testanpassung.wortlaut_weg(projekt, TEST, STUFE3, richtig) is None, "nur ein anderer Wert"
    ganz = STUFE3.replace('"Nächster Geburtstag: Anna wird 36 am 25.12.1990." in text', '"25.12.2026" in text')
    grund = testanpassung.wortlaut_weg(projekt, TEST, STUFE3, ganz)
    assert f"prüft nicht mehr, was der Auftrag wörtlich verlangt: „{ZEILE}“" in grund and "Kit-BL-743" in grund
    anderer = STUFE3.replace('24.12.2026")\n    assert menue.zeige([], "24.12.2026") == "Die Liste ist leer."',
                             '24.12.2026")\n    assert menue.zeige([], "24.12.2026") != ""')
    assert anderer != STUFE3 and "„Die Liste ist leer.“" in testanpassung.wortlaut_weg(projekt, TEST, STUFE3, anderer)
    assert testanpassung.pruefen(projekt, TEST, STUFE3, STUFE3 + "\n") is None


def test_bau_prueft_es_und_test_anpassen_nicht():
    assert "testanpassung.wortlaut_weg(" in (WERKBANK / "bau.py").read_text(encoding="utf-8")
    assert "wortlaut_weg" not in (WERKBANK / "testheute.py").read_text(encoding="utf-8"), (
        "bei Test anpassen: gilt, was das Programm heute tut, auch gegen den alten Auftrag")


# --- (4) was der Berater dem Menschen vorlegt -------------------------------------------------------------------------

def _eskaliert(repo, ursache, *ersatz):
    _buch(repo, (frank.AN_AXEL, frank.AN_MENSCH), *ersatz)
    _schreibe(repo, "plans/ermittlungsakten/AX-1.md",
              f"# AX-1 — Falsches Datum (Bezug: HM-3)\n\n## Root-Cause\n\nUrsache: {ursache}. Grund.\n")
    _commit(repo, "akte")


def _stand(repo, capsys):
    _kaskade(repo, 1)
    _antworten(repo, 1, "A")
    capsys.readouterr()
    stand.stand(repo)
    return capsys.readouterr().out


def test_kein_fehlalarm_was_der_mensch_sah(projekt, capsys):
    _eskaliert(projekt, "Fund")
    aus = _stand(projekt, capsys)
    zeile = next(z for z in aus.splitlines() if z.startswith("Vom Menschen gemeldet: "))
    for teil in ("HM-3 hat der Mensch selbst gemeldet; ein Fehlalarm ist es nicht", "Schlag ihm nicht vor, ihn auf überholt",
                 "(plans/ermittlungsakten/AX-1.md)", "A (empfohlen) — die nächste Kaskade behebt es",
                 "B — es bleibt, wie es heute ist", "frankfix --verwerfen HM-3"):
        assert teil in zeile, teil
    assert "Eskaliert: Jeden Fund vorher gegen die Entscheide" not in aus


def test_mit_freigabe_nur_die_eine_frage(projekt, capsys):
    _eskaliert(projekt, f"Test ({TEST})")
    aus = _stand(projekt, capsys)
    assert "Frank-Fix mit Freigabe für HM-3: " in aus and "Vom Menschen gemeldet" not in aus
    assert "Eskaliert: Jeden Fund vorher gegen die Entscheide" not in aus


def test_ein_fund_von_marv_wie_bisher(projekt, capsys):
    _eskaliert(projekt, "Fund", ("Mensch (Frank-Fix)", MARV))
    aus = _stand(projekt, capsys)
    assert "Eskaliert: Jeden Fund vorher gegen die Entscheide" in aus and "Vom Menschen gemeldet" not in aus
    assert zusagen.gemeldet(projekt, "HM-3") == ""


def test_auch_gegen_den_wortlaut_gilt_sein_neues_wort(projekt, tmp_path):
    """Der Auftrag nennt den Text ohne Platzhalter, der Mensch will ihn jetzt anders: ein neuer Auftrag, kein Verwerfen."""
    _notiz(tmp_path, "axel/hm-3.md", f"HM-3: {zusagen.ZURUECKGENOMMEN} (Code 1)\nFAILED {TEST}::test_leere_liste - x\n")
    _eskaliert(projekt, "Fund")
    satz = zusagen.hinweis(projekt, "HM-3")
    assert "A (empfohlen) — das Programm macht es künftig so, wie er es meldet: ein neuer Auftrag" in satz
    assert "B — es bleibt, wie es im Auftrag steht. Auf B fährst du selbst" in satz
    _eskaliert(projekt, "Fund", ("Mensch (Frank-Fix)", MARV))
    assert "A (empfohlen) — HM-3 nicht weiter verfolgen" in zusagen.hinweis(projekt, "HM-3")


def test_frankfix_sagt_es_am_ende_des_laufs():
    text = (WERKBANK / "frankfix.py").read_text(encoding="utf-8")
    kette = text[text.index("hinweis = ((rot_hinweis(wurzel, hm)"):][:300]
    assert kette.index("freigabe_hinweis") < kette.index("zusagen.gemeldet(wurzel, hm)"), "zuerst die Frage zum Test"


@pytest.mark.skipif(not BRIEFING.is_file(), reason="Kit-Ablage nicht da (Installation des Projekts)")
def test_der_leittext_sagt_es_auch():
    text = " ".join(BRIEFING.read_text(encoding="utf-8").split())
    assert "Einen eskalierten Fund liest du gegen die Entscheide im Auftrag" in text
    assert "schlägst du „überholt“ vor, keine Kaskade; nie, wenn der Mensch ihn selbst gemeldet hat." in text
