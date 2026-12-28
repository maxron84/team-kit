"""Skizze H, Welle S92 (Kit-BL-647): plan findet einen Text der Schnittstelle auch dann, wenn der Berater gerade
Zeichen nimmt oder die Punkte des Musters mitschreibt.

DER ANLASS
    In der Probe für das erste Projekt in Flutter schrieb der Berater alle Beschriftungen der App als „…Hinzufügen…":
    mit den Punkten aus dem Muster „…“ seines Briefings und am Ende mit einem geraden Zeichen. Gelesen wurde nur, was
    auch mit dem runden Zeichen endet. plan hätte also keinen dieser Texte im Code gesucht, und das Modell hätte die
    Punkte in die App gebaut. Mit einem Beispiel statt des Musters im Briefing schrieb er "Eintragen", ganz in geraden
    Zeichen; auch das las plan nicht. Dem Kopf fehlte die Zeile Plan; das sagt stand, bevor der Mensch einen Befehl
    bekommt.

WAS HIER GEPRUEFT WIRD
    (1) Ein Text zählt auch mit einem geraden Zeichen am Ende, ganz in geraden Zeichen, in \u201c…\u201d und in »…«; was
        wirklich so heißt („… und 5 weitere“, „Lädt…“, „Datei "x" fehlt“), bleibt; Zäune, Backticks, Code und die
        Abschnitte neben der Schnittstelle bleiben unberührt.
    (2) Der Auftrag, den das Modell liest, trägt die gerichtete Fassung; die Datei des Beraters ändert sich nicht.
    (3) Das Briefing macht es mit echten Texten vor und nennt den Kopf Zeile für Zeile.
"""
from pathlib import Path

import pytest

import planer
import selbstpruefung

WURZEL = Path(__file__).resolve().parents[3]
KOPF = "**Plan:** Kaskade 1 — Todoliste\n**Typ:** Bau\n**Auftrag:** Eine Todoliste.\n**Vorbild:** keins\n\n---\n\n"


def _texte(*zeilen):
    return [t for _, t in selbstpruefung.wortlaut("## Schnittstelle\n\n" + "\n".join(zeilen) + "\n")]


@pytest.mark.parametrize("zeile, texte", [
    ('- Knopf: „…Hinzufügen…"', ["Hinzufügen"]),
    ("- Knopf: „…Hinzufügen…“", ["Hinzufügen"]),
    ('- Knopf: „...Hinzufügen..."', ["Hinzufügen"]),
    ('- Ohne Todos: „…Noch keine Todos. Füge oben eine hinzu."', ["Noch keine Todos. Füge oben eine hinzu."]),
    ('- Titel: „Meine Todos"', ["Meine Todos"]),
    ("- Titel: „Meine Todos”", ["Meine Todos"]),
    ('- Feld „Was fehlt?", Knopf „Eintragen" und Knopf „Löschen“', ["Was fehlt?", "Eintragen", "Löschen"]),
    ('- „Noch {n} offen" steht darunter', ["Noch {n} offen"]),
    ('- `titel()` liefert `„Meine Todos"`', ["Meine Todos"]),
    ('- Titel "Meine Todos", Feld "Was fehlt?" und ("Eintragen")', ["Meine Todos", "Was fehlt?", "Eintragen"]),
    ('- Knopf: "…Löschen…"/"Zurück".', ["Löschen", "Zurück"]),
    ('- Knopf "Löschen": nur ein Bild', ["Löschen"]),
    ("- Knopf \u201cEintragen\u201d und Knopf »Löschen«", ["Eintragen", "Löschen"]),
    ('- „Datei "x" fehlt“ und "Datei fehlt"', ['Datei "x" fehlt', "Datei fehlt"]),
    ('- `eintragen(text)` meldet "Bitte einen Text eingeben."', ["Bitte einen Text eingeben."]),
])
def test_ein_text_wird_gefunden(zeile, texte):
    assert _texte(zeile) == texte


@pytest.mark.parametrize("text", [
    "… und 5 weitere", "Lädt…", "Datei \"x\" fehlt", "Bitte warten...", "Größe: 5\" bis 7\"", "Wer? \"Ich\""])
def test_ein_text_der_wirklich_so_heisst_bleibt(text):
    assert _texte(f"- Meldung: „{text}“") == [text]


@pytest.mark.parametrize("zeile", [
    "- Das Muster „…“ steht für jeden Text",
    "- Ein Zeichen „ ohne Ende",
    '- Ein Zeichen „ ohne Ende, dann `print("x")`',
    '- `Seite(titel: "Meine Todos")` steht in Backticks',
    '- Gespeichert als {"text": "Milch", "offen": true} oder { "text": "Brot" }',
    '- Seite(titel = "Meine Todos") und rufe("speichern")',
    '- Breite: 5" bis 7" je Feld, sonst 5"x7"',
    '- Das "neu"e Feld',
    '- <a href="seite.html">weiter</a>',
    '- Ein leerer Text "" zählt nicht',
])
def test_was_kein_text_ist_bleibt_stehen(zeile):
    rumpf = f"## Schnittstelle\n\n{zeile}\n"
    assert selbstpruefung.zitate_richten(rumpf) == rumpf


@pytest.mark.parametrize("auf", ["„", '"'])
def test_ein_text_ueber_zwei_zeilen(auf):
    assert _texte(f"- Ohne Todos: {auf}Noch keine Todos.", '  Füge oben eine hinzu." steht da') == [
        "Noch keine Todos. Füge oben eine hinzu."]


@pytest.mark.parametrize("danach", ['- Schlüssel: "todos"', '1. Schlüssel: "todos"', '\nSchlüssel: "todos"',
                                    '```\n"todos"\n```', '```\nx\n```\nSchlüssel: "todos"'])
def test_ein_offenes_zeichen_reicht_nicht_in_den_naechsten_punkt(danach):
    """Gelesen wird dort nur, was im nächsten Punkt für sich steht."""
    rumpf = f"## Schnittstelle\n\n- Titel: „Meine Todos\n{danach}\n"
    erwartet = rumpf if "```\n\"todos" in danach else rumpf.replace('"todos"', "„todos“")
    assert selbstpruefung.zitate_richten(rumpf) == erwartet


def test_nur_die_schnittstelle_und_keine_zaeune():
    davor = '## Lage\n\nEr sagt: „…und dann speichern" dazu, und "nichts weiter".\n\n'
    zaun = '```text\n„…Zaun…"\n```\n\n```json\n{"a": "„…b…"}\n```\n'
    danach = '\n## Danach\n\n„…so bleibt es" auch hier.\n'
    rumpf = davor + '## Schnittstelle\n\n- Titel: „…Meine Todos…"\n\n' + zaun + '- Knopf: „Löschen"\n' + danach
    erwartet = davor + "## Schnittstelle\n\n- Titel: „Meine Todos“\n\n" + zaun + "- Knopf: „Löschen“\n" + danach
    assert selbstpruefung.zitate_richten(rumpf) == erwartet


def test_auch_mit_zeilenenden_von_windows():
    assert selbstpruefung.zitate_richten('## Schnittstelle\r\n\r\n- Titel: „Meine Todos"\r\n') == (
        "## Schnittstelle\n\n- Titel: „Meine Todos“\n")


def test_plan_sucht_den_text_im_code():
    rumpf = '## Schnittstelle\n\n- Knopf: „…Hinzufügen…"\n'
    stuecke = selbstpruefung.wortlaut(rumpf)
    assert selbstpruefung.fehlende(stuecke, ['x = "Hinzufügen"\n']) == []
    assert selbstpruefung.fehlende(stuecke, ['x = "Anlegen"\n']) == [("zitat", "Hinzufügen", 0)]


def test_die_datei_eines_punktes_gilt_auch_dafuer():
    assert selbstpruefung.dateien('## Schnittstelle\n\n- `src/oberflaeche/seite.dart`: Titel „…Meine Todos…"\n') == {
        "Meine Todos": {"src/oberflaeche/seite.dart"}}


def _auftrag(tmp_path, text):
    pfad = tmp_path / "plans" / "team-kaskade-1-todoliste" / "auftrag.md"
    pfad.parent.mkdir(parents=True)
    pfad.write_text(text, encoding="utf-8")
    return pfad


def test_das_modell_liest_die_gerichtete_fassung(tmp_path):
    roh = KOPF + '## Lage\n\nNeu.\n\n## Schnittstelle\n\n- Titel: „…Meine Todos…"\n'
    pfad = _auftrag(tmp_path, roh)
    a = planer.auftrag_lesen(tmp_path, pfad.relative_to(tmp_path).as_posix())
    assert a["rumpf"] == "## Lage\n\nNeu.\n\n## Schnittstelle\n\n- Titel: „Meine Todos“"
    assert pfad.read_text(encoding="utf-8") == roh


def test_eine_ueberschrift_statt_der_zeile_plan_sagt_plan_vor_dem_modell(tmp_path):
    pfad = _auftrag(tmp_path, KOPF.replace("**Plan:** ", "# ") + "## Lage\n\nNeu.\n")
    with pytest.raises(planer.PlanFalsch, match="im Kopf fehlt Plan"):
        planer.auftrag_lesen(tmp_path, pfad.relative_to(tmp_path).as_posix())


# --- Briefing ---------------------------------------------------------------------------------------------------------

def _briefing():
    pfad = WURZEL / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("Das Briefing liegt nur im Kit.")
    return pfad.read_text(encoding="utf-8")


def test_das_briefing_macht_es_mit_echten_texten_vor():
    text = _briefing()
    assert "„…“" not in text and "„...“" not in text
    glatt = " ".join(text.split())
    assert ("jeden Text, jedes Feld und jeden Knopf so, wie der Mensch ihn liest, passend zur Sache: in einer "
            "Todoliste etwa das Feld „Was ist zu tun?“, in einem Einkaufszettel „Was fehlt?“, dazu der Knopf "
            "„Eintragen“; ein Knopf, der nur ein Bild trägt, hat einen Hinweis, etwa „Löschen“.") in glatt


def test_der_kopf_aus_dem_briefing_ist_in_form(tmp_path):
    glatt = " ".join(_briefing().split())
    zeilen = ("**Plan:** Kaskade <N> — <Titel>", "**Typ:** Bau", "**Auftrag:** <ein Satz>",
              "**Vorbild:** <Datei, Karte des Wissens oder keins>")
    assert ("Er beginnt ohne Überschrift mit vier Zeilen: " + ", ".join(f"`{z}`" for z in zeilen)
            + "; dann eine Zeile `---`, dann die Abschnitte `## Lage`, `## Entscheide` und "
              "`## Schnittstelle`.") in glatt
    kopf = "\n".join(zeilen).replace("<N>", "1").replace("<Titel>", "Todoliste")
    pfad = _auftrag(tmp_path, kopf + "\n\n---\n\n## Lage\n\nNeu.\n\n## Entscheide\n\n- A\n\n## Schnittstelle\n\n- x\n")
    a = planer.auftrag_lesen(tmp_path, pfad.relative_to(tmp_path).as_posix())
    assert a["kopf"]["Plan"] == "Kaskade 1 — Todoliste" and a["kopf"]["Typ"] == "Bau"
