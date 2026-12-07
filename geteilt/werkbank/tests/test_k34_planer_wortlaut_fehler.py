"""Abnahme K34, Stufe 2 (Entscheid des Owners): wortlaut_fehler nennt das fehlende Stück, dann die Zeichenkette der Vorlage,
die ihm am nächsten kommt (selbstpruefung.naechste), oder dass die Vorlage keine hat, und verlangt das Stück als eine
zusammenhängende Zeichenkette. Reine Textprüfung."""
import planer

AUF, ZU = chr(0x201E), chr(0x201C)
STUECK = "die Werkbank trägt ihn noch nicht (am Prüfstand ungemessen)"
GETEILT = ('def grund(k, g, getragen):\n'
           '    zusatz = " (plus 3)" if getragen else " noch nicht (am Prüfstand ungemessen)"\n'
           '    return f"Kenntnis {k} mal Gewicht {g}, die Werkbank trägt ihn" + zusatz\n')
ANFANG = f"Text aus der Schnittstelle fehlt Zeichen für Zeichen: {AUF}{STUECK}{ZU}. "
BITTE = "Schreib das Stück als eine zusammenhängende Zeichenkette, nicht aus Teilen zusammengesetzt."


def test_mit_der_naechsten_zeichenkette():
    naechste = f"Am nächsten kommt deine Zeichenkette {AUF}noch nicht (am Prüfstand ungemessen){ZU}. "
    assert planer.wortlaut_fehler(STUECK, GETEILT) == ANFANG + naechste + BITTE


def test_ohne_zeichenkette():
    assert planer.wortlaut_fehler(STUECK, "X = 1\n") == f"{ANFANG}Deine Vorlage hat keine Zeichenkette. {BITTE}"
    assert planer.wortlaut_fehler(STUECK, "def (:\n") == f"{ANFANG}Deine Vorlage hat keine Zeichenkette. {BITTE}"
