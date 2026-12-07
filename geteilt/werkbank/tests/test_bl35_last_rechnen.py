"""Abnahme K27, Stufe 7 (BL-35): last startet je Rechner und je Füller einen Prozess für die Sekunden ab seinem Start;
Rechner melden Ketten ohne Fehler, Füller Runden mit geschriebenen und gelesenen Bytes; ein Prozess, der mit einem
Fehler endet, meldet einen Absturz. frei_bytes nennt den freien Arbeitsspeicher."""
import last


def test_kette_ist_fest():
    assert last.kette(3, b"a") == last.kette(3, b"a")
    assert last.kette(3, b"a") != last.kette(4, b"a")
    assert len(last.kette()) == 32


def test_rechner_melden_ohne_fehler():
    meldungen = last.last(2, rechner=2)
    rechnen = [m for m in meldungen if m["art"] == "rechnen"]
    assert len(rechnen) >= 2
    assert all(m["fehler"] == 0 and m["menge"] > 0 and m["bis"] >= m["von"] for m in rechnen)
    assert [m for m in meldungen if m["art"] == "absturz"] == []


def test_fueller_melden_runden():
    meldungen = last.last(1, fueller=1, je_fueller=2 * last.BLOCK)
    speicher = [m for m in meldungen if m["art"] == "speicher"]
    assert speicher and all(m["fehler"] == 0 and m["menge"] == 4 * last.BLOCK for m in speicher)


def test_absturz_wird_gemeldet():
    meldungen = last.last(1, fueller=1, je_fueller="kaputt")
    abstuerze = [m for m in meldungen if m["art"] == "absturz"]
    assert len(abstuerze) == 1 and abstuerze[0]["fehler"] == 1 and abstuerze[0]["menge"] == 0


def test_ohne_prozesse_und_frei_bytes():
    assert last.last(1) == []
    frei = last.frei_bytes()
    assert frei is None or (isinstance(frei, int) and frei > 0)
