"""Abnahme K34, Stufe 1 (Entscheid des Owners): selbstpruefung.naechste liefert die Zeichenkette aus dem Code einer Vorlage,
die einem Stück am nächsten kommt (nach _aehnlich, Leerraum zu einem Leerzeichen, bei Gleichstand die erste); eine
lange nur als Ausschnitt mit NAECHSTE_ZEICHEN Zeichen um den gemeinsamen Teil; ohne Zeichenkette None. Reine
Textprüfung."""
import selbstpruefung

STUECK = "die Werkbank trägt ihn noch nicht (am Prüfstand ungemessen)"
GETEILT = ('def grund(k, g, getragen):\n'
           '    """Der Grund."""\n'
           '    zusatz = " (plus 3)" if getragen else " noch nicht (am Prüfstand ungemessen)"\n'
           '    return f"Kenntnis {k} mal Gewicht {g}, die Werkbank trägt ihn" + zusatz\n')
TREFFER = "am prüfstand ungemessen"


def test_die_naechste_zeichenkette_aus_teilen():
    assert selbstpruefung.naechste(STUECK, GETEILT) == "noch nicht (am Prüfstand ungemessen)"


def test_leerraum_eingerueckt_und_gleichstand():
    code = '    A = """Fragen in einer\n       Datei."""\n    B = "Fragen"\n'
    assert selbstpruefung.naechste("Fragen in einer Datei!", code) == "Fragen in einer Datei."
    assert selbstpruefung.naechste("Werkbank Z", 'A = "Werkbank X"\nB = "Werkbank Y"\n') == "Werkbank X"


def test_lange_zeichenkette_nur_als_ausschnitt():
    n = selbstpruefung.NAECHSTE_ZEICHEN
    mitte = "x" * 300 + TREFFER + "y" * 300
    aus = selbstpruefung.naechste("am Prüfstand ungemessen", f'X = "{mitte}"\n')
    assert len(aus) == n and TREFFER in aus and aus in mitte
    vorn, hinten = TREFFER + "y" * 400, "y" * 400 + TREFFER
    assert selbstpruefung.naechste("am Prüfstand ungemessen", f'X = "{vorn}"\n') == vorn[:n]
    assert selbstpruefung.naechste("am Prüfstand ungemessen", f'X = "{hinten}"\n') == hinten[-n:]
    genau = "z" * (n - len(TREFFER)) + TREFFER
    assert selbstpruefung.naechste("am Prüfstand ungemessen", f'X = "{genau}"\n') == genau


def test_ohne_zeichenkette_none():
    assert selbstpruefung.naechste("abc", "X = 1\n") is None
    assert selbstpruefung.naechste("abc", "def (:\n") is None
