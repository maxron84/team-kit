"""BL-456 (Skizze H, Welle S31): Eine Naht mit dem Ordner davor steht ohne ihn da.

WAS DAS FELD ZEIGTE (2026-12-13, Kaskade 3 in `Feld K`)
    Nach dem Update auf S29 lief plan neu. Das Modell schrieb die Naht des Fokus dreimal als
    naht: src/<datei>.sh.<funktion>: …, der Leser verlangt <modul>.<funktion>, und plan endete nach drei Versuchen
    mit Exit 6 („Fokus nach 3 Versuchen nicht in Form“). Der Berater ergänzte daraufhin den Auftrag um die Form der
    Naht; der zweite Lauf ging durch. Die Endung nimmt der Leser seit S14a hin, den Ordner jetzt auch.

GEPRÜFT
    fokus_lesen mit dem Schnitt: der Ordner einer Datei aus dem Schnitt fällt weg, mit und ohne Endung, auch für ein
    Skript in einem Unterordner; ein anderer Ordner bleibt und ist weiter nicht in Form.
"""
import pytest

import planer

Z = "`" * 3
SCHNITT = [{"nr": 1, "titel": "Prompt", "datei": "src/assistent.sh", "neu": False, "funktionen": ["frage_bauen"],
            "inhalt": "p."},
           {"nr": 2, "titel": "Hilfe", "datei": "src/werkzeug/hilfe.py", "neu": True, "funktionen": [], "inhalt": "h."}]


def _fokus(*zeilen):
    return f"{Z}fokus\n" + "\n".join(zeilen) + f"\n{Z}\n"


def test_der_ordner_einer_datei_aus_dem_schnitt_faellt_weg():
    zeilen = planer.fokus_lesen(_fokus(
        "naht: src/assistent.sh.frage_bauen: Sie baut das Chat-JSON.",
        "naht: src/assistent.frage_bauen: Sie führt nichts aus.",
        "naht: src/werkzeug/hilfe.py.zeige: Sie zeigt die Hilfe.",
        "bewusst: src/assistent.sh bleibt ein Skript.",
        "marv: leere Eingabe"), SCHNITT)
    assert zeilen == ["naht: assistent.frage_bauen: Sie baut das Chat-JSON.",
                      "naht: assistent.frage_bauen: Sie führt nichts aus.",
                      "naht: hilfe.zeige: Sie zeigt die Hilfe.",
                      "bewusst: src/assistent.sh bleibt ein Skript.",
                      "marv: leere Eingabe"]


def test_ein_anderer_ordner_bleibt_und_ist_nicht_in_form():
    with pytest.raises(planer.NichtInForm, match="naht lib/assistent.sh.frage_bauen: Sie baut"):
        planer.fokus_lesen(_fokus("naht: lib/assistent.sh.frage_bauen: Sie baut das Chat-JSON."), SCHNITT)
