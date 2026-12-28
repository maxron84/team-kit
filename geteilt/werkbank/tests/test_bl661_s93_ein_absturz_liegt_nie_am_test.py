"""Welle S93 (Kit-BL-661): Stürzt die App ab, während ein Test sie bedient, liegt es nie am Test.

DER ANLASS (2026-12-28, Generalprobe in Flutter: die dritte Kaskade, nur mit dem lokalen Modell)
    Eine Todoliste bekam mehrere Listen. Der erste Abnahmetest der Seite hatte einen Tippfehler: from flutterbruecke
    import …, gespeicherte statt gespeichert. plan fragte das Modell, ob der Test oder die Vorlage falsch sei; der Test,
    sagte es zu Recht. Der berichtigte Test zeigte dann, dass die App beim Anlegen der zweiten Liste abstürzt. Jetzt
    suchte das Modell den Fehler weiter im Test: drei Versuche, 798 Sekunden, kein Test. Danach stellte plan dieselbe
    Frage noch einmal und bekam dieselbe Antwort, noch einmal 515 Sekunden. Nach 53 Minuten hielt der Plan an. In der
    Ausgabe, die plan las, stand der Absturz nicht mehr: Sie war vorn gekürzt.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist
    selbstredend zu beheben.“

GEPRÜFT
    1. Die Brücke sagt bei einem Absturz, ob es am Code liegt: Die App lief schon, und kein Wert aus dem Test steckt
       darin. plan liest das aus der echten Ausgabe von pytest, bevor sie gekürzt wird.
    2. Dann ist das Urteil Vorlage, auch wenn das Modell Test sagt; die Runde dafür kommt dazu. Ein neuer Test, der nur
       am Absturz scheitert, gilt. Die Frage trägt die Karte, die diese Meldung zitiert.
    3. Fand der Testschreiber keinen grünen Test, weiß die nächste Runde das.
    4. Einen Namen, den es in der Brücke nicht gibt, sieht das Kit ohne Modell: Den knapp verfehlten setzt es selbst
       ein, sonst nennt es die richtigen. In Flutter, JavaScript und PHP.
"""
import ast
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import abnahmetest
import appprobe
import bauauftrag
import bausteine
import brueckennamen
import lmrest
import lmsteuerung
import planer
import pytest
import selbstpruefung
import wege
import wissen
from test_bl396_s92_der_weg_in_flutter import MIT_FLUTTER, _projekt
from test_bl656_bl657_s93_das_kit_bedient_die_app import GUT, START, _anders
from test_bl656_s93_solange_die_app_laedt import KRACH
from test_k32_planer_selbst import _Sitzung

BRUECKE = Path(planer.__file__).resolve().parent / "flutter" / "flutterbruecke.py"
S, Z = chr(0x2014), "`" * 3
ABSTURZ = (f"E   flutterbruecke.DartFehler: FlutterError: _SeiteState is a SingleTickerProviderStateMixin but multiple "
           f"tickers were created. (src/seite.dart:66); {selbstpruefung.BEIM_BEDIENEN}\n")
FAILED = "================ short test summary info =================\nFAILED tests/test_k3.py::test_{} - {}\n"
NUR = selbstpruefung.gekuerzt(
    f"{ABSTURZ}{FAILED.format('neu', 'flutterbruecke.DartFehler: Flutt...')}1 failed, 2 passed in 4.10s\n")
AUCH = selbstpruefung.gekuerzt(f"{ABSTURZ}E   assert 1 == 2\n2 failed, 2 passed in 4.10s\n")
MELDUNG = ABSTURZ[4:].split("; das")[0]
ANDERS = "E   assert 1 == 2\n1 failed in 4.10s\n"


# --- Was die Brücke sagt ----------------------------------------------------------------------------------------------

def test_plan_und_bruecke_meinen_denselben_satz():
    satz, = re.findall(r'^BEIM_BEDIENEN = "(.+)"$', BRUECKE.read_text(encoding="utf-8"), re.M)
    assert satz == selbstpruefung.BEIM_BEDIENEN


ROT = '''
from flutterbruecke import app, merker, zeige

K = "src/oberflaeche/krach.dart"


def test_bedient():
    with app() as a:
        a.druecke("Neuer Reiter")
        a.druecke("Dazu")


def test_ein_widget_ohne_werte():
    with zeige(K, "Reiter") as a:
        a.druecke("Neuer Reiter")
        a.druecke("Dazu")
'''
AM_TEST = '''

def test_mit_einem_wert_aus_dem_test():
    with zeige(K, "Ruft", wert=merker("kein Text")) as a:
        a.druecke("Rufen")


def test_beim_start():
    with zeige(K, "Startet") as a:
        pass
'''
DAZU = """
/// Wirft, wenn der Test einen falschen Wert mitgab.
class Ruft extends StatelessWidget {
  final Object wert;
  const Ruft({super.key, required this.wert});

  @override
  Widget build(BuildContext context) => TextButton(onPressed: () => Text(wert as String), child: const Text('Rufen'));
}

class Startet extends StatelessWidget {
  const Startet({super.key});

  @override
  Widget build(BuildContext context) => throw StateError('beim Start');
}
"""


@MIT_FLUTTER
@pytest.mark.parametrize("test, wer, zahl", [(ROT, "Jeder rote Test scheitert", 2),
                                             (ROT + AM_TEST, "2 von 4 roten Tests scheitern", 4)],
                         ids=["nur Abstürze", "auch anderes"])
def test_die_echte_ausgabe_sagt_woran_es_liegt(tmp_path, test, wer, zahl):
    """Mit dem Befehl, mit dem plan einen Abnahmetest gegen die Vorlagen fährt (selbstpruefung.gruen)."""
    start = _anders(GUT[START], ("einkauf_seite", "krach"), ("home: EinkaufSeite()", "home: Scaffold(body: Reiter())"))
    _projekt(tmp_path, (), **{**GUT, START: start, "src/oberflaeche/krach.dart": KRACH + DAZU, "tests/test_x.py": test})
    code, ausgabe, _ = bausteine.pruefe(tmp_path, [sys.executable, "-m", "pytest", "-q", "--color=no", "--tb=short",
                                                   "-p", "no:cacheprovider", "-o", "addopts=", "tests/test_x.py"], 200)
    assert code == 1 and f"{zahl} failed" in ausgabe, ausgabe
    kurz = selbstpruefung.gekuerzt(ausgabe)
    assert kurz.split("\n")[-2].startswith(f"{wer} daran, dass die App beim Bedienen abstürzt: "), ausgabe
    ob, nur, meldung = selbstpruefung.abstuerze(kurz)
    assert ob and nur == wer.startswith("Jeder")
    karte, = [k.datei for k, _ in wissen.zum_fehler("flutter", meldung)]
    assert karte == "reiter.md"


@pytest.mark.parametrize("ausgabe, erwartet", [
    (f"{ABSTURZ}1 failed, 2 passed in 4.10s\n", "Jeder rote Test scheitert"),
    (f"{ABSTURZ}==== 1 failed, 2 passed in 65.10s (0:01:05) ====\n", "Jeder rote Test scheitert"),
    (f"{ABSTURZ}1 error in 4.10s\n", "Jeder rote Test scheitert"),  # die App läuft in einer Fixture
    (f"{ABSTURZ}2 failed, 1 passed in 4.10s\n", "1 von 2 roten Tests scheitert"),
    (f"{ABSTURZ}1 failed, 1 passed, 1 error in 4.10s\n", "1 von 2 roten Tests scheitert"),
    (f"{ABSTURZ * 2}5 failed in 4.10s\n", "2 von 5 roten Tests scheitern"),
    (ANDERS, ""), ("", ""), (ABSTURZ, ""), (f"{selbstpruefung.BEIM_BEDIENEN}\n{ANDERS}", "")])
def test_was_an_einem_absturz_liegt(ausgabe, erwartet):
    voll = selbstpruefung.gekuerzt(ausgabe)
    if not erwartet:
        assert voll == ausgabe and selbstpruefung.abstuerze(voll) == (False, False, "")
        return
    assert voll == f"{ausgabe}\n{erwartet} daran, dass die App beim Bedienen abstürzt: {MELDUNG}\n"
    assert selbstpruefung.abstuerze(voll) == (True, erwartet.startswith("Jeder"), MELDUNG)


def test_der_absturz_geht_beim_kuerzen_nicht_verloren():
    """In der Generalprobe standen hinter dem Absturz sechs andere rote Tests."""
    voll = f"{ABSTURZ}{'E   assert 1 == 2' + chr(10) * 40}{'x' * selbstpruefung.AUSGABE_ZEICHEN}\n7 failed in 9.80s\n"
    kurz = selbstpruefung.gekuerzt(voll)
    assert ABSTURZ not in kurz and kurz.startswith("x") and len(kurz) < selbstpruefung.AUSGABE_ZEICHEN + 300
    assert selbstpruefung.abstuerze(kurz) == (True, False, MELDUNG)


def test_plan_bekommt_es_aus_seinem_eigenen_lauf(tmp_path, monkeypatch):
    monkeypatch.setattr(bausteine, "pruefe", lambda *_, **__: (1, f"{ABSTURZ}{'x' * 5000}\n1 failed in 1.00s\n", 1.0))
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("def a():\n    return 1\n", encoding="utf-8")
    ok, ausgabe = selbstpruefung.gruen(tmp_path, [], "def test_x():\n    pass\n", "tests/test_x.py")
    assert not ok and selbstpruefung.abstuerze(ausgabe)[:2] == (True, True)


# --- Was plan daraus macht --------------------------------------------------------------------------------------------

DATEI = "src/seite.dart"
A = {"pfad": "plans/team-kaskade-3-x/auftrag.md", "plan": "plans/team-kaskade-3-x.md", "n": 3,
     "kopf": {"Plan": f"Kaskade 3 {S} X", "Typ": "Bau", "Auftrag": "BL-9", "Vorbild": "keins"},
     "rumpf": "## Lage\n\nNeu.", "text": "AUFTRAG\n", "dateien": [], "sprache": wege.SPRACHEN["flutter"]}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": DATEI, "neu": True, "funktionen": [], "inhalt": "Seite."}]


def _text(wert):
    return f"**Umsetzung:** Seite.\n\n{Z}dart\n/// Die Zahl.\nint zahl() => {wert};\n{Z}"


@pytest.fixture
def lage(tmp_path, monkeypatch):
    """Ein Plan mit einer Stufe; ergebnisse sind die Ausgaben ihres Tests der Reihe nach (leer: grün), auch die, die der
    Testschreiber für seinen neuen Test bekommt."""
    (tmp_path / "plans").mkdir()
    (tmp_path / A["plan"]).write_text(planer.plan_text(A, SCHNITT, [_text(1)], ["naht: zahl."]), encoding="utf-8")
    quelle = tmp_path / bauauftrag.lies(tmp_path, A["plan"], 1).abnahme[0].quelle
    quelle.parent.mkdir(parents=True)
    quelle.write_text("def test_alt():\n    assert False\n", encoding="utf-8")
    lage = SimpleNamespace(wurzel=tmp_path, texte=[_text(1)], quelle=quelle, ergebnisse=[], antworten=[], anfragen=[],
                           rest={1: 2}, urteile=[])

    def pruefe(w, plan, schnitt, texte, nr, test=None):
        ausgabe = lage.ergebnisse.pop(0)
        return not ausgabe, ausgabe, test or quelle.read_text(encoding="utf-8")

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        lage.anfragen.append(text)
        return SimpleNamespace(text=lage.antworten.pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    def abnahme_lokal(w, plan, stufe, pruefen, **weiter):
        neu = "def test_neu():\n    assert True\n"
        lage.urteile.append(pruefen(neu))
        quelle.write_text(neu, encoding="utf-8")
        return {"code": 0 if not lage.urteile[-1] else 6, "geschrieben": [], "uebersprungen": [],
                "fehler": ["Antwort unbrauchbar"] if lage.urteile[-1] else []}

    monkeypatch.setattr(planer, "pruefe_stufe", pruefe)
    monkeypatch.setattr(planer.dartteile, "syntaxfehler", lambda code: None)  # sonst brauchten sie alle Dart
    monkeypatch.setattr(planer, "_richten", lambda a, w, n, vorlage, *_: vorlage)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    lage.selbst = lambda: planer.selbst(tmp_path, A, "http://x", tmp_path / "notizen", SCHNITT, lage.texte,
                                        ["naht: zahl."], SCHNITT[0], lage.rest)
    return lage


def _vorlage(wert):
    return f"Urteil: Vorlage\nGrund: Die Seite stürzt ab.\n\n{_text(wert)}"


def test_ein_absturz_heisst_vorlage_auch_wenn_das_modell_test_sagt(lage):
    lage.ergebnisse, lage.antworten = [NUR, ""], ["Urteil: Test\nGrund: Der Test drückt falsch.\n", _vorlage(2)]
    assert lage.selbst() == (0, "") and lage.texte == [_text(2)] and lage.rest == {1: 2}, "die Runde kommt dazu"
    erste, zweite = lage.anfragen
    assert f"=== DAS URTEIL ===\n{planer.NIE_DER_TEST}\n" in erste
    assert planer.NIE_DER_TEST in zweite.split("=== ROT")[-1]
    assert "--- wissen/flutter/reiter.md ---" in erste and erste.count("--- wissen/") == 1
    assert "def test_alt" in lage.quelle.read_text(encoding="utf-8"), "der Test bleibt, wie er ist"


def test_die_karte_gilt_dem_absturz_nicht_dem_was_sonst_noch_rot_ist(lage):
    lage.ergebnisse = [selbstpruefung.gekuerzt(
        f"{ABSTURZ}E   assert 'Vertical viewport was given unbounded height' == 'x'\n2 failed in 4.10s\n"), ""]
    lage.antworten = [_vorlage(2)]
    assert lage.selbst() == (0, "")
    assert re.findall(r"^--- (wissen/.+) ---$", lage.anfragen[0], re.M) == ["wissen/flutter/reiter.md"]


def test_auch_der_test_einer_frueheren_stufe_bleibt_wenn_die_app_abstuerzt(lage, monkeypatch):
    """Stufe 2 lässt die App abstürzen, der Test von Stufe 1 zeigt es."""
    frueher, bis = [(1, ANDERS, "def test_alt():\n    pass\n"), (1, NUR, "def test_neu():\n    pass\n"), None], [NUR]
    monkeypatch.setattr(planer, "pruefe_frueher", lambda *_: frueher.pop(0))
    monkeypatch.setattr(planer, "_gruen_bis", lambda *_: (False, bis.pop(0)))
    lage.ergebnisse = [""] * 4
    lage.antworten = ["Urteil: Test\nGrund: Den Text gibt es zweimal.\n", "Urteil: Test\nGrund: Noch einmal.\n",
                      _vorlage(2)]
    assert lage.selbst() == (0, "") and lage.texte == [_text(2)] and lage.rest == {1: 1}
    assert lage.urteile == [[]] and bis == [], "der neue Test scheitert nur am Absturz und gilt"
    erste, zweite, dritte = lage.anfragen
    assert "=== DER TEST VON STUFE 1 ===" in zweite and "=== DAS URTEIL ===" not in erste
    assert f"=== DAS URTEIL ===\n{planer.NIE_DER_TEST}\n" in zweite and "wissen/flutter/reiter.md" in zweite
    assert planer.NIE_DER_TEST in dritte.split("=== DATEIEN")[-1]


def test_ein_neuer_test_der_nur_am_absturz_scheitert_gilt(lage):
    """So war es: Erst passte der Test nicht zur Seite, dann zeigte der neue den Absturz."""
    lage.ergebnisse = [ANDERS, NUR, NUR, ""]
    lage.antworten = ["Urteil: Test\nGrund: Den Text gibt es zweimal.\n", _vorlage(2)]
    assert lage.selbst() == (0, "") and lage.urteile == [[]] and lage.texte == [_text(2)] and lage.rest == {1: 1}
    assert planer.NIE_DER_TEST not in lage.anfragen[0] and "wissen/flutter" not in lage.anfragen[0]
    assert "def test_neu" in lage.quelle.read_text(encoding="utf-8")


def test_ein_neuer_test_der_auch_sonst_rot_ist_gilt_nicht(lage):
    lage.ergebnisse = [ANDERS, AUCH, ""]
    lage.antworten = ["Urteil: Test\nGrund: Den Text gibt es zweimal.\n"]
    assert lage.selbst() == (0, "")
    (rot,), = lage.urteile
    assert rot.startswith("gegen die Vorlagen rot: E   flutterbruecke.Dart")


def test_die_naechste_runde_weiss_was_schon_versucht_ist(lage):
    lage.ergebnisse = [ANDERS, ANDERS.replace("1 == 2", "3 == 4"), ANDERS, ""]
    lage.antworten = ["Urteil: Test\nGrund: Der Test verlangt 2.\n", _vorlage(2)]
    assert lage.selbst() == (0, "") and lage.texte == [_text(2)] and lage.rest == {1: 0}
    erste, zweite = lage.anfragen
    assert "=== SCHON VERSUCHT ===" not in erste
    assert zweite == erste + planer.SCHON_VERSUCHT.format(
        grund="Der Test verlangt 2.", rot="gegen die Vorlagen rot: E   assert 3 == 4"), "der Grund, nicht nur, dass"


def test_was_gelungen_ist_gilt_nicht_mehr_als_versucht(lage):
    """Erst findet der Testschreiber keinen Test, dann einen, und der zeigt den Absturz."""
    lage.ergebnisse = [ANDERS, ANDERS, ANDERS, "", NUR, ""]
    lage.antworten = ["Urteil: Test\nGrund: Falsch.\n", "Urteil: Test\nGrund: Noch falsch.\n", _vorlage(2)]
    assert lage.selbst() == (0, "") and lage.rest == {1: 0} and len(lage.urteile) == 2
    assert ["=== SCHON VERSUCHT ===" in x for x in lage.anfragen] == [False, True, False]


def test_die_runde_kommt_nur_einmal_dazu(lage):
    lage.ergebnisse, lage.antworten = [NUR] * 4, [_vorlage(w) for w in (2, 3, 4)]
    code, grund = lage.selbst()
    assert code == 6 and lage.texte == [_text(4)] and lage.rest == {1: 0} and len(lage.anfragen) == 3
    assert "multiple tickers were created" in grund, "der Halt sagt, woran"


def test_auch_ohne_runde_bekommt_ein_absturz_eine(lage):
    lage.ergebnisse, lage.antworten, lage.rest = [NUR, ""], [_vorlage(2)], {1: 0}
    assert lage.selbst() == (0, "") and lage.rest == {1: 0}


def test_jeder_andere_rote_test_wie_bisher(lage):
    lage.ergebnisse, lage.antworten, lage.rest = [ANDERS, ""], [_vorlage(2)], {1: 1}
    assert lage.selbst() == (0, "") and lage.rest == {1: 0} and "=== DAS URTEIL ===" not in lage.anfragen[0]


# --- Die Karte zur Meldung --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("meldung, karten", [
    ("multiple tickers\n   were created", ["reiter.md"]), ("setState() called after dispose(): _X#1", ["zustand.md"]),
    ("dependOnInheritedElement() was called before _XState.initState() completed.", ["dialoge.md"]),
    ("Vertical viewport was given unbounded height.", ["oberflaeche.md"]),
    ("Bitte einen Titel eingeben.", []), ("„Neue Liste“, DEBUG, Cancel", []), ("etwas anderes ist kaputt", []),
    ("", [])])
def test_die_karte_die_eine_meldung_zitiert(meldung, karten):
    assert [k.datei for k, _ in wissen.zum_fehler("flutter", f"E   {meldung}\n1 failed")] == karten


def test_eine_sprache_ohne_karten_hat_keine():
    assert wissen.zum_fehler("cobol", "multiple tickers were created") == []


# --- Die Namen der Brücken --------------------------------------------------------------------------------------------

NAMEN = """from flutterbruecke import ablegen, app, gespeicherte
import flutterbruecke as fb


def test_ä():
    ablegen({"todos": "gespeicherte"})
    with app() as a:
        a.bestaetigt("ä"); a.bestaetige("ä")
        assert a.zeigt("ä") and a.aufrufe["neu"] and a.aufruf["neu"]
    assert gespeicherte() and fb.gespeicherte()
"""


def test_einen_knapp_verfehlten_namen_setzt_das_kit_selbst_ein(tmp_path):
    neu, fehler = brueckennamen.richten(NAMEN, tmp_path)
    assert fehler == [] and neu == _anders(
        NAMEN, ("app, gespeicherte", "app, gespeichert"), ("assert gespeicherte() and fb.gespeicherte()",
                                                           "assert gespeichert() and fb.gespeichert()"),
        ('a.bestaetigt("ä")', 'a.bestaetige("ä")'), ('a.aufruf["neu"]', 'a.aufrufe["neu"]')), (
        "der Text in Anführungszeichen bleibt")


def test_mit_einem_eigenen_namen_aendert_sich_nur_der_import(tmp_path):
    test = "from flutterbruecke import gespeicherte as g\n\ngespeicherte = g()\n"
    assert brueckennamen.richten(test, tmp_path) == (test.replace("gespeicherte as", "gespeichert as"), [])


@pytest.mark.parametrize("test, satz", [
    ("from flutterbruecke import klicke\n",
     "flutterbruecke hat kein klicke; es gibt: FRIST_S, BrueckenFehler, DartFehler, "),
    ("import flutterbruecke\n\nflutterbruecke.klicke()\n", "flutterbruecke hat kein klicke; es gibt: "),
    ("from flutterbruecke import app\n\n\ndef test_x():\n    with app() as h:\n        h.klicke()\n",
     "Die App hat kein h.klicke; es gibt: druecke, "),
    ("import flutterbruecke\n\n\ndef test_x():\n    with flutterbruecke.zeige('a', 'B') as h:\n        h.klicke()\n",
     "Die App hat kein h.klicke; es gibt: druecke, "),
    ("from jsbruecke import klicke\n", "jsbruecke hat kein klicke; es gibt: "),
    ("from phpbruecke import klicke\n", "phpbruecke hat kein klicke; es gibt: ")])
def test_sonst_nennt_es_was_es_gibt(tmp_path, test, satz):
    neu, (fehler,) = brueckennamen.richten(test, tmp_path)
    assert neu == test and fehler.startswith(satz)
    gute = fehler.split("; es gibt: ")[1].split(", ")
    assert len(gute) > 4 and not any(n.startswith("_") for n in gute) and not {"Path", "HIER", "START_S"} & {*gute}


@pytest.mark.parametrize("test", [
    "from flutterbruecke import *\n", "from flutterbruecke import _bruecke, HANDY\n", "def kaputt(:\n",
    "from andere_bruecke import klicke\nimport json\n\njson.klicke()\n",
    "from flutterbruecke import app\n\n\ndef test_x(a):\n    a.klicke()\n",  # keine App dieses Tests
    "from flutterbruecke import app\n\n\ndef test_x():\n    with app() as a:\n        a.texte()\n    for a in ():\n"
    "        a.klicke()\n",
    "from flutterbruecke import app\n\n\ndef test_x():\n    with app() as a:\n"
    "        max([1], key=lambda a: a.klicke())\n",
    "from flutterbruecke import app as start\n\n\ndef test_x():\n    with start() as a:\n        a.zeigt('x')\n"])
def test_was_es_gibt_oder_etwas_anderes_ist_bleibt(tmp_path, test):
    assert brueckennamen.richten(test, tmp_path) == (test, [])


def test_es_gilt_die_bruecke_des_projekts(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "flutterbruecke.py").write_text("def klicke():\n    pass\n", encoding="utf-8")
    assert brueckennamen.richten("from flutterbruecke import klicke\n", tmp_path)[1] == []
    assert "es gibt: klicke" in brueckennamen.richten("from flutterbruecke import zeige\n", tmp_path)[1][0]


@pytest.mark.parametrize("sprache", ["flutter", "js", "php"])
def test_die_beispiele_der_karten_bleiben(sprache, tmp_path):
    codes = [code for k in wissen.index(sprache) for s, code in wissen.codebloecke(wissen.lesen(sprache, k))
             if s == "python" and ast.parse(code)]
    assert codes and all(brueckennamen.richten(code, tmp_path) == (code, []) for code in codes)


def test_der_testschreiber_bekommt_es_gesagt_oder_gerichtet(tmp_path, monkeypatch):
    test = "from flutterbruecke import {}, rufe\n\n\ndef test_x():\n    assert rufe('src/a.dart', 'a') == {}()\n"
    antworten, anfragen = [test.format("klicke", "klicke"), test.format("gespeicherte", "gespeicherte")], []

    def auftrag(url, modell, text, **_):
        anfragen.append(text)
        return SimpleNamespace(text=f"{Z}python\n{antworten.pop(0)}{Z}", prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    erg = abnahmetest.test_schreiben("http://x", planer.MODELL, "SCHREIB", wurzel=tmp_path,
                                     neu=("tests/flutterbruecke.py",))
    assert erg["fehler"] == [] and "import gespeichert, rufe" in erg["text"] and erg["versuche"] == 2
    assert "flutterbruecke hat kein klicke; es gibt: " in anfragen[1]


def test_die_app_probe_kennt_den_satz_nicht():
    """Ihr Fund nennt die Meldung von Dart; der Satz richtet sich an den, der einen Test liest."""
    assert selbstpruefung.BEIM_BEDIENEN not in Path(appprobe.__file__).read_text(encoding="utf-8")
