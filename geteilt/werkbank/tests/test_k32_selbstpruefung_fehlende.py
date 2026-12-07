"""Abnahme K32, Stufe 5: selbstpruefung.fehlende meldet jedes Stück, das in keiner Zeichenkette der Vorlagen steht
(Teile einer f-Zeichenkette und Docstrings zählen mit), mit der Stufe des ähnlichsten Texts; ein zitat vergleicht
mit Leerraum zu einem Leerzeichen, eine zeile Zeichen für Zeichen."""
import selbstpruefung

EINS = 'def f():\n    """Kenntnis mal Gewicht."""\n    return "a"\n'
ZWEI = ('def g(k, g):\n    return (f"Kenntnis {k} mal Gewicht {g}, die Werkbank trägt ihn noch nicht (am prüfstand "\n'
        '            "ungemessen)")\n')
DREI = '    def h():\n        """Fragen in einer\n        Datei."""\n'


def test_was_dasteht_fehlt_nicht():
    stuecke = [("zeile", "Kenntnis"), ("zeile", "mal Gewicht"), ("zitat", "Fragen in einer Datei.")]
    assert selbstpruefung.fehlende(stuecke, [EINS, ZWEI, DREI]) == []


def test_klein_statt_gross_geht_an_die_aehnlichste_stufe():
    stueck = "die Werkbank trägt ihn noch nicht (am Prüfstand ungemessen)"
    assert selbstpruefung.fehlende([("zeile", stueck)], [EINS, ZWEI, DREI]) == [("zeile", stueck, 1)]


def test_zitat_mit_leerraum_zeile_ohne():
    assert selbstpruefung.fehlende([("zitat", "Fragen in einer Datei.")], [DREI]) == []
    assert selbstpruefung.fehlende([("zeile", "Fragen in einer Datei.")], [DREI]) == [
        ("zeile", "Fragen in einer Datei.", 0)]


def test_kein_python_hat_keine_zeichenkette():
    assert selbstpruefung.fehlende([("zitat", "abc")], ["def (:\n", 'X = "abc"\n']) == []
    assert selbstpruefung.fehlende([("zitat", "abc")], ["def (:\n"]) == [("zitat", "abc", 0)]
