"""Abnahme K15, Stufe 2 (BL-29): der Kern eines Fehlschlags und die Wiederholung mit den Fehlern der
früheren Versuche."""
import bauauftrag

ROT = ("Versuch 1: Abnahme bleibt rot (Code 1)\n"
       "…tests/test_neu.py:5: in test_add\n"
       "    assert add(2, 3) == 5\n"
       "E   assert 6 == 5\n"
       "E    +  where 6 = add(2, 3)\n"
       "1 failed in 0.12s")


def test_fehlerkern():
    assert bauauftrag.fehlerkern(ROT) == "Abnahme bleibt rot (Code 1)\nE   assert 6 == 5\nE    +  where 6 = add(2, 3)"
    assert bauauftrag.fehlerkern("Versuch 2: kein Änderungsblock in der Antwort") == "kein Änderungsblock in der Antwort"
    assert bauauftrag.fehlerkern("  Versuch 13: Antwort unbrauchbar: leere Antwort  \n") == (
        "Antwort unbrauchbar: leere Antwort")
    assert bauauftrag.fehlerkern("Abnahme bleibt rot\r\n  E   KeyError: 0\r\nError: kein E-Zeichen\r\nEnde") == (
        "Abnahme bleibt rot\nE   KeyError: 0")


def test_fehlerkern_macht_adressen_gleich():
    a = "Versuch 1: rot\nE   assert <Obj at 0x7f3A2b10> == 1"
    b = "Versuch 3: rot\nE   assert <Obj at 0x0000021c> == 1"
    assert bauauftrag.fehlerkern(a) == bauauftrag.fehlerkern(b) == "rot\nE   assert <Obj at 0x> == 1"


def test_neuer_fehler():
    eins = "Versuch 1: Abnahme bleibt rot (Code 1)\nE   assert 6 == 5\n1 failed in 0.10s"
    zwei = "Versuch 2: kein Änderungsblock in der Antwort"
    drei = "Versuch 3: Abnahme bleibt rot (Code 1)\nE   assert 6 == 5\n1 failed in 0.31s"
    vier = "Versuch 3: Abnahme bleibt rot (Code 1)\nE   assert 7 == 5\n1 failed in 0.20s"
    assert bauauftrag.neuer_fehler([eins]) is True
    assert bauauftrag.neuer_fehler([eins, zwei]) is True
    assert bauauftrag.neuer_fehler([eins, zwei, drei]) is False
    assert bauauftrag.neuer_fehler([eins, zwei, vier]) is True
    assert bauauftrag.neuer_fehler([zwei, zwei.replace("Versuch 2", "Versuch 5")]) is False


def test_frueheres_ist_vorgegeben():
    assert bauauftrag.FRUEHERE == ("\n=== FRÜHERE VERSUCHE ===\nAuch diese Versuche sind gescheitert. "
                                   "Wiederhole ihre Fehler nicht.\n\n{liste}\n")


def test_wiederholung_ohne_fruehere_wie_bisher():
    alt = "G\n" + bauauftrag.WIEDERHOLUNG.format(antwort="ANT", ergebnis="ROT")
    assert bauauftrag.wiederholung("G\n", "ANT", "ROT") == alt
    assert bauauftrag.wiederholung("G\n", "ANT", "ROT", []) == alt
    assert bauauftrag.wiederholung("G\n", "", "ROT", ()) == "G\n" + bauauftrag.WIEDERHOLUNG.format(
        antwort="(keine Antwort)", ergebnis="ROT")


def test_wiederholung_mit_frueheren_versuchen():
    eins = "Versuch 1: Abnahme bleibt rot (Code 1)\nE   assert 6 == 5\n1 failed in 0.10s"
    zwei = "Versuch 2: kein Änderungsblock in der Antwort"
    text = bauauftrag.wiederholung("G\n", "ANT", "Versuch 3: ROT", [eins, zwei])
    liste = ("Versuch 1: Abnahme bleibt rot (Code 1)\nE   assert 6 == 5\n\n"
             "Versuch 2: kein Änderungsblock in der Antwort")
    assert text == ("G\n" + bauauftrag.FRUEHERE.format(liste=liste)
                    + bauauftrag.WIEDERHOLUNG.format(antwort="ANT", ergebnis="Versuch 3: ROT"))
    assert text.index("=== FRÜHERE VERSUCHE ===") < text.index("=== DEIN VORIGER VERSUCH ===")
