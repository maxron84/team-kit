"""Skizze H, Welle S93 (Kit-BL-663): Am letzten Schritt scheitert kein fertiger Plan mehr.

DER ANLASS (2026-12-28, nachts, die dritte Kaskade der Probe-App in Flutter)
    Der Schnitt und die Texte aller vier Stufen waren nach dreizehn Minuten fertig. Danach fragt plan nach dem Fokus für
    Harry und Marv. Das Modell dachte zwei Minuten und antwortete nichts; der zweite Versuch dachte fast drei Minuten
    und kam durch. Wäre auch der dritte leer geblieben, hätte plan mit Exit 6 geendet und alle Stufen verworfen. In
    fünf früheren Wellen war genau das an der Form des Fokus passiert (Kit-BL-413, 456, 542, 610 und 633).
    (1) Nach einer unbrauchbaren Antwort denkt der nächste Versuch kürzer, wie beim Testschreiber und beim Bau.
    (2) Kommt in keinem Versuch ein Fokus in Form, schreibt ihn das Kit aus dem Schnitt, den Texten der Stufen und den
        Entscheiden des Auftrags. Der Plan sagt es unter Annahmen.
"""
from types import SimpleNamespace

import lmrest
import planer
import pytest

Z = "`" * 3
S = chr(0x2014)
PY, SPRACHEN = planer.PY, planer.wege.SPRACHEN


def _erg(text):
    return SimpleNamespace(text=text, prompt_token=10, ausgabe_token=5, denk_token=1, einlesen_s=0.5, erzeugen_s=1.0)


def _lesen(text):
    if text != "gut":
        raise planer.NichtInForm(f"nicht gut: {text}")
    return "WERT"


@pytest.fixture
def modell(monkeypatch):
    """Antworten der Reihe nach; stufen sammelt die Denkstufe jeder Anfrage."""
    m = SimpleNamespace(antworten=[], stufen=[], texte=[])

    def auftrag(url, name, text, max_tokens=0, denkstufe=""):
        m.stufen.append(denkstufe)
        m.texte.append(text)
        antwort = m.antworten.pop(0)
        if isinstance(antwort, Exception):
            raise antwort
        return _erg(antwort)

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return m


# --- (1) nach einer unbrauchbaren Antwort denkt das Modell kürzer --------------------------------------------------

LEER = "leere Antwort"


@pytest.mark.parametrize("antworten, stufen", [
    (["gut"], ["medium"]),
    ([lmrest.AntwortUnbrauchbar(LEER), "gut"], ["medium", "low"]),
    ([lmrest.AntwortUnbrauchbar(LEER), "schlecht", "gut"], ["medium", "low", "low"]),
    (["schlecht", "gut"], ["medium", "medium"]),
    (["schlecht", lmrest.AntwortUnbrauchbar(LEER), "gut"], ["medium", "medium", "low"]),
])
def test_nach_einer_leeren_antwort_denkt_es_kuerzer(modell, tmp_path, antworten, stufen):
    modell.antworten = list(antworten)
    assert planer.fragen("http://x", "ANFRAGE", _lesen, tmp_path, "p#stufe-1") == ("WERT", [])
    assert modell.stufen == stufen


def test_eine_eigene_denkstufe_gilt_von_anfang_an(modell, tmp_path):
    modell.antworten = ["schlecht", "gut"]
    assert planer.fragen("http://x", "ANFRAGE", _lesen, tmp_path, "p#fokus", denkstufe="low") == ("WERT", [])
    assert modell.stufen == ["low", "low"]


# --- (2) der Fokus aus dem Schnitt ---------------------------------------------------------------------------------

AUFTRAG = """## Lage

Die App hat eine Liste.

## Entscheide

- Die erste Liste heißt „Meine ToDos".
- Eine leere Liste zeigt 'Die Liste ist leer.'

## Schnittstelle

- `lade()` liest beide Formate.
"""


def _stufe(nr, datei, neu=False, funktionen=(), titel="T"):
    return {"nr": nr, "titel": titel, "neu": neu, "datei": datei, "funktionen": list(funktionen), "inhalt": "x."}


def _text(umsetzung, code, zaun):
    return f"**Umsetzung:** {umsetzung}\n\n{Z}{zaun}\n{code}\n{Z}"


FAELLE = {
    "python": ([_stufe(1, "src/zahl.py", neu=True), _stufe(2, "src/haupt.py", funktionen=["main"])],
               [_text("`wert()` liefert eins.", "import os\n\n\ndef wert():\n    return 1", "python"),
                _text("`main` druckt den Wert.\nAlles andere bleibt.", "def main():\n    print(1)", "python")],
               ["naht: zahl.wert: `wert()` liefert eins.",
                "naht: haupt.main: `main` druckt den Wert. Alles andere bleibt."]),
    "bash": ([_stufe(1, "src/haus-assistent.sh", funktionen=["START"])],
             [_text("Der Startblock ruft `status.sh`.", 'if [ "$0" = x ]; then\n  :\nfi', "bash")],
             ["naht: haus-assistent.START: Der Startblock ruft `status.sh`."]),
    "js": ([_stufe(1, "src/zaehlen.js", neu=True), _stufe(2, "src/stil.css", neu=True)],
           [_text("`zaehle` zählt.", "export function zaehle(a) {\n  return a.length;\n}", "javascript"),
            _text("Die Farben.", "body { color: red; }", "css")],
           ["naht: zaehlen.zaehle: `zaehle` zählt."]),
    "php": ([_stufe(1, "src/neu.php", neu=True)],
            [_text("Die Seite speichert.", "<?php\ndeclare(strict_types=1);\n?>\n<!doctype html>\n<p>x</p>", "php")],
            ["naht: neu.seite: Die Seite speichert."]),
    "flutter": ([_stufe(1, "src/logik/todo.dart", funktionen=["TodoListe"])],
                [_text("`TodoListe` bekommt `name` (Vorgabe `'Meine ToDos'`).", "class TodoListe {}", "dart")],
                ['naht: todo.TodoListe: `TodoListe` bekommt `name` (Vorgabe `"Meine ToDos"`).']),
}


@pytest.mark.parametrize("name", FAELLE)
def test_je_stufe_eine_naht_mit_dem_text_ihrer_umsetzung(name):
    schnitt, texte, erwartet = FAELLE[name]
    a = {"sprache": SPRACHEN[name], "rumpf": AUFTRAG}
    zeilen = planer.fokus_aus_dem_schnitt(a, schnitt, texte)
    assert zeilen[:-1] == erwartet
    assert zeilen[-1] == ('bewusst: Die erste Liste heißt „Meine ToDos". Eine leere Liste zeigt "Die Liste ist leer."')
    assert planer.fokus_lesen("\n".join(zeilen), schnitt) == zeilen, "derselbe Leser nimmt ihn an"


def test_ohne_entscheide_steht_nichts_unter_bewusst():
    schnitt, texte, erwartet = FAELLE["python"]
    assert planer.fokus_aus_dem_schnitt({"rumpf": "## Lage\n\nNeu.\n"}, schnitt, texte) == erwartet


def test_nur_seiten_und_stile_haben_trotzdem_eine_naht():
    """Sonst fände der Sweep keine („fokus: keine naht“)."""
    schnitt, texte = [_stufe(1, "src/stil.css", neu=True)], [_text("Die Farben.", "p { color: red; }", "css")]
    a = {"sprache": SPRACHEN["js"], "rumpf": ""}
    assert planer.fokus_aus_dem_schnitt(a, schnitt, texte) == ["naht: stil.seite: Die Farben."]


def test_ohne_text_steht_der_titel_da():
    schnitt = [_stufe(1, "src/zahl.py", funktionen=["wert"], titel="Der Wert")]
    assert planer.fokus_aus_dem_schnitt({"rumpf": ""}, schnitt, [f"{Z}python\ndef wert():\n    return 1\n{Z}"]) == [
        "naht: zahl.wert: Der Wert"]


@pytest.mark.parametrize("text, erwartet", [
    ("eins\nzwei   drei", "eins zwei drei"),
    ("geht's und 'so'", 'gehts und "so"'),
    ("‚unten‘ und ’oben’", '"unten" und "oben"'),
    ("Ein Satz. Noch einer. Der dritte ist lang.", "Ein Satz. Noch einer."),
    ("einlangerTextganzohneSatzende", "einlangerTextganzohneSat …"),
])
def test_eine_zeile(text, erwartet):
    assert planer._eine_zeile(text, 24 if "langer" in text else 30) == erwartet


# --- der ganze Lauf ------------------------------------------------------------------------------------------------

def _plan(modell, tmp_path, monkeypatch, fokus):
    """planer.lauf mit einem kleinen Auftrag in Python; fokus: die Antworten auf die Frage nach dem Fokus."""
    ort = tmp_path / "plans" / "team-kaskade-20-x" / "auftrag.md"
    ort.parent.mkdir(parents=True)
    ort.write_text(f"# Auftrag\n\n**Plan:** Kaskade 20 {S} X\n**Typ:** Bau\n**Auftrag:** BL-9\n**Vorbild:** keins\n\n"
                   "---\n\n## Lage\n\nNeu.\n\n## Entscheide\n\n- Es liefert eins.\n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    modell.antworten = [f"## Stufe 1 {S} Eins\nneu: src/eins.py\ninhalt: f.\n",
                        _text("`f` liefert eins.", "def f():\n    return 1", "python"), *fokus]

    class Sitzung:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def modell(self, name):
            return 0.0

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        quelle = wurzel / planer.bauauftrag.lies(wurzel, plan, stufe).abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text("import sys\nfrom pathlib import Path\n\n"
                          "sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))\n\n\n"
                          "def test_f():\n    from eins import f\n    assert f() == 1\n", encoding="utf-8")
        return {"code": 0, "geschrieben": [], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(planer.lmsteuerung, "Sitzung", Sitzung)
    monkeypatch.setattr(planer.abnahmetest, "abnahme_lokal", abnahme_lokal)
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    code, meldung = planer.lauf(tmp_path, "plans/team-kaskade-20-x/auftrag.md")
    plan = tmp_path / "plans" / "team-kaskade-20-x.md"
    return code, meldung, plan.read_text(encoding="utf-8") if plan.is_file() else ""


def test_drei_leere_antworten_kosten_den_plan_nicht_mehr(modell, tmp_path, monkeypatch):
    code, meldung, plan = _plan(modell, tmp_path, monkeypatch, [lmrest.AntwortUnbrauchbar(LEER)] * 3)
    assert code == 0, meldung
    assert modell.stufen[2:] == ["medium", "low", "low"]
    assert f"{Z}fokus\nnaht: eins.f: `f` liefert eins.\nbewusst: Es liefert eins.\n{Z}\n" in plan
    assert ("- Der Fokus kommt aus dem Schnitt und den Texten der Stufen: In 3 Versuchen schrieb das Modell keinen in "
            "Form, zuletzt: Antwort unbrauchbar: leere Antwort (Kit-BL-663).\n") in plan
    assert not (tmp_path / "notizen" / "plan").exists(), "kein Entwurf: Es gibt keinen Halt"


def test_ein_fokus_in_form_gilt_wie_bisher(modell, tmp_path, monkeypatch):
    code, meldung, plan = _plan(modell, tmp_path, monkeypatch, [f"{Z}fokus\nnaht: eins.f: liefert 1.\n{Z}\n"])
    assert code == 0, meldung
    assert f"{Z}fokus\nnaht: eins.f: liefert 1.\n{Z}\n" in plan and "Der Fokus kommt aus dem Schnitt" not in plan
