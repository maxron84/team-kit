"""Abnahme K25, Stufe 8 (BL-34): Die Zusammenfassung nach Exit 7 nennt das Ergebnis im Klartext, die erste Zeile des
Grunds und den Bericht; Exit 6 bleibt, wie er war. Lauf als Attrappe."""
from types import SimpleNamespace

import bau

LAUF = SimpleNamespace(versuche=[], laden_s=None, committet=lambda: False, entfernt=False)
AUFTRAG = SimpleNamespace(stufe=3)
GRUND = "Versuch 3, Teil 1 von 2 (f): Antwort unbrauchbar: leere Antwort\nBericht: x.md"


def test_exit_7_im_klartext():
    zeilen = bau._zusammenfassung(LAUF, AUFTRAG, bau.EXIT_ZU_LANG, GRUND, "notizen/bau/x.md")
    assert zeilen[1] == ("Ergebnis: nicht gebaut, die Antwort passt auch in Teilen nicht; an dich übergeben, Baum "
                         "zurückgesetzt")
    assert zeilen[2] == "Grund: Versuch 3, Teil 1 von 2 (f): Antwort unbrauchbar: leere Antwort"
    assert zeilen[-1] == "Weiter: Bericht lesen: notizen/bau/x.md"


def test_exit_6_wie_bisher():
    zeilen = bau._zusammenfassung(LAUF, AUFTRAG, bau.EXIT_UEBERGABE, GRUND, None)
    assert zeilen[1] == "Ergebnis: nicht gebaut, an dich übergeben; Baum zurückgesetzt"
    assert zeilen[-1] == "Weiter: den Grund oben lesen"
