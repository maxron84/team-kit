from pathlib import Path

import protokoll

DATEI = Path(__file__).resolve().parent / "daten" / "protokoll.jsonl"


def test_testdatei_im_echten_format_hat_alle_felder(tmp_path):
    zeilen = protokoll.lies(DATEI.parent) if DATEI.name == protokoll.DATEINAME else []
    assert [z["art"] for z in zeilen] == ["bild", "bau"]
    for z in zeilen:
        assert tuple(z) == protokoll.FELDER


def test_anhaengen_schreibt_eine_zeile_je_auftrag_mit_allen_feldern(tmp_path):
    protokoll.anhaengen(tmp_path / "notizen", quelle="raw/a.txt", ergebnis="abgelehnt",
                        grund="zu lang", exit=3)
    protokoll.anhaengen(tmp_path / "notizen", quelle="raw/b.txt", ergebnis="fehler", exit=5)
    zeilen = protokoll.lies(tmp_path / "notizen")
    assert len(zeilen) == 2
    for z in zeilen:
        assert tuple(z) == protokoll.FELDER
    assert zeilen[0]["grund"] == "zu lang"
    assert zeilen[0]["laden_s"] is None and zeilen[0]["denk_token"] is None
    assert zeilen[0]["zeit"]
    assert zeilen[0]["versuch"] is None and zeilen[0]["commit"] is None


def test_gleiche_felder_wie_die_echte_zeile(tmp_path):
    echt = protokoll.lies(DATEI.parent)[0]
    neu = protokoll.zeile(ergebnis="ok")
    assert list(neu) == list(echt)


def test_unbekanntes_feld_und_falsches_ergebnis_werden_abgelehnt():
    import pytest
    with pytest.raises(ValueError):
        protokoll.zeile(ergebnis="ok", kosten_usd=1)
    with pytest.raises(ValueError):
        protokoll.zeile(ergebnis="vielleicht")
