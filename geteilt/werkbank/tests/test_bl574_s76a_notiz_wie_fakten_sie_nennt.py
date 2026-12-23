"""Skizze H, Welle S76a (Kit-BL-574): Der Frank-Fix findet eine Notiz auch so, wie fakten sie nennt.

DER ANLASS (2026-12-23)
    Im ersten Frank-Fix in `Feld M` (das erste Projekt in JavaScript) schrieb der Berater nach dem Briefing in
    <Plan-Ordner>/frankfix.md die Zeile „Aus: marv/team-kaskade-1-verifikation-punkt-1.md“, mit dem Pfad, wie fakten
    ihn unter „Was offen ist“ nennt (ab dem Notizordner). frankfix suchte ihn ab der Wurzel und endete vor dem Lauf mit
    Exit 3: „die Notiz marv/… fehlt“; sie lag unter notizen/marv/. Der Berater las danach Minuten lang im Code des
    Kits. Der Owner: „K1 ist durch, ein Frankfix läuft, ich glaube momentan auf Fehler …“
    Dazu setzte der Berater den Block wie im Briefing in einen Zaun (```text); der schließende Zaun gehörte zum Block
    und wäre so in den Fund im Beutebuch gekommen.

WAS HIER GEPRUEFT WIRD
    (1) Eine Notiz gilt ab der Wurzel (wie stand sie nennt) und ab dem Notizordner (wie fakten sie nennt); absolut,
        wie sie ist. Fehlt sie an beiden Stellen, nennt die Meldung beide.
    (2) frankfix --verwerfen und --geprueft nehmen beide Formen; die Marke kommt in die Notiz.
    (3) Ein Frank-Fix aus einer Notiz in der Form von fakten läuft bis zum Ende, die Notiz trägt Frank-Fix:.
    (4) Ein Zaun (```) beendet einen Block und gehört nicht dazu; die Datei aus dem Feld geht durch die Startprüfung.
"""
from datetime import date

import pytest

import frank
import frankfix
from test_bl536_s58_das_diagramm import _schreibe
from test_bl552_s64_spontane_frank_fixes import _frankfix, attrappen, projekt  # noqa: F401 (Fixtures)

MARV = ("# Vermutung Marv lokal: Punkt 1 aus plans/team-kaskade-1-verifikation.md\n\n"
        "Grund: kein roter Test (Code 6): HM-1: kein Test geschrieben\n\n## Punkt\n\ngitter: das leere Gitter\n\n"
        "## Antwort\n\n### HM-1 — Fehlende Obergrenzenprüfung bei reihen und spalten\n- **Angreifer**: Marv (lokal)\n"
        "- **Schweregrad**: mittel\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: 1. `leeresGitter(999999999, 999999999)` aufrufen\n"
        '- **Erwartung**: Zusicherung "ungültige Größe wirft RangeError": Die Funktion prüft die Größe vor dem '
        "Belegen und wirft einen RangeError\n"
        "- **Realität**: Node stirbt mit FATAL ERROR: … JavaScript heap out of memory\n"
        "- **Ort des Fixes**: `src/liga.py`\n")
NAME = "team-kaskade-1-verifikation-punkt-1.md"
# Die Datei des Frank-Fixes, wie der Berater sie in `Feld M` schrieb (nur der Ort des Fixes passt zum Testprojekt).
FELD = ("# Frank-Fix\n\n## Fehlende Obergrenzenprüfung bei reihen und spalten\n\n"
        f"Aus: marv/{NAME}\n\n```text\n"
        "### leeresGitter läuft bei riesiger Größe in OOM statt RangeError\n- **Schweregrad**: mittel\n"
        "- **Reproschritte**:\n  1. `leeresGitter(999999999, 999999999)` aufrufen\n"
        '- **Erwartung**: Zusicherung "ungültige Größe wirft RangeError": Die Funktion prüft die Größe vor dem '
        "Belegen und wirft einen RangeError, statt das Feld zu belegen.\n"
        '- **Realität**: Das Feld wird belegt, Node stirbt mit "FATAL ERROR: invalid table size Allocation failed - '
        'JavaScript heap out of memory" (Exit 134), statt einen RangeError zu werfen.\n'
        "- **Ort des Fixes**: `src/liga.py`\n```\n")


@pytest.fixture
def notizen_im_projekt(projekt, monkeypatch):  # noqa: F811
    """Der Notizordner wie im Feld: notizen/ unter der Wurzel, mit Marvs Vermutung."""
    monkeypatch.setenv("WERKBANK_NOTIZEN", "notizen")
    _schreibe(projekt, f"notizen/marv/{NAME}", MARV)
    return projekt / "notizen" / "marv" / NAME


# --- (1) beide Formen -----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("form", [f"marv/{NAME}", f"notizen/marv/{NAME}"])
def test_die_notiz_ab_dem_notizordner_und_ab_der_wurzel(projekt, notizen_im_projekt, form):  # noqa: F811
    assert frankfix.notiz_pfad(projekt, form) == notizen_im_projekt
    block, rolle = frankfix.quelle(projekt, {"art": "notiz", "notiz": form})
    assert rolle == "marv" and block.startswith("### HM-1 — Fehlende Obergrenzenprüfung"), block


def test_absolut_wie_sie_ist(projekt, notizen_im_projekt):  # noqa: F811
    assert frankfix.notiz_pfad(projekt, str(notizen_im_projekt)) == notizen_im_projekt
    assert frankfix.notiz_pfad(projekt, str(notizen_im_projekt.with_name("fehlt.md"))) is None


def test_ein_notizordner_ausserhalb_des_projekts(projekt, monkeypatch, tmp_path):  # noqa: F811
    ordner = tmp_path / "anderswo"
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(ordner))
    _schreibe(ordner, f"marv/{NAME}", MARV)
    assert frankfix.notiz_pfad(projekt, f"marv/{NAME}") == ordner / "marv" / NAME


def test_fehlt_sie_an_beiden_stellen_nennt_die_meldung_beide(projekt, notizen_im_projekt):  # noqa: F811
    with pytest.raises(frankfix.FrankfixFalsch, match=r"die Notiz marv/fehlt\.md fehlt: weder ab der Wurzel noch "
                                                      r"unter notizen/"):
        frankfix.quelle(projekt, {"art": "notiz", "notiz": "marv/fehlt.md"})


# --- (2) --verwerfen und --geprueft ---------------------------------------------------------------------------------

@pytest.mark.parametrize("schalter, marke", [("--verwerfen", frankfix.VERWORFEN), ("--geprueft", frankfix.GEPRUEFT)])
def test_verwerfen_und_geprueft_nehmen_die_form_von_fakten(projekt, notizen_im_projekt, schalter, marke):  # noqa: F811
    assert frankfix.main([schalter, f"marv/{NAME}"], projekt) == 0
    assert f"\n{marke} {date.today().isoformat()} — " in notizen_im_projekt.read_text(encoding="utf-8")


def test_verwerfen_einer_notiz_die_fehlt(projekt, notizen_im_projekt, capsys):  # noqa: F811
    assert frankfix.main(["--verwerfen", "marv/fehlt.md"], projekt) == frankfix.EXIT_FALSCH
    assert "weder ab der Wurzel noch unter notizen/" in capsys.readouterr().err


# --- (3) der Frank-Fix bis zum Ende ---------------------------------------------------------------------------------

def test_der_frank_fix_aus_einer_notiz_in_der_form_von_fakten(projekt, notizen_im_projekt, attrappen):  # noqa: F811
    _frankfix(projekt, f"# Frank-Fix\n\nAus: marv/{NAME}\n")
    assert frankfix.main([], projekt) == 0
    block = frank.fund((projekt / "plans" / "beutebuch.md").read_text(encoding="utf-8"), "HM-8")["block"]
    assert "- **Angreifer**: Marv (lokal, Frank-Fix)" in block and f"aus marv/{NAME}" in block
    assert notizen_im_projekt.read_text(encoding="utf-8").endswith(
        f"\nFrank-Fix: {date.today().isoformat()} — HM-8, erledigt (Frank-Fix, abc1234)\n")


# --- (4) der Zaun ---------------------------------------------------------------------------------------------------

def test_ein_zaun_beendet_den_block_und_gehoert_nicht_dazu():
    eintrag = frankfix.eintraege(FELD)[0]
    assert eintrag["art"] == "notiz" and eintrag["notiz"] == f"marv/{NAME}"
    assert eintrag["block"].startswith("### leeresGitter läuft bei riesiger Größe")
    assert eintrag["block"].endswith("- **Ort des Fixes**: `src/liga.py`") and "```" not in eintrag["text"]


def test_die_datei_aus_dem_feld_geht_durch_die_startpruefung(projekt, notizen_im_projekt, attrappen):  # noqa: F811
    _frankfix(projekt, FELD)
    assert frankfix.main([], projekt) == 0
    buch = (projekt / "plans" / "beutebuch.md").read_text(encoding="utf-8")
    assert "### HM-8 — leeresGitter läuft bei riesiger Größe in OOM statt RangeError\n" in buch, buch
    assert "```" not in buch and "Exit 134), statt einen RangeError zu werfen." in frank.fund(buch, "HM-8")["block"]
    assert not (projekt / frankfix.pfad()).exists()
