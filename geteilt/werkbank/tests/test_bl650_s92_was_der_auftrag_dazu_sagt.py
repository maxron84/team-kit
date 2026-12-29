"""Kit-BL-650 (Welle S92): Was die Gegenprobe vom Auftrag zu lesen bekommt. Gliedert der Berater die Schnittstelle nach
Überschriften je Datei, bekam sie den Punkt davor statt der Punkte darunter, und den Satz zum Ganzen bekam sie nie. So
verwarf sie einen echten Fehler: Der Auftrag schreibe das Speichern an dieser Stelle nicht vor."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sweep  # noqa: E402
import zusagen  # noqa: E402

PLAN = "plans/team-kaskade-1-a.md"
SEITE, REGEL, SPEICHER = "src/oberflaeche/seite.dart", "src/logik/posten.dart", "src/daten/speicher.dart"
SATZ = "Der Mensch trägt Posten ein, und sie bleiben beim nächsten Starten erhalten."
KOPF = (f"# Kaskade 1 — A\n\n**Plan:** Kaskade 1 — A\n**Typ:** Bau\n**Auftrag:** {SATZ}\n**Vorbild:** keins\n\n---\n\n"
        "## Lage\n\nLeer.\n\n")
UEBERSCHRIFTEN = f"""## Schnittstelle

### `{REGEL}`

Klasse `Posten`:
- `text: String`

### `{SPEICHER}`

- `speichere(liste: List<Posten>): void`: schreibt sie auf das Gerät

### `{SEITE}`

Die Seite zeigt:

- Titel „Meine Liste“
- Knopf „Eintragen“
  - Bei leerer Eingabe „Bitte einen Text eingeben.“
- Wischen löscht

### Zum Schluss

- Alle Tests sind grün.

## Lage danach

- `{SEITE}` ändert sich noch einmal.
"""
FETT = f"""## Schnittstelle

**Logik** (`{REGEL}`):

- `class Posten`: Feld `text: String`

**Oberfläche** (`{SEITE}`):

- Titel „Meine Liste“
- Knopf „Eintragen“
"""
PUNKTE = f"""## Schnittstelle

- `{REGEL}`: die Klasse `Posten`.
- `{SEITE}`: die Seite mit dem Titel „Meine Liste“
  und dem Knopf „Eintragen“.

  Der Knopf steht unten.
- Am Ende der Kaskade läuft `python3 -m pytest -q tests` grün (Exit 0).
"""


@pytest.fixture
def lies(git_repo):
    def lesen(schnittstelle, dateien=(SEITE,), texte=(), kopf=KOPF):
        (git_repo / "plans").mkdir(exist_ok=True)
        (git_repo / PLAN).write_text(kopf + schnittstelle, encoding="utf-8")
        return zusagen._punkte(git_repo, PLAN, list(texte), list(dateien))
    lesen.wurzel = git_repo
    return lesen


def test_eine_ueberschrift_gilt_fuer_alles_darunter(lies):
    stueck, = lies(UEBERSCHRIFTEN)
    assert stueck == (f"### `{SEITE}`\nDie Seite zeigt:\n- Titel „Meine Liste“\n- Knopf „Eintragen“\n"
                      "  - Bei leerer Eingabe „Bitte einen Text eingeben.“\n- Wischen löscht")
    assert lies(UEBERSCHRIFTEN, (SPEICHER,)) == [
        f"### `{SPEICHER}`\n- `speichere(liste: List<Posten>): void`: schreibt sie auf das Gerät"]
    regel, seite = lies(UEBERSCHRIFTEN, (SEITE, REGEL))
    assert regel == f"### `{REGEL}`\nKlasse `Posten`:\n- `text: String`" and seite == stueck, "in ihrer Folge"


def test_eine_fette_zeile_mit_doppelpunkt_ebenso(lies):
    assert lies(FETT) == [f"**Oberfläche** (`{SEITE}`):\n- Titel „Meine Liste“\n- Knopf „Eintragen“"]


@pytest.mark.parametrize("kopf", [
    "### Seite ({})", "#### {}", "### Die Seite `{}` zeigt", "**Seite** ({}):", "{}:", "Die Seite `{}`:"])
def test_mit_und_ohne_backticks(lies, kopf):
    """So schrieb ihn der Berater in der zweiten Kaskade der Generalprobe: „### Eingabe (src/…/eingabe.dart)“."""
    text = (f"## Schnittstelle\n\n{kopf.format('src/a/' + SEITE)}\n\n- nicht das\n\n{kopf.format(SEITE)}\n\n"
            f"- Titel „Meine Liste“\n\n{kopf.format(REGEL)}\n\n- rechnet\n")
    assert lies(text) == [f"{kopf.format(SEITE)}\n- Titel „Meine Liste“"]


def test_je_datei_ein_punkt_wie_bisher(lies):
    """So schreiben ihn die Aufträge aller Felder bis heute."""
    stueck, = lies(PUNKTE)
    assert stueck.startswith(f"- `{SEITE}`: die Seite") and stueck.endswith("Der Knopf steht unten.")
    assert lies(PUNKTE, ("src/gibt_es_nicht.dart",)) == []


def test_ein_text_steht_mit_der_ueberschrift_da(lies):
    """Axel fragt nach einem Text aus einem Test: Erst mit seiner Überschrift sagt er, wo er gilt."""
    assert lies(UEBERSCHRIFTEN, (), ["Bitte einen Text eingeben."]) == [
        f"### `{SEITE}`\n- Knopf „Eintragen“\n  - Bei leerer Eingabe „Bitte einen Text eingeben.“"]
    assert lies(PUNKTE, (), ["Meine Liste"])[0].startswith(f"- `{SEITE}`")


ZAUN = f"""## Schnittstelle

- `{SEITE}`: schreibt, nach einer Leerzeile:

```text
oben

### `{REGEL}`

- kein Punkt
```

  und endet dort.
- `{REGEL}`: rechnet.
"""


def test_ein_zaun_gehoert_zu_seinem_punkt(lies):
    stueck, = lies(ZAUN)
    assert f"oben\n\n### `{REGEL}`\n\n- kein Punkt\n```" in stueck and stueck.endswith("und endet dort."), stueck
    assert lies(ZAUN, (REGEL,))[-1] == f"- `{REGEL}`: rechnet."


def test_ein_auftrag_mit_den_zeilenenden_von_windows(lies):
    vorher = lies(UEBERSCHRIFTEN)
    pfad = lies.wurzel / PLAN
    pfad.write_bytes(pfad.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert zusagen._punkte(lies.wurzel, PLAN, [], [SEITE]) == vorher and zusagen.im_ganzen(lies.wurzel, PLAN) == SATZ


def test_ein_satz_ueber_eine_andere_datei_ist_kein_kopf(lies):
    text = f"## Schnittstelle\n\n### `{SEITE}`\n\nDie Seite nutzt `{REGEL}`.\n\n- Titel „Meine Liste“\n"
    stueck, = lies(text)
    assert stueck.endswith("- Titel „Meine Liste“") and f"Die Seite nutzt `{REGEL}`." in stueck


def test_ein_langes_stueck_wird_gekuerzt(lies):
    lang = f"## Schnittstelle\n\n### `{SEITE}`\n\n" + "".join(f"- Punkt {i} {'x' * 90}\n" for i in range(60))
    stueck, = lies(lang)
    assert len(stueck) == 2 * zusagen.ZEICHEN_JE_PUNKT and stueck.startswith(f"### `{SEITE}`\n- Punkt 0 ")
    stueck, = lies(f"## Schnittstelle\n\n- `{SEITE}`: {'x' * 5000}\n")
    assert len(stueck) == zusagen.ZEICHEN_JE_PUNKT


@pytest.mark.parametrize("zeile, satz", [
    (f"**Auftrag:** {SATZ}", SATZ), (f"Auftrag: {SATZ}", SATZ), (f"**Auftrag:**   {SATZ}  ", SATZ),
    ("**Auftrag:**", ""), ("", "")])
def test_der_satz_zum_ganzen(lies, zeile, satz):
    kopf = f"# Kaskade 1\n\nPlan: Kaskade 1\n{zeile}\nVorbild: keins\n\n## Lage\n\nLeer.\n\n"
    lies(PUNKTE + "\nAuftrag: hier nicht\n", kopf=kopf)
    assert zusagen.im_ganzen(lies.wurzel, PLAN) == satz


def test_die_gegenprobe_bekommt_beides(lies):
    lies(UEBERSCHRIFTEN)
    code = "void zeige() {}\n"
    text = sweep.anfrage_gegenprobe(lies.wurzel, PLAN, "### zeige: vergisst alles", {SEITE: code})
    auftrag = text.split("=== WAS DER AUFTRAG DAZU SAGT ===\n")[1]
    assert auftrag.startswith(f"Im Ganzen: {SATZ}\n\n### `{SEITE}`\nDie Seite zeigt:\n") and "speichere" not in auftrag
    text = sweep.anfrage_gegenprobe(lies.wurzel, "plans/fehlt.md", "### zeige: vergisst alles", {SEITE: code})
    assert text == "", "ohne Auftrag, ohne Aufrufer und ohne Gerufenes sah die Rolle schon alles"
