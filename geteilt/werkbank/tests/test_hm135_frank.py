import sweep


def test_ort_namen_nimmt_nur_name_aus_modul_name():
    fund = {
        "Reproschritte": ["1. Aufruf `sweep.doppel(text, fund, eigene)`"],
        "Erwartung": [
            "Zusicherung \"block nennt im Ort die Funktionen, die der Fund in Backticks nennt (ort_namen)\": "
            "Der Fund bezeichnet `doppel` via `modul.name`; nur `doppel` ist die genannte Funktion."
        ],
        "Realität": ["`ort_namen` extrahiert alle Wörter aus dem Backtick-Ausdruck."],
        "Schweregrad": "mittel",
    }
    inhalte = {"src/sweep.py": "def sweep(): pass\n\ndef doppel(): pass\n"}
    namen = sweep.ort_namen(fund, inhalte)
    assert namen == ["doppel"]
