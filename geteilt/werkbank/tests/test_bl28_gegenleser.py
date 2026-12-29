"""Abnahme K15, Stufe 5 (BL-28): der Auftrag an den Gegenleser und das Lesen seiner Einwände. Ein
Einwand zählt nur mit einem Testnamen aus dem Test und einem wörtlichen Zitat aus der Aufgabe."""
import abnahmetest
import bauauftrag

AUFGABE = "`hash_wort(w)` liefert True, wenn das Wort nur aus 0–9 und a–f besteht.\nSonst False.\n"
TEST = ("import modul\n\n\ndef test_hex():\n    assert modul.hash_wort('abc')\n\n\n"
        "def test_lang_gnug():\n    assert modul.hash_wort('gnug')\n")
EINWAND = 'test_lang_gnug: "nur aus 0–9 und a–f besteht" g und n sind keine Hex-Ziffern'


def test_auftrag_ist_vorgegeben():
    assert abnahmetest.AUFTRAG_GEGENLESER == (
        "Du liest einen Abnahmetest gegen die Aufgabe, für die er geschrieben ist. Prüfe jede "
        "Testfunktion: Verlangt sie etwas, das die Aufgabe nicht zusagt oder ausschließt? Wie sie eine Quelle oder ein Programm durch eine Attrappe ersetzt, ist ihre Sache und kein Einwand.\n\n"
        "Antworte mit OK, wenn alles passt. Sonst schreibe je Einwand genau eine Zeile in dieser Form:\n"
        'test_name: "wörtliches Zitat aus der Aufgabe" Grund\n'
        "Das Zitat steht Zeichen für Zeichen in der Aufgabe. Kein anderer Text.")


def test_anfrage():
    assert abnahmetest.anfrage_gegenleser(AUFGABE, TEST) == (
        abnahmetest.AUFTRAG_GEGENLESER + "\n\n=== AUFGABE ===\n" + AUFGABE + "\n\n=== TEST ===\n"
        + bauauftrag.umzaeunen(TEST, "python"))


def test_ok_ist_kein_einwand():
    assert abnahmetest.einwaende("OK", TEST, AUFGABE) == []
    assert abnahmetest.einwaende("", TEST, AUFGABE) == []


def test_einwand_mit_zitat():
    assert abnahmetest.einwaende(EINWAND, TEST, AUFGABE) == [EINWAND]
    antwort = "Einwände:\r\n- " + EINWAND + "\r\nSonst nichts."
    assert abnahmetest.einwaende(antwort, TEST, AUFGABE) == [EINWAND]


def test_zitat_ueber_die_zeilengrenze():
    antwort = 'test_hex:   "a–f   besteht. Sonst False."   Grund  '
    assert abnahmetest.einwaende(antwort, TEST, AUFGABE) == ['test_hex: "a–f besteht. Sonst False." Grund']


def test_ohne_gueltiges_zitat_oder_namen_kein_einwand():
    assert abnahmetest.einwaende('test_lang_gnug: "nur aus a bis p" falsch', TEST, AUFGABE) == []
    assert abnahmetest.einwaende('test_gibts_nicht: "nur aus 0–9 und a–f besteht" x', TEST, AUFGABE) == []
    assert abnahmetest.einwaende("test_lang_gnug: nur aus 0–9 und a–f besteht", TEST, AUFGABE) == []
    assert abnahmetest.einwaende('test_lang_gnug: "nur aus 0–9 und a–f besteht" x', "def (:\n", AUFGABE) == []
