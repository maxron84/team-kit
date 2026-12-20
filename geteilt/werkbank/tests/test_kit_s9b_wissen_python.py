"""Skizze H, Welle S9b (BL-397): die Karten für Python.

DER ANLASS (2026-12-08, vor S9)
    Entschieden wie empfohlen: eigene Spickzettel, auf Deutsch, Python und Bash zuerst. Welle S9a brachte die
    Mechanik und die Karten für Bash; diese Welle die für Python. Die Form jeder Karte (Index, Größe, Aufbau, Syntax
    der Beispiele) prüft test_kit_s9a_wissen.py für jede Sprache.

WAS HIER GEPRUEFT WIRD
    (1) Python hat die zehn Themen der Welle, seit Welle S57 dazu sqlite und REST (Kit-BL-534, Kit-BL-535).
    (2) Die Beispiele halten die Regeln, die plan dem Modell für Python gibt: auf oberster Ebene nur Docstring,
        imports, Namen und der Startblock if __name__ == "__main__"; typografische Zeichen in Zeichenketten nur als
        Escape; Zeilen höchstens 120 Zeichen (das gilt für jede Karte jeder Sprache, den Index ausgenommen).
    (3) plan gibt in einem Python-Projekt die passenden Karten mit, und die Annahmen nennen sie.
"""
import ast
import re

import pytest

import planer
import selbstpruefung
import wissen

PY = planer.PY
S = chr(0x2014)
THEMEN_PYTHON = ("geruest", "fehler", "eingaben", "dateien", "umgebung", "daten", "ausgaben", "tests", "stil",
                 "fallen",
                 # Welle S57 (Kit-BL-534, Kit-BL-535): sqlite und REST, auf Wunsch des Owners
                 "sqlite", "rest-server", "rest-client")
TYPOGRAFISCH = re.compile("[„“”—–]")
AUFTRAG = ("**Plan:** Kaskade 2 " + S + " Pakete\n**Typ:** Produkt\n**Auftrag:** nennt fehlende Pakete.\n"
           "**Vorbild:** keins\n---\n\n## Schnittstelle\n\n"
           "- src/pakete.py (neu): fehlende(namen) fragt dpkg über subprocess und gibt die fehlenden Namen zurück.\n"
           "- Was sudo braucht, gibt das Programm nur als Zeile zum Kopieren aus.\n")
SCHNITT = [{"nr": 1, "titel": "Pakete", "datei": "src/pakete.py", "neu": True, "funktionen": [],
            "inhalt": "fehlende(namen) ruft dpkg über subprocess; die Zeile zum Kopieren mit sudo."}]


def _startblock(knoten):
    return (isinstance(knoten, ast.If) and isinstance(knoten.test, ast.Compare)
            and {ast.unparse(knoten.test.left), ast.unparse(knoten.test.comparators[0])} == {"__name__", "'__main__'"})


# --- (1) die Themen -------------------------------------------------------------------------------------------------

def test_python_hat_die_themen_der_wellen():
    assert "python" in wissen.sprachen(), "Die Karten für Python fehlen."
    assert sorted(k.datei for k in wissen.index("python")) == sorted(f"{t}.md" for t in THEMEN_PYTHON)


# --- (2) die Regeln der Vorlage -------------------------------------------------------------------------------------

@pytest.mark.parametrize("karte", wissen.index("python") if "python" in wissen.sprachen() else [],
                         ids=lambda k: getattr(k, "datei", str(k)))
def test_die_python_beispiele_halten_die_regeln_der_vorlage(karte):
    for zaun, code in wissen.codebloecke(wissen.lesen("python", karte)):
        assert zaun == "python", f"{karte.datei}: Codeblock {zaun}"
        assert not TYPOGRAFISCH.search(code), f"{karte.datei}: typografische Zeichen nur als Escape"
        baum = ast.parse(code)
        for i, knoten in enumerate(baum.body):
            assert selbstpruefung.oberste(knoten, i == 0) or _startblock(knoten), (
                f"{karte.datei} Zeile {knoten.lineno}: auf oberster Ebene nur Docstring, imports, Namen und der "
                "Startblock")
        assert all(not _startblock(k) for k in baum.body[:-1]), f"{karte.datei}: der Startblock steht am Ende"


@pytest.mark.parametrize("sprache, karte", [(s, k) for s in wissen.sprachen() for k in wissen.index(s)],
                         ids=lambda x: getattr(x, "datei", x))
def test_jede_zeile_jeder_karte_hat_hoechstens_120_zeichen(sprache, karte):
    lang = [nr for nr, z in enumerate(wissen.lesen(sprache, karte).split("\n"), 1) if len(z) > 120]
    assert not lang, f"{sprache}/{karte.datei}: Zeilen {lang}"


# --- (3) plan -------------------------------------------------------------------------------------------------------

def test_plan_gibt_in_python_die_passenden_karten_mit(tmp_path):
    a = {"text": AUFTRAG, "dateien": [], "sprache": PY}
    text = planer.anfrage_vorlage(a, tmp_path, SCHNITT, [], SCHNITT[0])
    karten = wissen.auswahl("python", AUFTRAG, planer.schnitt_text(SCHNITT), titel=SCHNITT[0]["titel"])
    assert "umgebung.md" in [k.datei for k, _ in karten], [k.datei for k, _ in karten]
    assert text.startswith(planer.VORLAGE + wissen.abschnitt(karten, "python", wissen.praefix(tmp_path))
                           + "\n=== AUFTRAG ===\n")
    assert "So programmiert dieses Projekt in Python:" in text


def test_die_annahmen_nennen_die_karten_auch_in_python():
    kopf = {"Plan": "Kaskade 2 " + S + " Pakete", "Typ": "Produkt", "Auftrag": "nennt fehlende Pakete.",
            "Vorbild": "keins"}
    a = {"text": AUFTRAG, "kopf": kopf, "rumpf": "## Schnittstelle\n\n- pakete.\n", "sprache": PY,
         "pfad": "plans/team-kaskade-2-pakete/auftrag.md"}
    vorlage = '**Umsetzung:** neu.\n\n```python\n"""pakete: fehlende Pakete."""\n\n\ndef f():\n    """Nichts."""\n```'
    text = planer.plan_text(a, SCHNITT, [vorlage], ["naht: pakete.f: f sagt nichts."])
    namen = ", ".join(k.datei[:-3] for k, _ in wissen.auswahl("python", AUFTRAG, planer.schnitt_text(SCHNITT),
                                                              titel=SCHNITT[0]["titel"]))
    assert ("- Wissen in der Anfrage nach der Vorlage (werkbank.py wissen python <thema>): "
            f"Stufe 1: {namen}.\n") in text
