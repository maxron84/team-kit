"""Abnahme K14, Stufe 1 (BL-10): Grenzen aus dem 32K-Fenster, Prosa-Einheiten eines Markdown-Texts
und sein Maß (Token, Wörter, Sätze, Wörter je Satz)."""
import bauauftrag
import textmass


def test_grenzen():
    assert textmass.GRENZE_DATEI == 8192  # ein Viertel des 32K-Fensters (K14), fest seit K19
    assert textmass.GRENZE_KURZ == 4096
    assert textmass.SATZ_WOERTER == 20


def test_absaetze_werden_verbunden():
    assert textmass.einheiten("Erste Zeile\nzweite Zeile.\n\nNeuer Absatz.") == [
        "Erste Zeile zweite Zeile.", "Neuer Absatz."]


def test_listen_je_punkt():
    text = "- eins\n  weiter\n- zwei\n1. drei\n2) vier\n* fünf\n+ sechs"
    assert textmass.einheiten(text) == ["eins weiter", "zwei", "drei", "vier", "fünf", "sechs"]


def test_ueberschrift_und_zaun_zaehlen_nicht():
    text = "# Titel\nText eins.\n```python\nx = 1. y\n```\nText zwei."
    assert textmass.einheiten(text) == ["Text eins.", "Text zwei."]


def test_zaun_ohne_info():
    assert textmass.einheiten("A.\n```\ncode zeile.\n```\nB.") == ["A.", "B."]


def test_tabelle_und_zitat():
    text = "| Kopf | Wert |\n|---|---:|\n| a | b. |\n\n> Zitat eins\n> weiter.\n>\n> Zwei."
    assert textmass.einheiten(text) == ["Kopf Wert", "a b.", "Zitat eins weiter.", "Zwei."]


def test_crlf_und_fett_ist_kein_listenpunkt():
    assert textmass.einheiten("**Plan:** A\r\nB.\r\n\r\nC.") == ["**Plan:** A B.", "C."]


def test_mass_leer():
    assert textmass.mass("") == {"token": 0, "woerter": 0, "saetze": 0, "woerter_je_satz": 0.0}


def test_mass_zaehlt_saetze_je_einheit():
    text = "Eins zwei drei. Vier fünf\n\n- sechs sieben"
    assert textmass.mass(text) == {"token": bauauftrag.schaetze(text), "woerter": 7, "saetze": 3,
                                   "woerter_je_satz": 2.3}


def test_satzenden_und_zahlen():
    assert textmass.mass("Wer? Ich! Gut.")["saetze"] == 3
    m = textmass.mass("Grenze 16.384 Token.")
    assert m["saetze"] == 1 and m["woerter"] == 4 and m["woerter_je_satz"] == 4.0


def test_code_zaehlt_bei_token_nicht_bei_woertern():
    text = "Satz.\n```\nviele worte hier im code\n```\n"
    m = textmass.mass(text)
    assert m["woerter"] == 1 and m["saetze"] == 1
    assert m["token"] == bauauftrag.schaetze(text) > bauauftrag.schaetze("Satz.")
