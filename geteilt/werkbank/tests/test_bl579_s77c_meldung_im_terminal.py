"""Skizze H, Welle S77c (Kit-BL-579): Nach einem Lauf, der hält, trägt der Hinweis an den Berater die Meldung des Kits.

DER ANLASS (2026-12-23)
    Nach Kaskade 2 in `Feld M` fuhr der Vermittler auf das A des Owners den Frank-Fix. Er endete mit Exit 3; im Terminal
    stand der Grund in einer Zeile („werkbank: frankfix: Fehler 1 (HM-3): Geänderte Datei: … ist keine vorhandene
    Testdatei …“). Der Hinweis an den Berater sagte nur Exit 3 und „Im Protokoll der Werkbank steht dazu nichts
    Neues“, denn die Startprüfung schreibt kein Protokoll. Der Berater las sechs Minuten lang den Code des Kits und
    fuhr den Befehl schließlich selbst noch einmal, um die Zeile zu sehen.

WAS HIER GEPRUEFT WIRD
    (1) meldung_im_terminal: die letzten Zeilen werkbank: …, sonst die letzten Zeilen; ohne Farben, nach dem letzten
        Wagenrücklauf, gekürzt von vorn.
    (2) StderrMitschnitt reicht jedes Stück unverändert weiter und behält nur das Ende.
    (3) Der Hinweis trägt die Meldung bei einem Halt, nicht im normalen Gang und nicht nach Strg+C; ohne sie wie vorher.
    (4) Ein Lauf wie im Feld: Die Zeile steht im Terminal wie vorher und im Hinweis; das Briefing sagt es.
"""
import io
import os
import sys
from pathlib import Path

import pytest

import consultant

WERKBANK = Path(__file__).resolve().parents[1]
KIT = WERKBANK.parents[1]
ZEILE = ("werkbank: frankfix: Fehler 1 (HM-3): Geänderte Datei: tests/test_hm3_gitter.py ist keine vorhandene "
         "Testdatei tests/test_*.py")


# --- (1) die Meldung ------------------------------------------------------------------------------------------------

def test_die_letzten_zeilen_des_kits():
    stderr = ("Traceback (most recent call last):\n  File \"x\"\nwerkbank: plan: eins\nnoch etwas\n"
              f"werkbank: plan: zwei\nwerkbank: plan: drei\n{ZEILE}\ndanach noch eine Zeile ohne das Kit\n\n")
    assert consultant.meldung_im_terminal(stderr) == f"werkbank: plan: zwei werkbank: plan: drei {ZEILE}"


def test_ohne_zeile_des_kits_das_ende_ohne_farben_und_fortschritt():
    stderr = "a\nb\n\x1b[31mFehler: rot\x1b[0m\nLaden 10 %\rLaden 100 %\n"
    assert consultant.meldung_im_terminal(stderr) == "b Fehler: rot Laden 100 %"
    assert consultant.meldung_im_terminal("") == "" and consultant.meldung_im_terminal("\n \n") == ""


def test_eine_lange_meldung_wird_von_vorn_gekuerzt():
    text = consultant.meldung_im_terminal("werkbank: x: " + "a" * 2000 + " ENDE\n")
    assert len(text) == consultant.MELDUNG_ZEICHEN + 1 and text.startswith("…") and text.endswith(" ENDE")


# --- (2) der Mitschnitt ---------------------------------------------------------------------------------------------

def test_der_mitschnitt_reicht_alles_weiter_und_behaelt_das_ende():
    lesen, schreiben = os.pipe()
    daten = b"x" * 5000 + "werkbank: ä\n".encode()
    os.write(schreiben, daten)
    os.close(schreiben)
    ziel = io.BytesIO()
    mit = consultant.StderrMitschnitt(ziel, grenze=100)
    with os.fdopen(lesen, "rb") as quelle:
        mit.lesen(quelle)
    assert ziel.getvalue() == daten and len(mit.rest) == 100 and mit.text().endswith("werkbank: ä\n")


def test_ein_kaputtes_terminal_haelt_den_mitschnitt_nicht_an():
    class Kaputt:
        def write(self, _):
            raise OSError("weg")

        def flush(self):
            pass

    lesen, schreiben = os.pipe()
    os.write(schreiben, b"werkbank: a\n")
    os.close(schreiben)
    mit = consultant.StderrMitschnitt(Kaputt())
    with os.fdopen(lesen, "rb") as quelle:
        mit.lesen(quelle)
    assert mit.text() == "werkbank: a\n"


# --- (3) der Hinweis ------------------------------------------------------------------------------------------------

LAGE = {"kaskade": 2, "plan": "p.md", "schritt": "Frank-Fix (Kit-BL-578): …", "zeile": "", "text": ""}


def test_der_hinweis_traegt_die_meldung_bei_einem_halt():
    auftrag = {"zeile": "x", "freigabe": "A", "kaskade": 2, "eingabe": (3, "A"), "art": "frankfix"}
    text = consultant.Fahrer.hinweis(auftrag, "bash x", 3, 30, False, [], LAGE, terminal=ZEILE)
    assert f"Die Meldung im Terminal (Kit-BL-579): „{ZEILE}“ Lies sie zuerst; den Code des Kits brauchst du dafür " \
           "nicht." in text, text
    assert text.index("Exit 3") < text.index("Die Meldung im Terminal") < text.index("Im Protokoll der Werkbank")
    for code, abgebrochen in ((0, False), (130, True)):
        anders = consultant.Fahrer.hinweis(auftrag, "bash x", code, 30, abgebrochen, [], LAGE, terminal=ZEILE)
        assert "Die Meldung im Terminal" not in anders, (code, anders)
    wie_vorher = consultant.Fahrer.hinweis(auftrag, "bash x", 3, 30, False, [], LAGE)
    assert "Die Meldung im Terminal" not in wie_vorher and wie_vorher == text.replace(
        f" Die Meldung im Terminal (Kit-BL-579): „{ZEILE}“ Lies sie zuerst; den Code des Kits brauchst du dafür "
        "nicht.", "")


# --- (4) ein Lauf wie im Feld ---------------------------------------------------------------------------------------

class _Halter:
    def frei(self):
        pass

    def wieder(self, frist_s=0):
        pass


@pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
def test_ein_lauf_wie_im_feld(tmp_path, capfd):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.lage = lambda: dict(LAGE)
    zeile = f'echo "Fehler 1 (HM-3) wird geprüft"; echo "{ZEILE}" >&2; exit 3; echo "Exit $?"'
    code = fahrer.ein_lauf(_Halter(), {"zeile": zeile, "freigabe": "A", "kaskade": 2, "eingabe": (3, "A"),
                                       "art": "frankfix"})
    assert code == 3
    hinweis = fahrer.hinweise_abholen()[0]
    assert f"Die Meldung im Terminal (Kit-BL-579): „{ZEILE}“" in hinweis, hinweis
    aus = capfd.readouterr()
    assert "Fehler 1 (HM-3) wird geprüft\n" in aus.out and "Exit 3\n" in aus.out, "im Terminal wie vorher"
    assert f"{ZEILE}\n" in aus.err, "stderr geht weiter ans Terminal"


@pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")
def test_ein_lauf_im_normalen_gang_ohne_meldung(tmp_path, capfd):
    fahrer = consultant.Fahrer(tmp_path)
    fahrer.lage = lambda: dict(LAGE)
    code = fahrer.ein_lauf(_Halter(), {"zeile": 'echo "werkbank: alles gut" >&2; echo "Exit $?"', "freigabe": "A",
                                       "kaskade": 2, "eingabe": (3, "A"), "art": "frankfix"})
    assert code == 0 and "Die Meldung im Terminal" not in fahrer.hinweise_abholen()[0]
    assert "werkbank: alles gut\n" in capfd.readouterr().err


def test_das_briefing_sagt_es():
    briefing = KIT / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Das Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("ist er ein Halt, suchst du die Ursache. Die Meldung aus dem Terminal steht dabei: Mit ihr suchst du, "
            "nicht im Code des Kits (Kit-BL-579).") in text
