"""Abnahme K27, Stufe 8 (BL-35): last.platte schreibt die Datei, wartet mit fsync, liest sie mindestens einmal, prüft
jeden Block und löscht sie, auch nach einem Fehler; ohne Ordner nur der Fehler."""
import last


def test_platte_schreibt_liest_und_loescht(tmp_path):
    schreiben, lesen, fehler = last.platte(0.1, ordner=tmp_path, groesse=2 * last.BLOCK)
    assert fehler == []
    assert schreiben > 0 and lesen > 0
    assert list(tmp_path.iterdir()) == []


def test_fehler_beim_schreiben_loescht_trotzdem(tmp_path, monkeypatch):
    def kaputt(_griff):
        raise OSError("Platte voll")

    monkeypatch.setattr(last.os, "fsync", kaputt)
    schreiben, lesen, fehler = last.platte(0.1, ordner=tmp_path, groesse=last.BLOCK)
    assert fehler == ["Platte: Platte voll"]
    assert (schreiben, lesen) == (0.0, 0.0)
    assert list(tmp_path.iterdir()) == []


def test_ohne_ordner(tmp_path):
    schreiben, lesen, fehler = last.platte(0.1, ordner=tmp_path / "fehlt", groesse=last.BLOCK)
    assert (schreiben, lesen) == (0.0, 0.0)
    assert len(fehler) == 1 and fehler[0].startswith("Platte: ")
