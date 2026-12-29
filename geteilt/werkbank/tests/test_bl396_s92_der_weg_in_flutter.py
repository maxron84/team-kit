"""Skizze H, Welle S92 (Kit-BL-396): Die Werkbank baut Apps in Flutter — der Stack, Plan, Bau, Testschreiber,
Prüfrollen, Diagramm, Handabnahme und Installer.

DER ANLASS
    Der Owner am 2026-12-27, nach dem Abschluss des Projekts in PHP: „Dann bereitest du alles vor für das nächste
    Feldprojekt und wartest auf meine Freigabe, Training des Teamkits nimmst du selbständig vor, soweit ich weiß kommen
    Dart und Flutter dran.“ Bis dahin kannte nur bau den Stack flutter, mit flutter test und Tests in Dart; plan und die
    Prüfrollen hielten ihn für Python. Der Weg ist der von JavaScript und PHP: Das Produkt ist Dart unter src/ (lib ist
    ein Verweis darauf), die Tests bleiben pytest und bedienen die App über die Brücke (flutter/flutterbruecke.py).

WAS HIER GEPRUEFT WIRD
    (1) Die Tabelle der Sprachen trägt flutter; dart allein bleibt, was es war.
    (2) Plan: Vorgaben, Ordner und Form einer Stufe, die Übersicht des Codes, der Prüfer von Dart vor dem Commit.
    (3) Selbstprüfung, Testschreiber, Bauauftrag, Aushärtung.
    (4) Bau: welche Tests eine Änderung trifft, der alte import von Material, eine Stufe grün und rot, ohne Gerüst.
    (5) Frank, Harry und Marv, Axel, Dienstfelder, Doppel und das Diagramm lesen Dart.
    (6) Handabnahme: die App starten, noch keine App, flutter run.
    (7) Die Befehle app und android, der Installer (bash; pwsh blind) und die Vorlagen.
Die Brücke selbst, die Teile einer Datei, die Mindestqualität, Gerüst und App haben ihre eigenen Testdateien
(test_bl396_s92_*.py).
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import abnahmetest
import aufbau_sprachen
import aushaertung
import axel
import bau
import bauauftrag
import bausteine
import dartteile
import dienstfelder
import doppel
import frank
import guete
import handabnahme
import lmsteuerung
import lmzeiten
import planer
import selbstpruefung
import sweep
import wege
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, _commit, _git, _schreibe, antwort_strom, eigen
from test_bl395_s75b_plan_in_js import _Sitzung
from test_bl396_s92_flutterbruecke import DATEIEN, E, L, QUELLE
from test_bl487_s43_handabnahme import _kaskade

WERKBANK = Path(bau.__file__).resolve().parent
KIT = WERKBANK.parents[1]
FLUTTER = wege.SPRACHEN["flutter"]
SEITE = "src/oberflaeche/einkauf_seite.dart"
SPEICHER = "src/daten/speicher.dart"
START = "src/main.dart"
APP = (START, E, SPEICHER, L, SEITE)
DART = pytest.mark.skipif(dartteile.dart() is None, reason="dart fehlt (es kommt mit dem Flutter SDK)")
MIT_FLUTTER = pytest.mark.skipif(dartteile.flutter_ordner() is None, reason="flutter fehlt")


def _toml(wurzel, stack="flutter"):
    _schreibe(wurzel, "werkbank.toml", f'[techstack]\nstack = "{stack}"\n')


def _projekt(wurzel, namen=APP, **anders):
    """Die App Einkauf aus dem Test der Brücke mit pubspec.yaml und Brücke; anders ersetzt oder ergänzt Dateien."""
    for name in ("pubspec.yaml", *namen):
        _schreibe(wurzel, name, DATEIEN[name])
    for name, text in anders.items():
        _schreibe(wurzel, name, text)
    for datei in QUELLE.iterdir():
        if datei.is_file():
            _schreibe(wurzel, f"tests/{datei.name}", datei.read_bytes())
    _toml(wurzel)


# --- (1) die Tabelle ------------------------------------------------------------------------------------------------

def test_stack_und_tabelle(tmp_path):
    _toml(tmp_path)
    assert wege.stack(tmp_path) == "flutter"
    assert (FLUTTER.endung, FLUTTER.zaun, FLUTTER.projekt) == (".dart", "dart", "Flutter")
    assert FLUTTER.syntax[0] == "dart" and FLUTTER.guete == ("dartguete",)
    assert guete.EIGENE["dartguete"].name == "dartguete.py"
    assert wege.sprache_aus_dateien(["src/logik/einkauf.dart"]) is FLUTTER and wege.zaun("src/main.dart") == "dart"
    assert wege.funktionen(FLUTTER, DATEIEN[E]) == ["Posten", "dazu", "offen"]
    assert bausteine.mit_pytest("flutter") and not bausteine.mit_pytest("dart"), "die Tests einer App sind pytest"


def test_dart_allein_bleibt_was_es_war(tmp_path):
    _toml(tmp_path, "dart")
    assert wege.stack(tmp_path) == "dart" and wege.sprache("dart") is None
    assert bau._tests_der_aenderung(tmp_path, ["lib/a.dart"], "dart") == []
    _schreibe(tmp_path, "test/a_test.dart", "void main() {}\n")
    assert bau._tests_der_aenderung(tmp_path, ["lib/a.dart"], "dart") == ["test/a_test.dart"]


# --- (2) der Plan ---------------------------------------------------------------------------------------------------

def test_die_vorgaben_fuer_flutter():
    v = planer.vorgaben(FLUTTER)
    assert v["schnitt"] is planer.SCHNITT_FLUTTER and v["vorlage"] is planer.VORLAGE_FLUTTER
    assert "eines Flutter-Projekts" in v["fokus"] and "Codeblock dart;" in v["runde"]
    for teil in ("src/logik/<name>.dart", "src/daten/<name>.dart", "src/oberflaeche/<name>.dart", "src/main.dart",
                 "Nach jeder Stufe läuft die App noch", "pubspec.yaml, android/ und web/ sind auch nie eine"):
        assert teil in planer.SCHNITT_FLUTTER, teil
    for teil in (dartteile.MATERIAL, "if (!mounted) return;", "SharedPreferencesAsync", "tooltip",
                 "InputDecoration(labelText:", "'${e.message}'", "statt eine leere Liste zu liefern",
                 "Hat eine ListTile einen Haken, tut ihr onTap dasselbe"):
        assert teil in planer.VORLAGE_FLUTTER, teil
    assert "Python" not in "".join(v[k] for k in ("schnitt", "vorlage", "fokus", "runde", "runde_frueher"))


SCHNITT_GUT = f"""## Stufe 1 — Die Menge
aendern: {E}
funktion: Posten
inhalt: Posten kennt eine Einheit.

## Stufe 2 — Die Summe
neu: src/logik/summe.dart
inhalt: Die Funktion summe zählt die Posten.
"""


def test_der_schnitt_einer_app(tmp_path):
    _projekt(tmp_path)
    stufen = planer.schnitt_lesen(SCHNITT_GUT, tmp_path, sprache=FLUTTER)
    assert [(s["datei"], s["neu"]) for s in stufen] == [(E, False), ("src/logik/summe.dart", True)]
    for kopf, satz in (("neu: src/summe.dart", "Daten und Regeln ohne Flutter gehören nach src/logik/"),
                       ("neu: src/oberflaeche/Summe.dart", "ein Dateiname in Dart ist klein geschrieben"),
                       ("aendern: pubspec.yaml", "pubspec.yaml, android/ und web/ sind nie eine Stufe"),
                       ("aendern: src/einkauf_seite.dart\nfunktion: EinkaufSeite", f"sie liegt unter {SEITE}"),
                       (f"neu: {E}", "die Datei gibt es schon")):
        with pytest.raises(planer.NichtInForm) as e:
            planer.schnitt_lesen(f"## Stufe 1 — Falsch\n{kopf}\ninhalt: x\n", tmp_path, sprache=FLUTTER)
        assert satz in str(e.value), (kopf, str(e.value))


def test_namen_im_schnitt_und_dateien_im_auftrag(tmp_path):
    _projekt(tmp_path)
    kopf = f"## Stufe 1 — Die Menge\naendern: {E}\nfunktion: "
    (stufe,) = planer.schnitt_lesen(kopf + "Posten.fromJson, `Posten.toJson`, offen\ninhalt: x\n", tmp_path,
                                    sprache=FLUTTER)
    assert stufe["funktionen"] == ["Posten", "offen"], "ein Konstruktor gehört zu seiner Klasse"
    for text, satz in ((kopf + "main-x\ninhalt: x\n", "funktion main-x ist kein Name"),
                       ("## Stufe 1 — x\nneu: src/logik/summe-liste.dart\ninhalt: x\n", "ist keine Datei src/")):
        with pytest.raises(planer.NichtInForm) as e:
            planer.schnitt_lesen(text, tmp_path, sprache=FLUTTER)
        assert satz in str(e.value), str(e.value)
    auftrag = "plans/team-kaskade-2-summe/auftrag.md"
    _schreibe(tmp_path, auftrag, "Plan: Kaskade 2 — Summe\nTyp: feature\nAuftrag: x\nVorbild: keins\n\n---\n\n"
                                 f"## Lage\n\n- `{E}` und `pubspec.yaml` gibt es, `src/logik/summe.dart` nicht.\n")
    assert planer.auftrag_lesen(tmp_path, auftrag)["dateien"] == [E, "pubspec.yaml"]


SCHNITTSTELLE = ("## Schnittstelle\n\n- `src/daten/ablage.dart`: `speichern(liste: List<Posten>): Future<void>`, "
                 "`laden(): Future<List<Posten>>`; `src/logik/zettel.dart`: `zettel(text: String): List<Posten>`\n")


@MIT_FLUTTER
def test_ein_verschriebener_name_und_was_keiner_ist(tmp_path):
    """In Dart steht eine Funktion oft ohne Klammer (onPressed: speichern), und der erste Buchstabe sagt, was ein Name
    ist: _laden neben laden und Zettel neben zettel sind keine Schreibfehler."""
    _projekt(tmp_path, (E,))
    a = {"rumpf": SCHNITTSTELLE, "plan": "plans/team-kaskade-2-ablage.md", "sprache": FLUTTER}

    def gerichtet(code, andere=()):
        text = planer._richten(a, tmp_path, tmp_path / "notizen", f"**Umsetzung:** x\n\n```dart\n{code}```\n",
                               "stufe-1", andere)
        return text.split("```dart\n")[1].split("```")[0]

    falsch = ("Future<void> speichere(List<Posten> liste) async {}\nfinal f = speichere;\n"
              "String t() => 'speichere(1) ${speichere([])}'; // speichere(2)\n")
    assert gerichtet(falsch) == ("Future<void> speichern(List<Posten> liste) async {}\nfinal f = speichern;\n"
                                 "String t() => 'speichere(1) ${speichern([])}'; // speichere(2)\n")
    for richtig in ("void _laden() {}\nvoid _speichern() => _laden();\n", "class Zettel {\n  const Zettel();\n}\n"):
        assert gerichtet(richtig) == richtig
    andere = ["```dart\nFuture<void> speichere(int nr) async {}\n```\n"]
    assert gerichtet(falsch, andere) == falsch, "eine andere Stufe legt sie an, mit ihrem Typ davor statt def"
    schnitt = [{"nr": 1, "titel": "x", "inhalt": "x", "funktionen": ["_laden", "speichere"]}]
    planer._schnitt_richten(a, tmp_path, tmp_path / "notizen", schnitt)
    assert schnitt[0]["funktionen"] == ["_laden", "speichern"]
    bekannt = planer._bekannte_namen(tmp_path, FLUTTER)
    assert {"setState", "showDialog", "Text", "gekauft"} <= bekannt, "von Flutter und aus dem Projekt"


def test_zu_jeder_datei_die_karten_ihres_ordners():
    """Der Planer gibt den Ort der Stufe an die Auswahl weiter: Beim Speichern schlägt er anderes nach als bei der
    Seite, auch wenn der Text der Stufe nichts davon sagt."""
    karten = {}
    for datei in ("src/logik/x.dart", "src/daten/x.dart", "src/oberflaeche/x.dart", START):
        s = {"nr": 1, "titel": "Eins", "datei": datei, "neu": True, "funktionen": [], "inhalt": "Eins."}
        karten[datei] = [k if isinstance(k, str) else k[0] for k in planer._wissen({"sprache": FLUTTER, "text": ""}, s)]
    assert "logik.md" in str(karten["src/logik/x.dart"][0]) and "speicher.md" in str(karten["src/daten/x.dart"][0])
    assert "geruest.md" in str(karten[START][0]) and len({str(k[0]) for k in karten.values()}) == 4, karten


def test_der_stand_vor_einer_stufe_und_was_die_kaskade_nicht_anfasst(tmp_path):
    _projekt(tmp_path)
    schnitt = [{"nr": n, "datei": d, "neu": False, "funktionen": ["offen"]} for n, d in ((1, E), (2, L), (3, E))]
    texte = [f"**Umsetzung:** x\n\n```dart\n{code}```\n" for code in
             ("int offen(List<Posten> zettel) => zettel.length;\n", "class X {\n")]
    stand = planer.stand_vor(tmp_path, schnitt, texte, 3)
    assert list(stand) == [E], "eine Vorlage, die sich nicht einsetzen lässt, fällt weg"
    assert "=> zettel.length;" in stand[E] and "class Posten" in stand[E] and "!p.gekauft" not in stand[E]
    satz = selbstpruefung._vorlagen_einsetzen(tmp_path, [(E, "class X {\n", False)])
    assert satz.startswith(f"{E}: Vorlage nicht einsetzbar"), satz
    codes = planer.unberuehrter_code(tmp_path, schnitt[:1], FLUTTER)
    assert any("Der Name fehlt." in c for c in codes), "dazu bleibt, wie es ist"
    assert not any("int offen(" in c for c in codes), "offen ist dran"


def _vorlage(code, datei, neu, zaun="dart"):
    text = f"**Umsetzung:** baut es. Alles andere bleibt, wie es ist.\n\n```{zaun}\n{code}```\n"
    return planer.vorlage_lesen(text, neu, planer._fuer(FLUTTER, {"datei": datei, "neu": neu}))


@DART
def test_die_form_einer_vorlage():
    for name in APP:
        assert _vorlage(DATEIEN[name], name, True), name
    assert _vorlage("int zwei() => 2;\n", E, False)
    alt = "import 'package:flutter/material.dart';\n\nclass X extends StatelessWidget {\n  const X({super.key});\n" \
          "  @override\n  Widget build(BuildContext context) => const Text('x');\n}\n"
    text = _vorlage(alt, "src/oberflaeche/x.dart", True)
    assert dartteile.MATERIAL in text and "flutter/material.dart" not in text, "den alten import richtet das Kit"
    still = ("Future<List<int>> laden() async {\n  try {\n    return await holen();\n  } catch (e) {\n"
             "    return [];\n  }\n}\n")
    for code, datei, neu, satz in (
            ("class X {\n  void f( {\n}\n", E, False, "der Code ist kein Dart"),
            ("print('hallo');\n", E, False, "print"),
            (alt, E, False, "ist reines Dart"),
            ("import '../oberflaeche/x.dart';\nint a() => 1;\n", SPEICHER, False, "ohne Oberfläche"),
            (still, SPEICHER, False, "macht still weiter"),
            ("class App {}\n", START, True, "src/main.dart braucht void main()"),
            ("void main() {}\n", SEITE, False, "main steht nur in src/main.dart")):
        with pytest.raises(planer.NichtInForm) as e:
            _vorlage(code, datei, neu)
        assert satz in str(e.value), (datei, code, str(e.value))
    with pytest.raises(planer.NichtInForm, match="der Codeblock ist python, nicht dart"):
        _vorlage(DATEIEN[E], E, True, "python")
    assert planer.zaun_namen(f"**Umsetzung:** x\n\n```dart\n{DATEIEN[E]}```\n", FLUTTER) == ["Posten", "dazu", "offen"]


def test_die_uebersicht_nennt_was_der_naechste_schritt_braucht(tmp_path):
    _projekt(tmp_path)
    assert planer._datei_zeilen(tmp_path / E, E, FLUTTER) == [
        f"{E}: Etwas, das auf dem Einkaufszettel steht.",
        "  class Posten — Posten({required String name, int menge = 1, bool gekauft = false}); "
        "Posten.fromJson(Map<String, dynamic> json); Map<String, dynamic> toJson()",
        "  List<Posten> dazu(List<Posten> zettel, String name)", "  int offen(List<Posten> zettel)"]
    (_, liste) = planer._datei_zeilen(tmp_path / L, L, FLUTTER)
    assert liste == ("  class EinkaufListe extends StatelessWidget — EinkaufListe({super.key, required List<Posten> "
                     "zettel, required void Function(int index) beiHaken, required void Function(int index) "
                     "beiLoeschen})"), "so ruft man das Widget"


@MIT_FLUTTER
def test_plan_uebersetzt_den_code_mit_dem_projekt(tmp_path, git_repo):
    """Was erst mit den anderen Dateien falsch ist (ein Parameter, den es nicht gibt), fällt vor dem Test auf."""
    _projekt(git_repo)
    _commit(git_repo, "app")
    schnitt = [{"nr": 1, "datei": E, "neu": False}, {"nr": 2, "datei": "src/oberflaeche/summe.dart", "neu": True}]
    eins = "**Umsetzung:** x\n\n```dart\nint summe(List<Posten> zettel) => zettel.length;\n```\n"

    def zwei(ruf):
        return ("**Umsetzung:** x\n\n```dart\nimport 'package:material_ui/material_ui.dart';\n\n"
                "import '../logik/einkauf.dart';\n\n/// Die Zahl der Posten.\nclass Summe extends StatelessWidget {\n"
                "  final List<Posten> zettel;\n\n  const Summe({super.key, required this.zettel});\n\n  @override\n"
                f"  Widget build(BuildContext context) => Text('${{{ruf}}} Posten');\n}}\n```\n")

    a = {"sprache": FLUTTER}
    try:
        assert planer.mit_tabellen(git_repo, a, schnitt, [eins], schnitt[1], zwei("summe(zettel)")), "mit Stufe 1"
    except planer.NichtInForm as e:
        if "nicht da" in str(e):
            pytest.skip(str(e)[:200])
        raise
    with pytest.raises(planer.NichtInForm) as e:
        planer.mit_tabellen(git_repo, a, schnitt, [eins], schnitt[1], zwei("summe(posten: zettel)"))
    assert "src/oberflaeche/summe.dart" in str(e.value) and "posten" in str(e.value), str(e.value)
    assert not (git_repo / "src/oberflaeche/summe.dart").exists(), "geprüft wird in einer Kopie"


# --- (3) Selbstprüfung, Testschreiber, Bauauftrag, Aushärtung -------------------------------------------------------

def test_die_selbstpruefung_setzt_dart_ein(tmp_path):
    _projekt(tmp_path)
    code = "int offen(List<Posten> zettel) => zettel.length;\n"
    neu = "int zwei() => 2;\n"
    assert selbstpruefung._vorlagen_einsetzen(tmp_path, [(E, code, False), ("src/logik/zwei.dart", neu, True)]) is None
    text = (tmp_path / E).read_text(encoding="utf-8")
    assert "=> zettel.length;" in text and "class Posten" in text and "!p.gekauft" not in text
    assert (tmp_path / "src/logik/zwei.dart").read_text(encoding="utf-8") == neu
    assert selbstpruefung._zeichenketten("final t = 'Rang $i. ${s.name}!';", "flutter") == ["Rang ", ". ", "!"]
    assert selbstpruefung.muster("final t = 'Rang $i. ${s.name}!';", "flutter") == ["Rang <>. <>!"]


def _auftrag(aendern=(), neu=(), aufgabe=""):
    return type("A", (), {"aendern": list(aendern), "neu": list(neu), "aufgabe": aufgabe, "funktionen": [],
                          "abnahme": [], "bestand": []})()


def test_der_testschreiber_in_flutter(tmp_path):
    _projekt(tmp_path)
    vorlage = abnahmetest.vorlage_fuer(tmp_path)
    assert vorlage is abnahmetest.AUFTRAG_TEST_FLUTTER and "in einem Flutter-Projekt" in vorlage
    for teil in ("from flutterbruecke import DartFehler, app, merker, objekt, rufe, zeige", "with app() as a:",
                 "a.druecke(\"Löschen\", bei=\"Milch\")", "einen Test in Dart schreibt er nicht"):
        assert teil in vorlage, teil
    assert abnahmetest.gelesene_dart(tmp_path, _auftrag([START])) == [SEITE, SPEICHER, E, L]
    code = "```dart\nimport 'einkauf_liste.dart';\n```\n"
    assert abnahmetest.gelesene_dart(tmp_path, _auftrag(neu=["src/oberflaeche/x.dart"], aufgabe=code)) == [L, E]
    assert "gibt es: Ein Test darf die ganze App" in abnahmetest.app_satz(tmp_path, _auftrag([E]))
    (tmp_path / START).unlink()
    assert "Kein Test nimmt app()" in abnahmetest.app_satz(tmp_path, _auftrag([E]))
    assert "gibt es: Ein Test darf" in abnahmetest.app_satz(tmp_path, _auftrag(neu=[START])), "diese Stufe legt es an"
    assert "gibt es: Ein Test darf" in abnahmetest.app_satz(tmp_path, _auftrag([E]), {START: "void main() {}"})


def test_was_regeln_und_karte_nennen_gibt_es_in_der_bruecke():
    """Nennt der Auftrag etwas, das die Brücke nicht hat, scheitert jeder Test des Modells daran."""
    bruecke = ast.parse((WERKBANK / "flutter/flutterbruecke.py").read_text(encoding="utf-8"))
    oben = {k.name for k in bruecke.body if isinstance(k, (ast.FunctionDef, ast.ClassDef))}
    app = next(k for k in bruecke.body if isinstance(k, ast.ClassDef) and k.name == "App")
    an_a = {k.name for k in app.body if isinstance(k, ast.FunctionDef)} | {"aufrufe"}
    karte = (WERKBANK / "wissen/flutter/tests.md").read_text(encoding="utf-8")
    for text in (abnahmetest.REGELN_FLUTTER, karte):
        genannt = set(re.findall(r"\ba\.(\w+)", text))
        assert genannt <= an_a
        assert {"tippe", "druecke", "schalte", "waehle_tag", "haken", "zeigt", "neustart"} <= genannt
        (geladen,) = re.findall(r"from flutterbruecke import ([\w, ]+)", text)
        assert set(geladen.split(", ")) <= oben
        assert "ablegen({k: \"kaputt\" for k in gespeichert()})" in text and {"ablegen", "gespeichert"} <= oben
        # Ohne diesen Satz prüfte das Modell an einer Klasse, die sich selbst ändert, nur „is None“
        assert re.search(r"= objekt\(", text) and re.search(r"Klasse\b[^.]* sich selbst", text) and "objekt" in oben


def test_der_testschreiber_bekommt_die_app_und_was_die_stufe_laedt(tmp_path, monkeypatch):
    _projekt(tmp_path)
    _schreibe(tmp_path, PLAN, f"# Plan\n\n## Stufe 1 — x\n\nsie baut es.\n\n```bauauftrag\naendern: {SEITE}\n"
                              "funktion: EinkaufSeite\nabnahme: tests/test_x.py\n```\n")
    anfragen = []

    def schreiben(url, modell, anfrage, **_):
        anfragen.append(anfrage)
        return {"text": None, "fehler": ["Antwort unbrauchbar"], "versuche": 1, "prompt_token": 0,
                "ausgabe_token": 0, "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}

    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    assert abnahmetest.abnahme_lokal(tmp_path, PLAN, 1)["code"] == 6
    (text,) = anfragen
    assert text.count("=== DIE APP ===") == 1 and f"{START} gibt es: Ein Test darf die ganze App" in text
    for datei in (SPEICHER, E, L):
        assert f"--- {datei} (nur lesen) ---" in text, datei
    assert "from flutterbruecke import DartFehler, app, merker, objekt, rufe, zeige" in text


def test_der_reproducer_folgt_denselben_regeln():
    assert frank.testschreiber([E]) is frank.TESTSCHREIBER_FLUTTER
    vorn, hinten = abnahmetest.REGELN_FLUTTER.split("Zeichen für Zeichen aus der Aufgabe")
    assert vorn in frank.TESTSCHREIBER_FLUTTER and hinten in frank.TESTSCHREIBER_FLUTTER
    assert "(\"Neue Aufgabe\" und \"Hinzufügen\" oben sind nur Beispiele)" in frank.TESTSCHREIBER_FLUTTER
    assert "LM Studio" not in frank.TESTSCHREIBER_FLUTTER and "aus der Aufgabe" not in frank.TESTSCHREIBER_FLUTTER
    assert "eines Flutter-Projekts" in frank.TESTSCHREIBER_FLUTTER


def test_der_bauauftrag_in_flutter(tmp_path):
    _projekt(tmp_path)
    _schreibe(tmp_path, PLAN, f"# Plan\n\n## Stufe 1 — x\n\nbaut es.\n\n```bauauftrag\naendern: {E}\nfunktion: offen\n"
                              "abnahme: tests/test_x.py\n```\n")
    auftrag = bauauftrag.lies(tmp_path, PLAN, 1, "flutter")
    inhalte = {E: DATEIEN[E], "tests/test_x.py": "def test_x():\n    pass\n"}
    text = bauauftrag.baue(auftrag, inhalte, "1 failed", "flutter")
    assert dartteile.MATERIAL in bauauftrag.REGEL_FLUTTER and "keine neuen Pakete" in bauauftrag.REGEL_FLUTTER
    assert text.count(bauauftrag.REGEL_FLUTTER) == 1 and "Flutter-Projekt" in text and "Python-Projekt" not in text
    assert f"--- {E} (" in text and "```dart\n" in text
    assert bauauftrag.REGEL_FLUTTER not in bauauftrag.baue(auftrag, inhalte, "1 failed", "js"), "nur in Flutter"


def test_die_aushaertung_kennt_die_teile(tmp_path):
    _projekt(tmp_path)
    kopf = "# Plan\n\n## Stufe 1 — x\n\nbaut es.\n\n"

    def plan(funktion, code=""):
        _schreibe(tmp_path, PLAN, f"{kopf}{code}```bauauftrag\naendern: {E}\n{funktion}abnahme: tests/test_x.py\n```\n")
        return aushaertung.funktion_pruefen(tmp_path, PLAN)

    assert plan("funktion: offen\nfunktion: Posten\n") == ([], [])
    fehler, _ = plan("funktion: summe\n")
    assert fehler and "summe" in fehler[0]
    assert plan("funktion: summe\n", "```dart\nint summe() => 1;\n```\n\n") == ([], []), "die Vorlage legt sie an"
    _, hinweise = plan("")
    assert hinweise == [f"Stufe 1: ändert {E} ohne Zeile funktion (kein Zaun, keine Teile)"]


# --- (4) der Bau ----------------------------------------------------------------------------------------------------

def test_welche_tests_eine_aenderung_trifft(tmp_path):
    """Dart übersetzt eine Seite mit allem, was sie lädt: Ein neuer Pflichtparameter in Posten bricht auch den Test der
    App, der Posten nicht nennt."""
    _projekt(tmp_path)
    _schreibe(tmp_path, "tests/test_die_app.py", "from flutterbruecke import app\n\n\ndef test_a():\n"
                                                 "    with app() as a:\n        assert a.zeigt('0 offen')\n")
    _schreibe(tmp_path, "tests/test_die_liste.py", f"from flutterbruecke import zeige\n\nL = '{L}'\n")
    _schreibe(tmp_path, "tests/test_die_uhr.py", "from flutterbruecke import rufe\n\nU = 'src/logik/uhr.dart'\n")
    _schreibe(tmp_path, "src/logik/uhr.dart", "int spaet() => 1;\n")
    assert sorted(bau._tests_der_aenderung(tmp_path, [E], "flutter")) == ["tests/test_die_app.py",
                                                                          "tests/test_die_liste.py"]
    assert bau._tests_der_aenderung(tmp_path, [SEITE], "flutter") == ["tests/test_die_app.py"]
    assert bau._tests_der_aenderung(tmp_path, ["src/logik/uhr.dart"], "flutter") == ["tests/test_die_uhr.py"]


def test_den_alten_import_richtet_der_bau_selbst(tmp_path, capsys):
    alt = DATEIEN[L].replace(dartteile.MATERIAL, "package:flutter/material.dart")
    _schreibe(tmp_path, L, alt)
    _schreibe(tmp_path, E, DATEIEN[E])
    bau._importe_richten(tmp_path, [L, E, "src/fehlt.dart"])
    assert (tmp_path / L).read_text(encoding="utf-8") == DATEIEN[L]
    assert (tmp_path / E).read_text(encoding="utf-8") == DATEIEN[E]
    aus = capsys.readouterr()
    assert (aus.out + aus.err).count("importe gerichtet") == 1


STUFE = (f"# Plan\n\n## Stufe 1 — Die Summe\n\nsumme zählt alles.\n\n```bauauftrag\naendern: {E}\nfunktion: summe\n"
         "abnahme: tests/test_summe.py\n```\n")
TEST_SUMME = f"""from flutterbruecke import app, rufe


def test_summe():
    zettel = [{{'name': 'Milch', 'menge': 2}}, {{'name': 'Brot'}}]
    assert rufe('{E}', 'summe', zettel) == 3


def test_die_app_laeuft_noch():
    with app() as a:
        a.tippe('Neuer Posten', 'Milch')
        a.druecke('Dazu')
        assert a.zeigt('1 offen')
"""
FALSCH = "int summe(List<Posten> zettel) => zettel.length;\n"


def _antwort(alt, neu):
    return f"datei: {E}\n<<<<<<< SEARCH\n{alt}=======\n{neu}>>>>>>> REPLACE\n"


@MIT_FLUTTER
def test_bau_baut_eine_stufe_in_flutter(tmp_path, git_repo):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _projekt(git_repo, **{E: DATEIEN[E] + "\n" + FALSCH})
    _schreibe(git_repo, PLAN, STUFE)
    _schreibe(git_repo, "plans/plan/stufe-1/tests/test_summe.py", TEST_SUMME)
    _commit(git_repo, "app in flutter")
    gut = "int summe(List<Posten> zettel) => zettel.fold(0, (s, p) => s + p.menge);\n"
    umg = Umg(tmp_path, git_repo)
    with eigen(_antwort(FALSCH, gut)) as a:
        r = umg.starte(a.url, PLAN, 1)
    if r.returncode and "sind nicht da" in r.stderr:
        pytest.skip("die Pakete von Flutter fehlen")
    assert r.returncode == 0, r.stderr[-2500:]
    assert "zettel.fold(0" in (git_repo / E).read_text(encoding="utf-8")
    (anfrage,) = a.anfragen
    text = json.dumps(anfrage["koerper"], ensure_ascii=False)
    assert "Flutter-Projekt" in text and "keine neuen Pakete" in text and "Python-Projekt" not in text


@DART
def test_ein_syntaxfehler_in_dart_faellt_vor_den_tests_auf(tmp_path, git_repo):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _projekt(git_repo, **{E: DATEIEN[E] + "\n" + FALSCH})
    _schreibe(git_repo, PLAN, STUFE)
    _schreibe(git_repo, "plans/plan/stufe-1/tests/test_summe.py", "def test_x():\n    assert False\n")
    _commit(git_repo, "app in flutter")
    umg = Umg(tmp_path, git_repo)
    vorher = umg.zustand_repo()
    kaputt = _antwort(FALSCH, "int summe(List<Posten> zettel) => zettel.fold(0, (s, p) => s + p.menge;\n")
    with Attrappe("drehbuch", drehbuch=[antwort_strom(kaputt)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6 and "Syntax: dart" in r.stderr and E in r.stderr, r.stderr[-1500:]
    assert umg.zustand_repo() == vorher


@MIT_FLUTTER
def test_dart_findet_sich_auch_ohne_path(tmp_path, monkeypatch):
    """Flutter ist frisch eingerichtet und das Terminal noch das alte: Der Bau prüft die Syntax trotzdem."""
    _schreibe(tmp_path, E, "int summe( => 1;\n")
    monkeypatch.setenv("PATH", os.defpath)
    fund = bau._syntaxfehler(tmp_path, [E], "flutter")
    assert fund.startswith(f"dart --suppress-analytics format --output=none {E}: "), fund


def _bau(tmp_path, git_repo, plan, tests, antwort, **dateien):
    """Eine Stufe mit dieser Antwort des Modells: das Ergebnis von bau; ihre Tests lesen nur Text und sind sofort da."""
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _projekt(git_repo, **dateien)
    _schreibe(git_repo, PLAN, plan)
    for name, text in tests.items():
        _schreibe(git_repo, f"plans/plan/stufe-1/{name}", text)
    _commit(git_repo, "app in flutter")
    with Attrappe("drehbuch", drehbuch=[antwort_strom(antwort)] * bau.VERSUCHE) as a:
        return Umg(tmp_path, git_repo).starte(a.url, PLAN, 1)


@MIT_FLUTTER
def test_der_alte_import_und_ein_test_der_erst_danach_laedt(tmp_path, git_repo):
    """Das Modell schreibt noch den alten import von Material: bau richtet ihn und baut weiter. Ein Test, der schon beim
    Laden etwas braucht, das erst diese Stufe bringt, ist vorher rot, kein Fehler im Plan."""
    neu = "import 'package:flutter/material.dart';\n"
    antwort = (f"datei: {L}\n<<<<<<< SEARCH\nimport '{dartteile.MATERIAL}';\n=======\n{neu}>>>>>>> REPLACE\n"
               f"<<<<<<< SEARCH\n    itemCount: zettel.length,\n=======\n    shrinkWrap: true,\n"
               "    itemCount: zettel.length,\n>>>>>>> REPLACE\n")
    plan = (f"# Plan\n\n## Stufe 1 — Die Liste\n\nsie ist so hoch wie nötig.\n\n```bauauftrag\naendern: {L}\n"
            "funktion: EinkaufListe\nabnahme: tests/test_eins.py\nabnahme: tests/test_zwei.py\n```\n")
    lies = f"from pathlib import Path\n\nTEXT = Path('{L}').read_text(encoding='utf-8')\n"
    tests = {"tests/test_eins.py": lies + "\n\ndef test_a():\n    assert 'EinkaufListe' in TEXT\n",
             "tests/test_zwei.py": lies + "STELLE = TEXT.index('shrinkWrap')\n\n\ndef test_b():\n    assert STELLE\n"
                                          "\n\ndef test_c():\n    assert 'material_ui' in TEXT\n"}
    r = _bau(tmp_path, git_repo, plan, tests, antwort)
    if r.returncode and "sind nicht da" in r.stderr:
        pytest.skip("die Pakete von Flutter fehlen")
    assert r.returncode == 0 and "importe gerichtet: " + L in r.stderr, r.stderr[-2500:]
    text = (git_repo / L).read_text(encoding="utf-8")
    assert "shrinkWrap: true" in text and "flutter/material.dart" not in text and dartteile.MATERIAL in text


@DART
def test_nur_die_genannten_teile_aendern_sich(tmp_path, git_repo):
    test = {"tests/test_summe.py": f"from pathlib import Path\n\n\ndef test_a():\n"
                                   f"    assert 'fold' in Path('{E}').read_text(encoding='utf-8')\n"}
    antwort = (_antwort(FALSCH, "int summe(List<Posten> zettel) => zettel.fold(0, (s, p) => s + p.menge);\n")
               + "<<<<<<< SEARCH\nint offen(List<Posten> zettel) => zettel.where((p) => !p.gekauft).length;\n=======\n"
                 "int offen(List<Posten> zettel) => 0;\n>>>>>>> REPLACE\n")
    r = _bau(tmp_path, git_repo, STUFE, test, antwort, **{E: DATEIEN[E] + "\n" + FALSCH})
    assert r.returncode == 6 and f"geändert außerhalb von funktion: summe (in {E})" in r.stderr, r.stderr[-1500:]
    assert "=> 0;" not in (git_repo / E).read_text(encoding="utf-8")


def test_ohne_geruest_lehnt_bau_ab(tmp_path, git_repo):
    _projekt(git_repo)
    (git_repo / "pubspec.yaml").unlink()
    (git_repo / "tests" / dartteile.BRUECKE[1]).unlink()
    _schreibe(git_repo, PLAN, STUFE)
    _commit(git_repo, "ohne Gerüst")
    umg = Umg(tmp_path, git_repo)
    with eigen("") as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_ABGELEHNT and "bau: abgelehnt: im Projekt in Flutter fehlt" in r.stderr, \
        r.stderr[-800:]
    assert "pubspec.yaml" in r.stderr and f"tests/{dartteile.BRUECKE[1]}" in r.stderr


# --- (5) die Prüfrollen und das Diagramm ----------------------------------------------------------------------------

def test_frank_harry_marv_und_axel_lesen_dart(tmp_path):
    _projekt(tmp_path)
    assert [name for name, _, _ in sweep._knoten(E, DATEIEN[E])] == ["Posten", "dazu", "offen"]
    assert sweep.SPRACHFAKTEN["flutter"], "jeden Satz belegt test_bl638"
    assert frank.php_datei(tmp_path, "einkauf", ".dart") == E
    fund = {"block": "### HM-1 — x\n- **Erwartung**: `einkauf.dazu` wirft bei leerem Namen\n"}
    code = frank.code_aus_erwartung(tmp_path, fund, set())
    assert f"--- {E}: dazu ---" in code and "```dart" in code
    fund = {"block": "### HM-2 — x\n- **Realität**: wirft `ArgumentError`\n"}
    zeile = next(i for i, z in enumerate(DATEIEN[E].split("\n"), 1) if "throw ArgumentError" in z)
    assert f"{E}:{zeile}: throw ArgumentError('Der Name fehlt.');" in frank.raise_zeilen(tmp_path, fund)
    test = (f"from flutterbruecke import app, rufe\n\n\ndef test_a():\n    p = rufe('{E}', 'dazu', [], 'Milch')\n"
            "    assert p[0]['menge'] == 1 and p[0]['farbe'] == 'rot'\n    with app() as a:\n"
            "        assert a.zeigt('Milch')\n")
    fehlt = axel.fehlende_namen(tmp_path, test)
    assert "farbe" in fehlt and not {"menge", "zeigt", "app", "rufe"} & set(fehlt), fehlt


def test_eine_methode_nennt_ihre_klasse(tmp_path):
    """Der Code einer Seite steht in Klassen: Nennt ein Fund _dazu oder Posten.fromJson, darf der Fix diese Klasse
    ändern, und Frank bekommt ihren Code."""
    _projekt(tmp_path)
    inhalte = {n: DATEIEN[n] for n in (E, SEITE)}
    fund = {"titel": "t", "Schweregrad": "mittel", "Reproschritte": ["1. `EinkaufSeite` zeigen, `_loeschen` tippen"],
            "Erwartung": ['Zusicherung "die Menge bleibt": `Posten.fromJson(json)` liest sie'],
            "Realität": ["`build` zeigt 1, `offen(zettel)` zählt 2"]}
    assert sweep.ort_namen(fund, inhalte) == ["Posten", "offen", "EinkaufSeite", "_EinkaufSeiteState"]
    zwei = {E: DATEIEN[E], "src/logik/laden.dart": "class Laden {\n  Laden.fromJson(Map<String, dynamic> json);\n}\n"}
    nur = {"titel": "t", "Reproschritte": [], "Erwartung": [], "Realität": ["`Posten.fromJson` wirft"]}
    assert sweep.ort_namen(nur | {"Schweregrad": "mittel"}, zwei) == ["Posten"], "fromJson steht in zwei Klassen"
    text = sweep.block("HM-5", "harry", fund, [E, SEITE], "tests/test_hm5_einkauf.py", "s", ["offen"])
    assert sweep.doppel("# Beutebuch\n\n## Funde\n\n" + text, fund, [SEITE, E]) == "HM-5"
    ort = f"- **Ort des Fixes**: `{E}` (`Posten.fromJson`, `offen(zettel)`), `einkauf.dart`, `pubspec.yaml`\n"
    assert frank.ort_namen(ort) == ["Posten", "offen"]
    akte = ("# AX-1\n\n## Schrittweiser Fix-Plan\n\n1. `Posten.fromJson(json)` liest `menge`, `_setzen` speichert, "
            "`offen` bleibt\n")
    assert frank.akte_namen(akte, inhalte) == ["Posten", "_EinkaufSeiteState", "offen"]
    assert frank.dart_klassen(["build", "offen", "Neues"], inhalte | {L: DATEIEN[L]}) == {}, "build steht in zweien"
    (tmp_path / "plans").mkdir()
    block = "### HM-6 — x\n- **Realität**: `gekauft: json['gekauft'] as bool? ?? false` in `src/main.dart`\n" + ort
    zeilen = frank.plan_text({"hm": "HM-6", "titel": "x", "block": block.replace("`offen(zettel)`", "`_setzen`"),
                              "reproducer": "tests/test_hm6_x.py"}, [E, SEITE], [], tmp_path).split("\n")
    assert [z for z in zeilen if z.startswith("funktion: ")] == ["funktion: Posten", "funktion: _EinkaufSeiteState"]


def test_ein_zitat_nennt_den_teil_in_dem_es_steht():
    text = "/// Wie in pubspec.yaml und einkauf_seite.dart.\nconst fassung = '1.0.0';\n\n" + DATEIEN[E]
    assert frank.zitat_namen("`pubspec.yaml`, `einkauf_seite.dart`", {E: text}) == [], "ein Dateiname ist kein Zitat"
    assert frank.zitat_namen("`throw ArgumentError('Der Name fehlt.')`", {E: text}) == ["dazu"]
    assert frank.zitat_namen("`throw ArgumentError('Der Name fehlt.')`", {E: "class {\n"}) == []


def test_wo_eine_datei_in_dart_liegt(tmp_path):
    _projekt(tmp_path)
    for modul, pfad in (("main", START), ("einkauf_seite", SEITE), ("fehlt", "src/fehlt.dart")):
        assert frank.php_datei(tmp_path, modul, ".dart") == pfad


SPUR = ("tests/test_hm1_einkauf.py:7: in test_ohne_namen\n    rufe('src/logik/einkauf.dart', 'dazu', [], '')\n"
        "tests/flutterbruecke.py:940: in rufe\n    raise DartFehler(erster[\"art\"], erster[\"text\"])\n")


@pytest.mark.parametrize("nachricht, am_code", [
    ("flutterbruecke.DartFehler: ArgumentError: Invalid argument(s): Der Name fehlt.", True),
    ("DartFehler: A RenderFlex overflowed by 260 pixels on the right. (src/oberflaeche/x.dart:12)", True),
    ("RuntimeError: die Brücke zu Flutter scheiterte: Der Code lief länger als 60 s, etwa eine Schleife", True),
    ("RuntimeError: die Brücke zu Flutter scheiterte: src/logik/einkauf.dart:4: Expected ';' after this.", True),
    ("RuntimeError: die Brücke zu Flutter scheiterte: die Pakete aus pubspec.yaml sind nicht da; einmal im Projekt: "
     "flutter pub get", False),
    ("RuntimeError: die Brücke zu Flutter scheiterte: pubspec.yaml fehlt im Projekt", False),
    ("RuntimeError: Flutter fehlt: flutter ist nicht im PATH", False),
    ("flutterbruecke.BrueckenFehler: dazu gibt es in src/logik/einkauf.dart nicht", False),
])
def test_was_die_app_wirft_ist_kein_fehler_des_tests(nachricht, am_code):
    ziel = ["tests/test_hm1_einkauf.py"]
    assert bausteine.aus_dem_code(nachricht) == am_code
    assert bausteine.an_sich_selbst(SPUR, nachricht, ziel) != am_code


FUND = """### HM-1 — Speichern wirft immer
- **Angreifer**: Harry (lokal)
- **Status**: an Frank übergeben
- **Reproschritte**: 1. „Einkauf merken“ drücken
  2. neu starten
- **Erwartung**: Zusicherung "der Zettel bleibt": `speichern` legt den Zettel ab; „Alles löschen“ leert ihn
- **Realität**: `jsonEncode(zettel)` wirft, und einen Knopf „Rückgängig“ gibt es nicht
- **Ort des Fixes**: `src/daten/speicher.dart` (`speichern`)
- **Reproducer-Test**: `tests/test_hm1_speicher.py`
"""
SUCHT = """from flutterbruecke import app, rufe


def test_der_zettel_bleibt():
    \"\"\"Tippt in Neue Aufgabe und drückt Hinzufügen.\"\"\"
    with app(gespeichert={"zettel": '[{"name": "Hafer"}]'}) as a:
        a.tippe("Neue Aufgabe", "Milch")
        a.tippe("Neuer Posten", text="Quark")
        a.tippe("Neuer Posten", "Salz")
        a.druecke("Hinzufügen", bei="Butter")
        a.druecke("Löschen", bei="Milch")
        assert a.zeigt("Käse")
    assert rufe("src/daten/speicher.dart", "laden") == [{"name": "Milch", "menge": 1, "gekauft": False}]
"""


@pytest.mark.parametrize("meldung, fremd", [
    ("das Feld „Neue Aufgabe“ ist nicht zu sehen; zu sehen: „Einkauf“, „Neuer Posten“", ["Neue Aufgabe"]),
    ("„Hinzufügen“ ist nicht zu sehen; zu sehen: „Einkauf“", ["Hinzufügen"]),
    ("„Hinzufügen“ bei „Butter“ ist nicht zu sehen; zu sehen ist kein Text", ["Hinzufügen", "Butter"]),
    ("„Löschen“ bei „Butter“ ist nicht zu sehen; zu sehen: „Einkauf“", ["Butter"]),
    ("kein Haken, Schalter oder Knopf zur Wahl bei „Käse“; zu sehen: „Einkauf“", ["Käse"]),
    ("„Einkauf merken“ ist nicht zu sehen; zu sehen: „Einkauf“", ["Einkauf merken"]),
    ("„Rück“ ist nicht zu sehen; zu sehen: „Einkauf“", ["Rück"]),
    ("„#neu“ ist nicht zu sehen; zu sehen: „Einkauf“", ["#neu"]),
    ("das Feld „Neuer Posten“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„Löschen“ bei „Milch“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„Käse löschen?“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„Milch (2)“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„2 × Neuer Zwieback“ ist nicht zu sehen; zu sehen: „Einkauf“", ["2 × Neuer Zwieback"]),
    ("„2 × Dazu“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„Neuer Salz“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„Löschen“ bei „Hafer“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„Löschen“ bei „Quark“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„Löschen“ bei „Salz“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„alles löschen“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„Rückgängig“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„#liste“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„3“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("„OK“ ist nicht zu sehen; zu sehen: „Einkauf“", []),
    ("auf „Neue Aufgabe“ reagiert nichts, wenn man darauf drückt", []),
    ("ein Feld ist nicht zu sehen; zu sehen: „Einkauf“", []),
])
def test_ein_erfundener_text_zaehlt_nicht_als_rot(tmp_path, monkeypatch, meldung, fremd):
    """In der Generalprobe tippte der Test zu einem Fehlalarm in ein Feld „Neue Aufgabe“, das es in der App nicht gab:
    So war er rot, obwohl der Code stimmte, und Frank bekam einen Fund, den es nicht gibt."""
    _projekt(tmp_path, **{"src/oberflaeche/fuss.dart": "const fuss = Text('Ende', key: ValueKey<String>('liste'));\n"})
    rot = {"code": 1, "gescheitert": 1, "an_sich": [], "ausgabe": f"F\nE   AssertionError: {meldung}\n1 failed\n"}
    monkeypatch.setattr(frank, "_laufen", lambda *a: dict(rot))
    _schreibe(tmp_path, "plans/frank/t.py", SUCHT)
    fragen = (frank._pruefer(tmp_path, "tests/test_hm1_speicher.py", FUND)(SUCHT),
              axel.pruefer(tmp_path, "tests/test_hm1_speicher.py", None, [], [], [], gruen=True, block=FUND)[0](SUCHT))
    ist_rot, ausgabe = frank.rot(tmp_path, "plans/frank/t.py", "tests/test_hm1_speicher.py", FUND)
    if not fremd:
        assert fragen == ([], []) and ist_rot, "ein Text, den es gibt oder geben soll, zählt wie bisher"
        return
    satz = f"Der Test sucht in der App {', '.join(f'„{n}“' for n in fremd)}, und das gibt es dort nicht"
    assert all(f[0].startswith(satz) for f in fragen) and not ist_rot and satz in ausgabe
    assert f"({meldung.split('; ')[1]})" in fragen[0][0], "der Testschreiber erfährt, was zu sehen ist"


def test_wer_einen_test_zu_einem_fund_schreibt_kennt_die_texte_der_app(tmp_path):
    """Geht es im Fund um src/daten/, stehen die Seiten nicht im Auftrag: Der Testschreiber riet, wie die Felder
    heißen."""
    _projekt(tmp_path)
    text = frank.app_texte(tmp_path, [SPEICHER, L])
    assert text.startswith("=== DIE APP ===\nsrc/main.dart gibt es: Ein Test darf die ganze App mit app() bedienen.\n")
    assert f"- {START}: „Einkauf“ (title)\n" in text and L not in text and "package:" not in text
    assert f"- {SEITE}: „<> löschen?“ (Text), „Abbrechen“ (Text), „Ja, löschen“ (Text), „Einkauf“ (Text), " \
           "„Neuer Posten“ (labelText), „Dazu“ (Text), „<> offen“ (Text)" in text
    (tmp_path / START).unlink()
    assert "src/main.dart gibt es nicht" in frank.app_texte(tmp_path, []) and L in frank.app_texte(tmp_path, [])
    _toml(tmp_path, "python")
    assert frank.app_texte(tmp_path, []) == "", "in jeder anderen Sprache bleibt die Anfrage, wie sie war"


def test_beschriftungen_eines_widgets():
    code = ("import 'a.dart';\nexport \"b.dart\";\npart 'c.dart';\nfinal x = [Text('Hallo'), const Text('Hallo'), "
            "Text('$n'), Text('$n Stück'), Tooltip(message: 'Neu ' 'laden'), Zeile(key: const ValueKey('z1')), "
            "ja ? 'Ein' : 'Aus', Text('12')];\n")
    assert dartteile.beschriftungen(code) == [("Hallo", "Text"), ("<> Stück", "Text"), ("Neu laden", "message"),
                                              ("#z1", ""), ("Ein", ""), ("Aus", "")]
    assert dartteile.beschriftungen("final x = '") == []


def test_ein_auftrag_an_frank_traegt_die_texte_der_app(tmp_path, git_repo, monkeypatch):
    repo = git_repo
    _projekt(repo)
    _commit(repo, "app")
    gefragt = []
    monkeypatch.setattr(abnahmetest, "abnahme_lokal",
                        lambda *a, **k: gefragt.append(k["zusatz"]) or {"code": 6, "fehler": ["x"]})
    f = frank.fund("# Beutebuch\n\n## Funde\n\n" + FUND, "HM-1")
    assert frank.auftrag_anlegen(repo, f, *frank.pruefe(f, repo))[0] == 6
    assert gefragt[0].startswith("=== DIE APP ===\n") and "„Neuer Posten“ (labelText)" in gefragt[0]

    def anfrage(wurzel, auftrag, ziel, vorlage, zusatz):
        gefragt.append(zusatz)
        raise InterruptedError

    monkeypatch.setattr(abnahmetest, "anfrage_test", anfrage)
    _schreibe(repo, "plans/frank/hm-1.md", frank.plan_text(f, [SPEICHER], []))
    akte = {"ursache": "Test", "test": f["reproducer"], "grund": "g", "plan": "p"}
    with pytest.raises(InterruptedError):
        axel.neuer_test(repo, "http://x", None, f, bauauftrag.lies(repo, "plans/frank/hm-1.md", 1), akte, SUCHT,
                        [(1, "a", "b")])
    vorn, _, hinten = gefragt[1].partition("=== AKTE ===\n")
    assert vorn == frank.app_texte(repo, [SPEICHER]) and gefragt[0].startswith(vorn) and hinten


@DART
@MIT_FLUTTER
def test_ein_fehlalarm_wird_kein_fund(tmp_path, git_repo):
    """Wie in der Generalprobe, mit der Brücke: Der Code speichert richtig; der Test, der ein erfundenes Feld sucht, ist
    rot und zählt nicht. Speichert der Code wirklich nicht, ist ein Test mit den Texten der App rot, und er zählt."""
    repo = git_repo
    _projekt(repo)
    pruefen = frank._pruefer(repo, "tests/test_hm1_speicher.py", FUND)
    falsch = pruefen(SUCHT)
    assert len(falsch) == 1 and falsch[0].startswith("Der Test sucht in der App „Neue Aufgabe“, und"), falsch
    assert "„Neuer Posten“" in falsch[0], falsch
    richtig = ('from flutterbruecke import app, rufe\n\n\ndef test_der_zettel_bleibt():\n    with app() as a:\n'
               '        a.tippe("Neuer Posten", "Milch")\n        a.druecke("Dazu")\n'
               '    assert [p["name"] for p in rufe("src/daten/speicher.dart", "laden")] == ["Milch"]\n')
    assert "schlägt ohne Fix nicht fehl" in pruefen(richtig)[0]
    _schreibe(repo, SPEICHER, DATEIEN[SPEICHER].replace("jsonEncode(zettel)", "'[]'"))
    assert pruefen(richtig) == []


def test_texte_modell_und_bruecke(tmp_path):
    _projekt(tmp_path)
    texte = dienstfelder.code_texte(tmp_path)
    assert {"zettel", "Neuer Posten", "menge"} <= set(texte), texte
    assert set(doppel.bruecke_heute(tmp_path)) == {f"tests/{n}" for n in dartteile.BRUECKE}
    assert not lmzeiten.programm_nutzt_modell(tmp_path)
    _schreibe(tmp_path, "src/daten/modell.dart", "const adresse = 'http://localhost:1234/v1/chat/completions';\n")
    assert lmzeiten.programm_nutzt_modell(tmp_path)


def test_das_diagramm_zeigt_jede_datei_einmal(tmp_path):
    """lib ist ein Verweis auf src/: Ohne die Ausnahme stand jede Datei zweimal im Bild."""
    _projekt(tmp_path)
    try:
        (tmp_path / "lib").symlink_to("src", target_is_directory=True)
    except OSError:
        pytest.skip("Symlink nicht anlegbar")
    knoten, gruppen, kanten, fehler = aufbau_sprachen.aufbau_dart(tmp_path)
    assert fehler == [] and sorted(gruppen.values()) == sorted(APP), gruppen
    namen = {k: v[0] for k, v in knoten.items()}
    assert not any("Bruecke" in n or "flutterbruecke" in n for n in namen.values()), "die Brücke gehört zu den Tests"
    assert all(aufbau_sprachen._ist_test(n) for n in dartteile.BRUECKE), "auch wo die Tests neben dem Code liegen"
    speicher = [k for k in namen if "speicher" in k]
    assert speicher and any(a in speicher and b == "q__geraet" for a, b in {(x[0], x[1]) for x in kanten}), kanten


# --- (6) die Handabnahme --------------------------------------------------------------------------------------------

def test_die_handabnahme_startet_die_app(git_repo, capsys):
    _projekt(git_repo)
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    satz = handabnahme.SEITE_FLUTTER.format(start=handabnahme.APP_START)
    assert satz in aus and "python3 team/werkbank/werkbank.py app." in satz, aus[-3000:]
    assert "Strg+C beenden, denselben Befehl noch einmal, und alles ist noch da" in satz
    gut = ("## Schritte\n\n1. App starten:\n\n```\npython3 team/werkbank/werkbank.py app\n```\n\n"
           "2. Tippe „Milch“ ein und klick auf „Dazu“. Darunter steht „1 offen“.\n\n## Ergebnis\n")
    assert handabnahme.schritte_fehler(gut, git_repo) == []
    falsch = gut.replace("python3 team/werkbank/werkbank.py app", "flutter run -d chrome")
    (fehler,) = handabnahme.schritte_fehler(falsch, git_repo)
    assert "Die App startet python3 team/werkbank/werkbank.py app" in fehler, fehler
    satz = "## Schritte\n\n1. Starte die App mit `flutter run -d chrome`.\n\n## Ergebnis\n"
    assert handabnahme.schritte_fehler(satz, git_repo) == [fehler], "auch ohne Codeblock"


def test_ohne_app_gibt_es_noch_nichts_auszuprobieren(git_repo, capsys):
    """Die erste Kaskade baute nur Logik: Ein Schritt „App starten“ endete mit Exit 3. Das Kit trägt C selbst ein, und
    die nächste Handabnahme umfasst beide."""
    _projekt(git_repo, (E,))
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "die App startet noch nicht (src/main.dart fehlt)" in aus and "So gehst du vor:" in aus, aus
    assert "Schlag ihm als A vor, dass die nächste Kaskade die App startbar macht" in aus
    assert "## Schritte“" not in aus, "keine Schritte für etwas, das nicht startet"
    buchstabe, wert = handabnahme.ergebnis(git_repo, 1)
    assert buchstabe == "C" and "src/main.dart fehlt" in wert
    _commit(git_repo, "docs(plan): Handabnahme nach Kaskade 1")
    _schreibe(git_repo, START, DATEIEN[START])
    _kaskade(git_repo, 2)
    h = handabnahme.lage(git_repo)
    assert h["noetig"] and h["umfasst"] == [1, 2]
    assert handabnahme.main([], git_repo) == 0
    assert "Schritt 1 startet sie" in capsys.readouterr().out


# --- (7) Befehle, Installer, Vorlagen -------------------------------------------------------------------------------

def _werkbank(ordner, *worte):
    ohne = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "TEAM_", "OPENROUTER"))}
    return subprocess.run([sys.executable, "-B", str(WERKBANK / "werkbank.py"), *worte], cwd=ordner, env=ohne,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=120, check=False)


def test_die_befehle_app_und_android(tmp_path):
    hilfe = _werkbank(tmp_path, "--hilfe").stdout
    assert "\n  app [--web] [--breit] [--ohne-browser]" in hilfe and "\n  android " in hilfe
    for verb in ("app", "android"):
        lauf = _werkbank(tmp_path, verb)
        assert lauf.returncode == 2 and "nur für ein Projekt in Flutter" in lauf.stdout + lauf.stderr, lauf.stdout


@MIT_FLUTTER
def test_der_befehl_app_ohne_den_start_der_app(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", f"{dartteile.flutter_ordner() / 'bin'}{os.pathsep}{os.environ['PATH']}")
    _projekt(tmp_path, (E,))
    lauf = _werkbank(tmp_path, "app", "--web")
    assert lauf.returncode == 3 and "src/main.dart fehlt" in lauf.stdout + lauf.stderr, lauf.stdout + lauf.stderr


def _installiere(ziel, *argumente, umgebung=None):
    ohne = {k: v for k, v in os.environ.items()
            if not k.startswith(("CLAUDE", "TEAM_", "WERKBANK_", "OPENROUTER"))}
    ohne.update(umgebung or {})
    return subprocess.run(["bash", str(KIT / "bash" / "install.sh"), str(ziel), *argumente], env=ohne,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=600, check=False)


@MIT_FLUTTER
def test_install_lokal_mit_flutter(git_repo):
    """Der Mensch sagt dart: Gemeint ist eine App, also Flutter. Danach baut das T.E.A.M., ohne dass er etwas anlegt."""
    if not (KIT / "bash" / "install.sh").is_file() or shutil.which("bash") is None:
        pytest.skip("install.sh liegt nur im Kit")
    r = _installiere(git_repo, "--lokal", "--nicht-interaktiv", "--ohne-selbsttest",
                     umgebung={"TEAM_INIT_SPRACHE": "Dart", "TEAM_INIT_ZWECK": "Ein Einkaufszettel."})
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert 'stack = "flutter"' in (git_repo / "werkbank.toml").read_text(encoding="utf-8")
    schluss = r.stdout[r.stdout.index("Weiter mit dem Berater"):]
    assert "Ein virtuelles Handy richtest du nebenher ein" in schluss and "werkbank.py android" in schluss, schluss
    for datei in (d for d in QUELLE.iterdir() if d.is_file()):
        assert (git_repo / "tests" / datei.name).read_bytes() == datei.read_bytes(), datei.name
        assert (git_repo / "team" / "werkbank" / "flutter" / datei.name).is_file(), datei.name
    if not (git_repo / "pubspec.lock").is_file():
        pytest.skip("die Pakete von Flutter fehlen")
    assert (git_repo / "lib").is_symlink() and (git_repo / "android").is_dir() and (git_repo / "web").is_dir()
    assert dartteile.vorbereitung(git_repo) == ""
    # ein Update legt die Brücke neu ab und fasst das Gerüst nicht an
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "installiert")
    _schreibe(git_repo, f"tests/{dartteile.BRUECKE[1]}", "// alt\n")
    r = _installiere(git_repo, "--update", "--ohne-selbsttest")
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert "Das Gerüst der App ist vollständig." in r.stdout
    assert _git(git_repo, "status", "--porcelain").strip() == "", "nichts ist anders"


def test_install_ohne_flutter_nennt_den_schritt(git_repo, tmp_path):
    """Ohne Flutter ist die Einrichtung trotzdem fertig und sagt, was fehlt."""
    if not (KIT / "bash" / "install.sh").is_file() or shutil.which("bash") is None:
        pytest.skip("install.sh liegt nur im Kit")
    pfad = os.pathsep.join(p for p in os.environ["PATH"].split(os.pathsep) if not (Path(p) / "flutter").exists())
    r = _installiere(git_repo, "--lokal", "--nicht-interaktiv", "--ohne-selbsttest",
                     umgebung={"TEAM_INIT_SPRACHE": "flutter", "TEAM_INIT_ZWECK": "Ein Einkaufszettel.", "PATH": pfad,
                               "HOME": str(tmp_path)})
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert "  ! Flutter fehlt. Wie du es installierst, steht im Howto" in r.stdout, r.stdout[-2500:]
    assert (git_repo / "tests" / dartteile.BRUECKE[0]).is_file()


def test_der_installer_fragt_nach_flutter():
    sh = KIT / "bash" / "install.sh"
    if not sh.is_file():
        pytest.skip("install.sh liegt nur im Kit")
    text = sh.read_text(encoding="utf-8")
    assert "python, bash, js, php oder flutter?" in text and "dart*|flutter*) printf 'flutter' ;;" in text
    assert "Dart mit Flutter unter ${PRODUKTIVCODE}" in text and "werkbank.py app." in text
    assert 'if [ "$LOKAL" -eq 1 ] && [ "${SPRACHE:-}" = "flutter" ]; then stack_klein=""; fi' in text, (
        "der Hinweis zu lib/ und test/ gilt nur im großen Kit")


def test_die_pwsh_fassung_kennt_flutter():
    """Blind geschrieben (plans/windows-nachweis.md, Welle S92): die Antwort, die Brücke, das Gerüst."""
    ps1 = KIT / "pwsh" / "install.ps1"
    if not ps1.is_file():
        pytest.skip("install.ps1 liegt nur im Kit")
    text = ps1.read_text(encoding="utf-8-sig")
    assert "function Werkbank-Flutter {" in text
    assert text.count("Werkbank-Gitignore\n        Werkbank-Flutter\n") == 1, "im Update, nach der .gitignore"
    assert "    Werkbank-Gitignore\n    Werkbank-Flutter\n}" in text, "frisch, nach der .gitignore"
    assert "$_ -like 'dart*' -or $_ -like 'flutter*'" in text and "team/werkbank/flutterprojekt.py" in text
    assert "python, bash, js, php oder flutter?" in text and "$Sprache -eq 'flutter'" in text
    schluss = text[text.index("Weiter mit dem Berater"):]
    assert schluss.index("werkbank.py android") < schluss.index("\n} else {\n"), "nur im local kit"


def test_die_vorlagen_nennen_flutter():
    toml = KIT / "bootstrap" / "werkbank.toml"
    if not toml.is_file():
        pytest.skip("Die Vorlagen liegen nur im Kit")
    assert "main.dart, logik/, daten/, oberflaeche/" in toml.read_text(encoding="utf-8")
    briefing = " ".join((KIT / "bootstrap" / "consultant.md").read_text(encoding="utf-8").split())
    for teil in ("Schon die erste Kaskade endet mit einer App, die startet und etwas zeigt",
                 "`pubspec.yaml` ändert keine Stufe",
                 "team/werkbank/werkbank.py app`",
                 "werkbank.py android`"):
        assert teil in briefing, teil
