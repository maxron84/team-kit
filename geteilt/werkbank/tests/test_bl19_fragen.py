"""Abnahme K12, Stufe 4 (BL-19): die Vorlage der Fragen-Datei und das Lesen der Antworten.

Im Kit (Skizze H, Welle S6) traegt die Vorlage vor Abschnitt 1 die Zeile „Kit-Meldungen dieser Kaskade:“, vorbelegt
mit „keine“, wenn keine Kit-Datei von team/.kit-stand abweicht."""
import abschluss

FRAGEN = """# Fragen zum Abschluss von Kaskade <N>

Die Antwort kommt unter die Zeile „Antwort:“. Leer heißt offen.

Kit-Meldungen dieser Kaskade: keine
Was diese Kaskade ans Kit gemeldet hat: gemeldet (Datei), abgelegt (Datei) oder keine.

## 1. Abnahme und Qualitäts-Gates

Auftrag: <Auftrag>

Je Punkt erfüllt oder nicht, mit Beleg; ohne Beleg ist es die Frage an den Menschen. Dazu die letzte volle Suite.

Antwort:

## 2. Bewertung des Bauwegs

War der Weg das richtige Werkzeug? Was kostete mehr als erwartet?

Antwort:

## 3. Closeout-Funde

Pflicht: Welche offenen Punkte hat dieser Lauf nebenbei eingelöst, und wer zitiert sie?

Antwort:

## 4. Release-Strategie

Antwort:

## 5. Offene operative Schritte

Antwort:

## 6. Für Menschen

Zehn Sätze ohne Fachkürzel: Frage, gebaut, Überraschung, Kosten, offen.

Antwort:
"""


def _beantwortet(antworten):
    teile = abschluss.fragen(10, "AUFTRAG").split("Antwort:\n")
    text = teile[0]
    for antwort, rest in zip(antworten, teile[1:]):
        text += "Antwort:\n" + (antwort + "\n" if antwort else "") + rest
    return text


def test_vorlage():
    assert abschluss.fragen(10, "AUFTRAG") == FRAGEN.replace("<N>", "10").replace("<Auftrag>", "AUFTRAG")


def test_vorlage_lokal_ohne_abschnitt_6():
    voll = abschluss.fragen(10, "AUFTRAG")
    lokal = abschluss.fragen(10, "AUFTRAG", lokal=True)
    assert lokal == voll[:voll.index("\n## 6. Für Menschen\n")]
    assert lokal.endswith("## 5. Offene operative Schritte\n\nAntwort:\n") and "## 6." not in lokal


def test_antworten_der_leeren_vorlage():
    assert abschluss.antworten(abschluss.fragen(10, "A")) == {n: "" for n in range(1, 7)}
    assert abschluss.antworten(abschluss.fragen(10, "A", lokal=True)) == {n: "" for n in range(1, 6)}


def test_antworten_lesen():
    text = _beantwortet(["A1", "Zeile eins\n\nZeile zwei", "", "  A4  ", "A5", "A6"])
    assert abschluss.antworten(text) == {1: "A1", 2: "Zeile eins\n\nZeile zwei", 3: "", 4: "A4", 5: "A5",
                                         6: "A6"}
    assert abschluss.antworten(text.replace("\n", "\r\n")) == abschluss.antworten(text)


def test_antwort_hinter_dem_doppelpunkt():
    """BL-670: Steht die Antwort in derselben Zeile, galt sie als offen, ohne dass jemand sagte, warum."""
    text = abschluss.fragen(10, "A", lokal=True)
    text = text.replace("Antwort:\n", "Antwort: Ja.\n", 1)              # dahinter
    text = text.replace("Antwort:\n", "Antwort:  \nUnd hier.\n", 1)    # ein Leerzeichen hinter dem Doppelpunkt
    text = text.replace("Antwort:\n", "Antwort: Eins.\nAntwort: zwei.\n", 1)
    assert abschluss.antworten(text) == {1: "Ja.", 2: "Und hier.", 3: "Eins.\nAntwort: zwei.", 4: "", 5: ""}


def test_abschnitt_ohne_antwort_zeile_ist_leer():
    assert abschluss.antworten("# T\n\n## 1. Eins\n\nnur Text\n\n## 2. Zwei\n\nAntwort:\nB\n") == {1: "", 2: "B"}
