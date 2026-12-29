"""Welle S105 (Kit-BL-716): Was der Auftrag in „…“ nennt und kein Entwurf wörtlich trägt, prüft der Test der Stufe. Vorher
endete plan dort mit Exit 6 und warf den fertigen Plan weg.

DER ANLASS (2026-12-28)
    Ein kleines neues Projekt mit dem echten Modell, eine Sammlung für Rezepte in PHP: Zwölf Stufen standen nach sieben
    Minuten, dann verlangte der Abgleich „1 Prise“, „250 g Mehl, 3 Eier, 1 Prise Salz“ und „{menge} {bezeichnung}“ im
    Code, zwei Runden lang, und plan endete mit Exit 6. Alle drei sind Beispiele für das, was der Mensch einträgt. Der
    Berater fuhr denselben Auftrag unverändert noch einmal. Im Feld hielt plan aus demselben Grund mindestens achtmal an
    (Kit-BL-515, Kit-BL-565, Kit-BL-605), und jedes Mal stimmte der Entwurf.
"""
import planer
import pytest
import selbstpruefung

REZEPTE = """## Schnittstelle

- `src/index.php` — die Startseite mit allen Rezepten und der Suche.
  - Daneben ein Suchfeld mit der Leerfeld-Eingabe „Suchen, z. B. Tomate“ und ein Knopf „Suchen“.
  - Darunter je ein Eintrag pro Rezept: „{name}“, ein Link zum Rezept, und darunter in einem Satz die Zutaten,
    etwa „250 g Mehl, 3 Eier, 1 Prise Salz“. Der Eintrag ist klickbar und öffnet das Rezept.
- `src/rezept.php?id={id}` — die Seite eines einzelnen Rezepts.
  - Darunter die Zutaten, je Zutat eine Zeile: „{menge} {bezeichnung}“.
  - Ist eine Suche ohne Treffer, steht der Satz „Keine Rezepte gefunden für {suchbegriff}.“
- `src/logik/rezepte.php`:
  - `zutaten_zu_satz(array $zutaten): string` — macht aus den Zutaten den Ein-Satz-Text
    „250 g Mehl, 3 Eier, 1 Prise Salz“; leere Liste gibt den leeren String.
- Die Menge ist ein freier Text, wie sie sich liest: „250 g“, „3“, „1 Prise“; Menge und Zutat liegen in
  zwei Feldern.
"""


def test_nur_was_die_seite_immer_zeigt_wird_verlangt():
    assert [t for _, t in selbstpruefung.wortlaut(REZEPTE)] == [
        "Suchen, z. B. Tomate", "Suchen", "Keine Rezepte gefunden für {suchbegriff}."]


@pytest.mark.parametrize("satz, verlangt", [
    ("Der Knopf heißt „Neuer Eintrag“, etwa „Milch“ steht danach da. Unten steht „Milch“.", ["Neuer Eintrag"]),
    ("Er zeigt etwa „Rotwein“ und den Knopf „Rot“.", ["Rot"]),  # ein Teil eines Worts ist kein Teil des Beispiels
    ("Je Zeile „{zahl} — {urteil}“, darüber „Rang {i}: {name}“.", ["Rang {i}: {name}"]),
    ("Am Anfang steht „0,00 €“.", ["0,00 €"]),
    ("Er sagt „Nichts gefunden“.", ["Nichts gefunden"])])
def test_beispiele_und_formen(satz, verlangt):
    assert [t for _, t in selbstpruefung.wortlaut(f"## Schnittstelle\n\n- {satz}\n")] == verlangt


def test_der_testschreiber_bekommt_was_fehlt():
    schnitt = [{"nr": 1, "titel": "Eins", "neu": True, "datei": "src/a.py", "wortlaut": ["am Prüfstand", "1 Prise"]},
               {"nr": 2, "titel": "Zwei", "neu": True, "datei": "src/b.py"}]
    texte = ["```python\ndef f():\n    return 1\n```\n"] * 2
    zusatz = planer._zusatz(schnitt, texte, schnitt[0])
    assert "nicht wörtlich im Code der Vorlage: „am Prüfstand“, „1 Prise“. Zeigt das Programm so einen Text" in zusatz
    assert "Ist er ein Beispiel für Daten" in zusatz and planer._zusatz(schnitt, texte, schnitt[1]) == ""


def test_die_runde_laesst_dem_modell_einen_ausweg(tmp_path, monkeypatch):
    """„1 Prise“ in den Code zu schreiben, machte die Vorlage schlechter; das Modell darf sie lassen, wie sie ist."""
    schnitt = [{"nr": 1, "titel": "Eins", "neu": True, "datei": "src/a.py", "inhalt": "f."}]
    texte, gefragt = ["```python\ndef f():\n    return 1\n```\n"], []
    monkeypatch.setattr(planer, "fragen", lambda url, text, *a, **k: (gefragt.append(text), (None, ["x"]))[1])
    monkeypatch.setattr(planer, "anfrage_vorlage", lambda *a: "ANFRAGE\n")
    a = {"rumpf": "## Schnittstelle\n\n- `src/a.py`: zeigt „am Prüfstand“.\n", "plan": "plans/x.md", "sprache": planer.PY}
    assert planer.wortlaut_runden("http://x", a, tmp_path, tmp_path / "n", schnitt, texte, {1: 1}) == [
        "Stufe 1: „am Prüfstand“"]
    assert len(gefragt) == 1 and planer.NUR_BEISPIEL in gefragt[0]
    assert schnitt[0]["wortlaut"] == ["am Prüfstand"]


# --- Kit-BL-717: ein Stil für alle Seiten --------------------------------------------------------------------------------

def test_in_php_teilen_sich_alle_seiten_einen_stil():
    """Vier Seiten bekamen vier Stile, je mit eigener Stufe: zwölf Stufen statt neun, und jede Seite sähe anders aus."""
    assert "Alle Seiten teilen sich einen Stil, src/stil/style.css, und er ist eine einzige Stufe" in planer.SCHNITT_PHP
    assert "stil/<name>.css" not in planer.SCHNITT_PHP + planer.VORLAGE_PHP
    assert 'href=\\"/stil/style.css\\"'.replace("\\", "") in planer.VORLAGE_PHP
