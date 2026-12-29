"""Skizze H, Welle S116 (BL-743): Eine Umgebungsvariable heißt so, wie der Auftrag sie nennt.

DER ANLASS (2026-12-29)
    Das erste Projekt in Bash unter Windows. Im Auftrag stand „im Ordner aus der Umgebungsvariable `NOTIZ_DATEN`“, das
    Skript las S54_NOTIZ_DATEN: Zwei Sätze der Anfrage verlangen das Präfix des Projekts (Welle S11c, BL-405), und das
    Modell nahm sie wichtiger als den Auftrag. Kein Test war rot, denn der Testschreiber liest den Namen aus dem Code.
    Marv hatte dazu sogar einen Punkt und nannte es ohne Befund.

WAS HIER GEPRUEFT WIRD
    (1) Beide Sätze sagen, dass ein Name aus dem Auftrag gilt.
    (2) Steht im Text einer Stufe trotzdem das Präfix vor dem Namen, nimmt plan es weg und schreibt es ins Protokoll,
        in jeder Sprache; alles andere bleibt stehen.
"""
import pytest

import planer
import wege
import wissen

BASH = wege.SPRACHEN["bash"]
AUFTRAG = ("## Schnittstelle\n**Datei:** `src/notiz.sh`\n- Gespeichert wird in `notizen.txt` im Ordner aus der "
           "Umgebungsvariable `NOTIZ_DATEN`, sonst in `~/.notiz`.\n")
STUFE = '**Umsetzung:** x\n\n```bash\nNOTIZ_DATEN="${S54_NOTIZ_DATEN:-$HOME/.notiz}"\n```\n'


@pytest.fixture
def projekt(tmp_path):
    wurzel = tmp_path / "s54"
    wurzel.mkdir()
    return wurzel


def _gerichtet(wurzel, stufe, rumpf=AUFTRAG, sprache=BASH):
    a = {"plan": "plans/team-kaskade-1-x.md", "rumpf": rumpf, "sprache": sprache}
    text = planer._richten(a, wurzel, wurzel / "notizen", stufe, "stufe-1")
    logs = list((wurzel / "notizen").rglob("*.jsonl")) if (wurzel / "notizen").exists() else []
    return text, "".join(p.read_text(encoding="utf-8") for p in logs)


# --- (1) die Sätze der Anfrage --------------------------------------------------------------------------------------

def test_beide_saetze_lassen_den_namen_aus_dem_auftrag_gelten(projekt):
    satz = "nennt der Auftrag eine, heißt sie genau so."
    assert f"beginnt mit S54_, dem Präfix dieses Projekts; {satz}" in planer.vorgaben(BASH, projekt)["vorlage"]
    karten = [(k, wissen.lesen("bash", k)) for k in wissen.index("bash") if k.datei == "umgebung.md"]
    assert f"Die Umgebungsvariablen dieses Projekts beginnen mit S54_; {satz}" in wissen.abschnitt(karten, "bash", "S54_")


# --- (2) plan setzt den Namen zurück --------------------------------------------------------------------------------

@pytest.mark.parametrize("sprache, stufe, richtig", (
    ("bash", 'ORDNER="${S54_NOTIZ_DATEN:-$HOME/.notiz}"', 'ORDNER="${NOTIZ_DATEN:-$HOME/.notiz}"'),
    ("bash", 'NOTIZ_DATEN="${S54_NOTIZ_DATEN:-$HOME/.notiz}"', 'NOTIZ_DATEN="${NOTIZ_DATEN:-$HOME/.notiz}"'),
    ("bash", 'ORDNER="${WERKZEUG_NOTIZ_DATEN:-$HOME/.notiz}"', 'ORDNER="${NOTIZ_DATEN:-$HOME/.notiz}"'),
    ("python", 'os.environ.get("S54_NOTIZ_DATEN")', 'os.environ.get("NOTIZ_DATEN")'),
    ("pwsh", "$env:S54_NOTIZ_DATEN ?? $HOME", "$env:NOTIZ_DATEN ?? $HOME"),
    ("js", "process.env.S54_NOTIZ_DATEN", "process.env.NOTIZ_DATEN"),
    ("php", "getenv('S54_NOTIZ_DATEN')", "getenv('NOTIZ_DATEN')")))
def test_das_praefix_vor_dem_namen_aus_dem_auftrag_faellt_weg(projekt, sprache, stufe, richtig):
    text, protokoll = _gerichtet(projekt, stufe, sprache=wege.SPRACHEN[sprache])
    assert text == richtig
    assert "NOTIZ_DATEN zu NOTIZ_DATEN" in protokoll and "Kit-BL-743" in protokoll


@pytest.mark.parametrize("stufe, rumpf", (
    ('APT="${S54_APT:-apt}"', AUFTRAG),                                             # der Auftrag nennt sie nicht
    ('X="${S54_NOTIZ_DATEN_ALT:-x}"', AUFTRAG),                                     # ein längerer Name
    ('X="${MEINS54_NOTIZ_DATEN:-x}"', AUFTRAG),
    (STUFE, AUFTRAG.replace("`NOTIZ_DATEN`", "`S54_NOTIZ_DATEN`")),                 # der Auftrag nennt sie mit Präfix
    (STUFE, AUFTRAG.replace("`NOTIZ_DATEN`", "`NOTIZ_DATEN` und `S54_NOTIZ_DATEN`")),
    (STUFE, AUFTRAG.replace("`NOTIZ_DATEN`", "NOTIZ_DATEN"))))                       # ohne Backticks ist es kein Name
def test_alles_andere_bleibt_stehen(projekt, stufe, rumpf):
    assert _gerichtet(projekt, stufe, rumpf) == (stufe, "")
