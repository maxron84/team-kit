"""Welle S121 (Kit-BL-769 bis Kit-BL-771): Was in `Feld Q` den ersten Plan aufhielt, vier Läufe statt einem.

DER ANLASS (2026-12-31)
    Kaskade 1 baute eine kleine Website, mit Texten einer alten, die unter legacy/ liegt. plan brauchte dafür vier Läufe
    von je rund fünf Minuten und der Berater davor zehn Schritte:
    (1) BL-769: Die Prüfung auf einen Dienst im Netz hielt an gewöhnlichen Links an, auch als der Auftrag schon sagte, es
        seien nur Linkziele. Am Ende nahm der Berater einen Link heraus, der auf die Seite gehört.
    (2) BL-770: Der Auftrag sagte, eine Überschrift gebe es hier nicht; der Abgleich der Texte verlangte sie im Code.
    (3) BL-771: Der Auftrag verlangte Texte „wörtlich aus dem alten Projekt“, ohne sie zu nennen. Das Modell sieht
        legacy/ nie; es erfand sie, samt einer falschen Anschrift.
    Alle Beispiele hier sind erfunden.
"""
from pathlib import Path

import pytest

import kitpfade
import planer
import selbstpruefung
import werkbank
from test_bl444_bl445_s25_testdatei_und_roter_plan import AUFTRAG, _projekt, _stand

A = "https://api.example.org/v1/wetter"


# --- (1) Kit-BL-769: Ein Link ist kein Abruf ------------------------------------------------------------------------------

@pytest.mark.parametrize("text", [
    f"- Der Befehl `bezug` ruft `{A}` ab, den Stand.", f"- Abruf von `{A}`, dann weiter.",
    f"- Noch einmal: {A} und fertig.", f"- Das Wetter kommt von `{A}`.", f"- Quelle der Kurse: `{A}`.",
    f"- Die Seite holt beim Öffnen die Daten von `{A}`.", f"- `ladeWetter()` lädt `{A}` mit fetch.",
    f"- Der Dienst: `{A}`, je Ort eine Anfrage.", f"- Endpunkte:\n  - `{A}`: das Wetter von heute",
    f"- Klickt der Mensch auf „Aktualisieren“, fragt das Programm `{A}`.",
    f"- Ein Link „Karte“ auf `https://karten.example.org`.\n- Der Stand kommt von `{A}`.",
    f"- Ohne Verbindung gibt es keine Netz-Anfragen, dann steht der letzte Stand da.\n- Quelle: `{A}`.",
    f"- Das Programm fragt keinen weiteren Dienst im Netz ab, nur `{A}`; ihn ruft es stündlich ab."])
def test_ein_dienst_bleibt_ein_dienst(text):
    assert A in planer.dienst_adressen(f"## Schnittstelle\n\n{text}\n")[0]


@pytest.mark.parametrize("text", [
    f"- Der Link „Karte“ zeigt auf `{A}`.", f"- Unten steht `<a href=\"{A}\">Karte</a>`.",
    f"- zwei Links: „E-Mail“ mit der Adresse `mailto:a@example.org`\n  und „Karte“ mit der Adresse `{A}`.",
    f"- Der Knopf „Karte“ öffnet `{A}` im Browser.", f"- Ein Klick auf das Bild führt zu `{A}`.",
    f"- Die Links im Fuß:\n  - Karte: `{A}`\n  - Backen: `https://backen.example.org`",
    f"### Links im Fuß\n\n- Karte: `{A}`", f"Im Fuß stehen drei Links:\n\n- Karte: `{A}`",
    f"- Der Absatz lautet „Mehr dazu in der Erklärung des Anbieters\n  ({A}).“",
    f"- Der Absatz lautet „Mehr dazu in der Erklärung des Anbieters ({A}).\"",
    f"- Das Programm fragt keinen Dienst im Netz ab: `{A}` und\n  `https://backen.example.org` sind nur Linkziele, die "
    "der Mensch im Browser anklickt; es lädt keinen Inhalt\n  vom Netz.",
    f"- Es gibt keine Netz-Anfragen.\n- Im Fuß steht die Adresse `{A}`."])
def test_ein_link_haelt_plan_nicht_auf(text):
    assert planer.dienst_adressen(f"## Schnittstelle\n\n{text}\n") == ([], False)


def test_die_meldung_nennt_den_ausweg(git_repo):
    _projekt(git_repo, f"## Schnittstelle\n\n- Im Fuß steht `{A}`.\n")
    satz = planer.dienst_meldung(git_repo, AUFTRAG)
    assert "Klickt der Mensch die Adresse nur an, nenn sie im selben Satz einen Link; sie bleibt im Auftrag" in satz


# --- (2) Kit-BL-770: Was hier nicht stehen soll, verlangt kein Code --------------------------------------------------------

@pytest.mark.parametrize("satz, verlangt", [
    ("Darunter der Blindtext „Bald steht hier mehr.“ Die alten Abschnitte und „Wie ich backe“ stehen auf dieser Stufe\n"
     "  noch nicht.", ["Bald steht hier mehr."]),
    ("Der Abschnitt endet dort: Die alten Abschnitte stehen noch\n  nicht, und eine Überschrift „Wie ich backe“ gibt es "
     "auf dieser\n  Seite nicht.", []),
    ("Es gibt keine Überschrift „Wie ich backe“.", []),
    ("Es gibt keine Überschriften „Eins“, „Zwei“ und „Drei“, der Titel heißt „Vier“.", ["Vier"]),
    ("Die Abschnitte „Preise“, „Anfahrt“ und „Blog“ gibt es noch nicht.", []),
    ("Noch nicht auf der Seite: „Preise“, „Anfahrt“.", []),
    ("Der Abschnitt „Preise“ kommt in dieser Kaskade noch nicht dran.", []),
    ("Der Abschnitt „Preise“ kommt erst später, oben steht „Willkommen“.", ["Willkommen"]),
    ("Die Überschrift „Wie ich backe“ bleibt auf dieser Seite weg.", []),
    ("Dort steht nicht „Alte Seite“, sondern „Neue Seite“.", ["Neue Seite"])])
def test_was_nicht_da_sein_soll_wird_nicht_verlangt(satz, verlangt):
    assert [t for _, t in selbstpruefung.wortlaut(f"## Schnittstelle\n\n- {satz}\n")] == verlangt


@pytest.mark.parametrize("satz, verlangt", [
    ("Ist der Ort noch nicht eingetragen, steht dort „Ort fehlt“.", ["Ort fehlt"]),
    ("Dort steht „Ort fehlt“, solange der Ort noch nicht eingetragen ist.", ["Ort fehlt"]),
    ("Steht noch nichts in der Liste, zeigt sie „Noch keine Einträge“.", ["Noch keine Einträge"]),
    ("Der Knopf „Speichern“ ist noch nicht bedienbar, bis alles ausgefüllt ist.", ["Speichern"]),
    ("Dort steht nicht nur „Alte Seite“, sondern auch „Neue Seite“.", ["Alte Seite", "Neue Seite"]),
    ("Passt die Eingabe nicht, erscheint „Ungültig“.", ["Ungültig"]),
    ("„Ungültig“ erscheint, wenn die Eingabe nicht passt.", ["Ungültig"]),
    ("Bei keinem Treffer „Nichts gefunden“.", ["Nichts gefunden"]),
    ("Kein Eintrag: „Liste ist leer“.", ["Liste ist leer"]),
    ("Der Knopf „Löschen“ fragt nicht nach.", ["Löschen"]),
    ("Beim Start steht der Satz „Noch nicht gespeichert“ unten.", ["Noch nicht gespeichert"]),
    ("Sie zeigt „Offen“, z. B. am Montag, und „Geschlossen“.", ["Offen", "Geschlossen"])])
def test_eine_bedingung_verlangt_den_text_weiter(satz, verlangt):
    assert [t for _, t in selbstpruefung.wortlaut(f"## Schnittstelle\n\n- {satz}\n")] == verlangt


# --- (3) Kit-BL-771: Der Planer sieht das alte Projekt nicht ----------------------------------------------------------------

VERWEIS = ("## Schnittstelle\n\n1. **Start**: die Überschrift „Backstube Korn“, darunter der Text „Brot aus dem Ofen, jeden "
           "Morgen ab sechs Uhr.“ und\n   danach vier Zeilen „wer“, „was“, „womit“, wörtlich aus dem alten Projekt.\n"
           "2. **Rechtliches**: die Überschrift „Verantwortlich“ mit ihrem Text aus dem\n   alten Projekt.\n")
GENANNT = ("## Schnittstelle\n\n- Der Text „Brot aus dem Ofen, jeden Morgen ab sechs Uhr.“ aus dem alten Projekt.\n"
           "- Mit dem Text aus dem alten Projekt: „Wir backen selbst.“\n- Es kommt kein Text aus dem alten Projekt mit.\n"
           "- Der Balken steht wie im alten Projekt oben.\n")


def _alt(repo):
    seite = Path(repo) / kitpfade.LEGACY / "site" / "index.html"
    seite.parent.mkdir(parents=True)
    seite.write_text("<h1>Backstube Korn</h1>", encoding="utf-8")


def test_ein_verweis_auf_alten_text_wird_gefunden():
    assert planer.legacy_verweise(VERWEIS) == [
        "…vier Zeilen „wer“, „was“, „womit“, wörtlich aus dem alten Projekt",
        "…Überschrift „Verantwortlich“ mit ihrem Text aus dem alten Projekt"]
    assert planer.legacy_verweise(GENANNT) == []
    assert planer.legacy_verweise("## Lage\n\n- Die Texte aus dem alten Projekt bleiben.\n\n## Schnittstelle\n\n- x\n") == []


@pytest.mark.parametrize("satz", ["Die Texte aus `legacy/site/index.html` stehen untereinander.",
                                  "Der Inhalt wird aus dem alten Projekt übernommen.",
                                  "Impressum: unverändert wie auf der alten Seite."])
def test_auch_so_geschrieben(satz):
    assert planer.legacy_verweise(f"## Schnittstelle\n\n- {satz}\n"), satz


def test_ohne_legacy_keine_meldung(git_repo):
    _projekt(git_repo, VERWEIS)
    assert planer.legacy_meldung(git_repo, AUFTRAG) == ""
    assert planer.legacy_meldung(git_repo, "plans/fehlt/auftrag.md") == ""


def test_plan_und_stand_sagen_es_vor_dem_modell(git_repo, monkeypatch, capsys):
    _alt(git_repo)
    _projekt(git_repo, VERWEIS + "- Die Farben stehen in `legacy/site/index.html`.\n")

    def kein_modell(*_a, **_k):
        raise AssertionError("plan fragte das Modell")

    monkeypatch.setattr(planer, "lauf", kein_modell)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["plan", AUFTRAG]) == 7
    fehler = capsys.readouterr().err
    assert "Der Auftrag verweist auf Text im alten Projekt, statt ihn zu nennen: " in fehler
    assert "Du liest ihn mit werkbank.py legacy legacy/site/index.html und schreibst ihn wörtlich in „…“" in fehler
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "Der Auftrag verweist auf Text im alten Projekt" in aus, aus
    assert "Schritt 1: die Texte aus legacy/ wörtlich in den Auftrag, wie oben steht; committen, dann der Mensch" in aus


def test_mit_den_texten_faehrt_plan(git_repo, monkeypatch, capsys):
    _alt(git_repo)
    _projekt(git_repo, GENANNT)
    monkeypatch.setattr(planer, "lauf", lambda _w, auftrag: (0, "Plan geschrieben"))
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["plan", AUFTRAG]) == 0
    assert "alten Projekt, statt" not in _stand(git_repo, monkeypatch, capsys)
