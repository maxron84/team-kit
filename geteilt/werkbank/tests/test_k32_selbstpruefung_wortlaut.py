"""Abnahme K32, Stufe 4: selbstpruefung.wortlaut nimmt aus dem Abschnitt ## Schnittstelle jeden Text in
Anführungszeichen (Leerraum zu einem Leerzeichen) und jede Zeile eines Zauns text, zerlegt an den Platzhaltern;
Zäune beispiel, andere Abschnitte und kurze Stücke zählen nicht, jedes Stück einmal."""
import selbstpruefung

AUF, ZU = chr(0x201E), chr(0x201C)
Z = "`" * 3
RUMPF = (f"## Lage\n\nHier zählt {AUF}nicht das{ZU}.\n\n"
         "## Schnittstelle\n\n"
         f"Der Docstring {AUF}Interview zum Techstack: Fragen in einer\nDatei.{ZU} und {AUF}ab{ZU}.\n\n"
         "### Werte\n\n"
         f"{Z}text\n"
         "2. Zielplattform '<wort>' unbekannt, erlaubt: <Plattformen>\n"
         "Kenntnis <k> mal Gewicht <g>, die Werkbank trägt ihn (am Prüfstand ungemessen)\n"
         f"{Z}\n\n"
         f"{Z}beispiel\n1. Python: 12 Punkte\n{Z}\n\n"
         f"Danach {AUF}Antwort:{ZU} sechsmal.\n\n"
         "## Annahmen\n\n"
         f"{AUF}auch nicht{ZU}\n")


def test_texte_und_zeilen_der_schnittstelle():
    assert selbstpruefung.wortlaut(RUMPF) == [
        ("zitat", "Interview zum Techstack: Fragen in einer Datei."),
        ("zeile", "2. Zielplattform"), ("zeile", "unbekannt, erlaubt"), ("zeile", "Kenntnis"),
        ("zeile", "mal Gewicht"), ("zeile", "die Werkbank trägt ihn (am Prüfstand ungemessen)"),
        ("zitat", "Antwort:")]


def test_ohne_abschnitt_leer():
    assert selbstpruefung.wortlaut(f"## Lage\n\n{AUF}Text hier{ZU}\n") == []


def test_ueberschrift_mit_text_crlf_und_jedes_paar_einmal():
    rumpf = f"## Schnittstelle (Namen)\r\n\r\n{AUF}Fragen offen{ZU} und {AUF}Fragen offen{ZU}\r\n"
    assert selbstpruefung.wortlaut(rumpf) == [("zitat", "Fragen offen")]
