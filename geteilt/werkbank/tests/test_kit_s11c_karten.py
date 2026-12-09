"""Skizze H, Welle S11c (BL-405, BL-406): Karten, die das Modell nicht abschreibt, und die Karte zum Titel der Stufe.

DER ANLASS (2026-12-09)
    Im zweiten Plan in Bash in `Feld J` hießen alle Umgebungsvariablen des Produkts WERKZEUG_… wie in den Karten und
    in der Vorgabe. Die Zeile für sudo trug ein Label (`sudo: sudo apt update && …`) und war so nicht kopierfertig. Die
    Karte „Befehle zum Kopieren“ kam in keiner Stufe mit, auch nicht in Stufe 4 „sudo-Befehl zum Kopieren“: Karten mit
    vielen breiten Stichworten sammelten mehr Punkte. Der Owner, wörtlich: „Kit verbessern, neu planen
    (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) wissen.praefix aus dem Namen des Projektordners; abschnitt mit dem Präfix des Projekts.
    (2) Die Vorgaben von plan mit wurzel und die Anfrage nach der Vorlage tragen das Präfix des Projekts, nicht
        WERKZEUG_; ohne wurzel bleiben die Vorgaben, wie sie waren. Der Testschreiber bekommt die Karten mit dem Präfix.
    (3) wissen.auswahl mit titel: Karten mit Stichworten im Titel der Stufe zuerst. Die Stufe 4 aus `Feld J` bekommt
        „Befehle zum Kopieren“ als erste Karte, ohne titel gar nicht; die Annahmen des Plans nennen sie.
    (4) Die Karten: „Befehle zum Kopieren“ verbietet ein Label vor dem Befehl; „Umgebung und Attrappen“ nennt das
        Präfix; „Tests mit pytest“ nimmt die Namen aus dem Skript; beide Indizes erklären WERKZEUG_.
"""
import abnahmetest
import planer
import wege
import wissen

BASH = wege.SPRACHEN["bash"]
S = chr(0x2014)

# Auftrag und Stufe 4 wie im zweiten Plan von Kaskade 1 in `Feld J`, ohne den Namen des Projekts
AUFTRAG = ("**Auftrag:** zeigt den Systemstand der Debian-Maschine: Version, wartende Updates, Version der Werkzeuge "
           "bash und apt; was sudo braucht, führt es nicht aus, sondern gibt den Befehl als zum Kopieren fertige Zeile "
           "aus.\n\n## Schnittstelle\n\n"
           "- src/status.sh (neu): liest die Fakten und schreibt sie auf stdout, je Fakt eine Zeile mit stabilem Label "
           "am Zeilenanfang: die Debian-Version, die wartenden Updates (apt, ohne sudo), die Versionen der Werkzeuge "
           "bash und apt.\n"
           "- Was sudo braucht, führt src/status.sh nicht aus: es gibt den Befehl als zum Kopieren fertige Zeile auf "
           "stdout aus.\n"
           "- Die Quellen der Fakten (Dateipfade und der apt-Aufruf) sind über Umgebungsvariablen überschreibbar, "
           "damit die Tests Attrappen setzen können.\n"
           "- status endet mit Exit 0; zeigt das System keine Debian-Version, endet es mit Meldung auf stderr und "
           "Exit 1.\n")
STUFE4 = {"nr": 4, "titel": "Status: sudo-Befehl zum Kopieren", "datei": "src/status.sh", "neu": False,
          "funktionen": ["sudo_befehl_zum_kopieren", "start"],
          "inhalt": "Fügt in src/status.sh die Funktion sudo_befehl_zum_kopieren hinter werkzeug_versionen ein; sie "
                    "schreibt die zum Kopieren fertige Zeile für das Upgrade auf stdout. Der Startblock ruft sie als "
                    "letzte Ausgabezeile auf, bevor das Skript mit Exit 0 endet."}


# --- (1) das Präfix -------------------------------------------------------------------------------------------------

def test_das_praefix_kommt_aus_dem_namen_des_projektordners(tmp_path):
    for name, praefix in (("haus-assistent", "HAUS_ASSISTENT_"), ("Kassenbuch Müller", "KASSENBUCH_MUELLER_"),
                          ("2048-spiel", "_2048_SPIEL_"), ("werkzeug", "WERKZEUG_"), ("---", wissen.BEISPIEL_PRAEFIX)):
        (tmp_path / name).mkdir()
        assert wissen.praefix(tmp_path / name) == praefix, name


def test_der_abschnitt_traegt_das_praefix_des_projekts():
    karten = [(k, wissen.lesen("bash", k)) for k in wissen.index("bash") if k.datei == "umgebung.md"]
    ohne, mit = wissen.abschnitt(karten, "bash"), wissen.abschnitt(karten, "bash", "HAUS_ASSISTENT_")
    assert "WERKZEUG_APT" in ohne and "HAUS_ASSISTENT_" not in ohne
    assert "WERKZEUG_" not in mit and 'APT="${HAUS_ASSISTENT_APT:-apt}"' in mit
    assert "Die Umgebungsvariablen dieses Projekts beginnen mit HAUS_ASSISTENT_.\n" in mit
    assert wissen.abschnitt(karten, "bash", wissen.BEISPIEL_PRAEFIX) == ohne


# --- (2) plan und der Testschreiber ---------------------------------------------------------------------------------

def test_die_vorgaben_mit_wurzel_tragen_das_praefix_ohne_wurzel_wie_bisher(tmp_path):
    wurzel = tmp_path / "haus-assistent"
    wurzel.mkdir()
    vorlage = planer.vorgaben(BASH, wurzel)["vorlage"]
    assert 'APT="${HAUS_ASSISTENT_APT:-apt}"' in vorlage and "WERKZEUG_" not in vorlage
    assert "beginnt mit HAUS_ASSISTENT_, dem Präfix dieses Projekts." in vorlage
    assert planer.vorgaben(BASH)["vorlage"] is planer.VORLAGE_BASH and "WERKZEUG_APT" in planer.VORLAGE_BASH
    assert planer.vorgaben(planer.PY, wurzel) == planer.vorgaben(planer.PY), "In Python steht kein Präfix."


def test_die_anfrage_nach_der_vorlage_nennt_nur_das_praefix_des_projekts(tmp_path):
    wurzel = tmp_path / "haus-assistent"
    wurzel.mkdir()
    a = {"text": AUFTRAG, "dateien": [], "sprache": BASH}
    text = planer.anfrage_vorlage(a, wurzel, [STUFE4], [], STUFE4)
    assert "WERKZEUG_" not in text and "HAUS_ASSISTENT_" in text
    assert "Die Umgebungsvariablen dieses Projekts beginnen mit HAUS_ASSISTENT_.\n" in text


def test_der_testschreiber_bekommt_die_karten_mit_dem_praefix(tmp_path):
    wurzel = tmp_path / "haus-assistent"
    wurzel.mkdir()
    (wurzel / "werkbank.toml").write_text('[techstack]\nstack = "bash"\n', encoding="utf-8")
    zusatz = abnahmetest._wissen(wurzel, "Ein Test mit einer Attrappe für apt unter tmp_path.")
    assert "--- wissen/bash/tests.md ---" in zusatz
    assert '"HAUS_ASSISTENT_APT": str(apt)' in zusatz and "WERKZEUG_" not in zusatz


# --- (3) die Karte zum Titel der Stufe ------------------------------------------------------------------------------

def test_die_karte_zum_titel_kommt_zuerst():
    stufe = planer.schnitt_text([STUFE4])
    ohne = [k.datei for k, _ in wissen.auswahl("bash", AUFTRAG, stufe)]
    mit = [k.datei for k, _ in wissen.auswahl("bash", AUFTRAG, stufe, titel=STUFE4["titel"])]
    assert "kopieren.md" not in ohne, ohne
    assert mit[0] == "kopieren.md", mit


def test_ohne_treffer_im_titel_zaehlen_die_punkte_wie_bisher():
    stufe = planer.schnitt_text([STUFE4])
    assert wissen.auswahl("bash", AUFTRAG, stufe, titel="Nichts davon") == wissen.auswahl("bash", AUFTRAG, stufe)


def test_die_annahmen_nennen_die_karte_zum_titel():
    a = {"text": AUFTRAG, "sprache": BASH}
    assert planer._wissen_annahme(a, [STUFE4]).startswith(
        "- Wissen in der Anfrage nach der Vorlage (werkbank.py wissen bash <thema>): Stufe 4: kopieren, ")


# --- (4) die Karten -------------------------------------------------------------------------------------------------

def test_die_karten_sagen_es():
    kopieren = wissen.lesen("bash", next(k for k in wissen.index("bash") if k.datei == "kopieren.md"))
    assert "kein Label, kein `$ ` und kein anderer Text davor" in kopieren
    assert "`sudo: sudo apt-get upgrade`: Das Label landet beim Einfügen in der Shell" in kopieren
    umgebung = wissen.lesen("bash", next(k for k in wissen.index("bash") if k.datei == "umgebung.md"))
    assert "Der Name beginnt mit dem Präfix des Projekts, hier `WERKZEUG_`" in umgebung
    tests = wissen.lesen("bash", next(k for k in wissen.index("bash") if k.datei == "tests.md"))
    assert "(ihren Namen von dort, nie aus diesem Beispiel)" in " ".join(tests.split())
    for sprache in ("bash", "python"):
        text = (wissen.ORDNER / sprache / wissen.INDEX).read_text(encoding="utf-8")
        assert "zuerst die mit Stichworten im Titel der Stufe" in text
        satz = "`WERKZEUG_` steht in den Karten für das Präfix der Umgebungsvariablen"
        assert " ".join(text.split()).count(satz) == 1
