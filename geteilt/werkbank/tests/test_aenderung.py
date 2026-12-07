import pytest

import aenderung
from aenderung import Unbrauchbar, diff, lies, wende_an, zuruecksetzen


def _block(pfad, such, ersatz):
    return f"datei: {pfad}\n<<<<<<< SEARCH\n{such}=======\n{ersatz}>>>>>>> REPLACE\n"


def _schreibe(tmp_path, name, inhalt):
    p = tmp_path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(inhalt)
    return p


# --- lesen -----------------------------------------------------------------------------------

def test_ein_block():
    b = lies(_block("src/a.py", "x = 1\n", "x = 2\n"))
    assert len(b) == 1
    assert (b[0].nummer, b[0].pfad, b[0].search, b[0].replace) == (1, "src/a.py", "x = 1\n", "x = 2\n")


def test_bloecke_in_codezaeunen_mit_text_davor_und_danach():
    antwort = "Hier die Änderung:\n\n```\n" + _block("src/a.py", "a\n", "b\n") + "```\n\nFertig.\n"
    b = lies(antwort)
    assert [(x.pfad, x.search, x.replace) for x in b] == [("src/a.py", "a\n", "b\n")]


def test_eine_datei_zeile_gilt_fuer_zwei_bloecke():
    antwort = ("datei: src/a.py\n<<<<<<< SEARCH\na\n=======\nb\n>>>>>>> REPLACE\n"
               "<<<<<<< SEARCH\nc\n=======\nd\n>>>>>>> REPLACE\n")
    b = lies(antwort)
    assert [(x.nummer, x.pfad) for x in b] == [(1, "src/a.py"), (2, "src/a.py")]


def test_naechste_datei_zeile_gilt_ab_dort():
    antwort = _block("src/a.py", "a\n", "b\n") + _block("src/b.py", "c\n", "d\n")
    assert [x.pfad for x in lies(antwort)] == ["src/a.py", "src/b.py"]


def test_marken_und_pfad_mit_leerzeichen_am_rand_und_crlf():
    antwort = ("datei:   src/a.py  \r\n  <<<<<<< SEARCH  \r\na\r\n  =======\r\nb\r\n>>>>>>> REPLACE   \r\n")
    b = lies(antwort)
    assert (b[0].pfad, b[0].search, b[0].replace) == ("src/a.py", "a\n", "b\n")


def test_kein_block():
    with pytest.raises(Unbrauchbar, match="kein Änderungsblock"):
        lies("Ich habe nichts zu ändern.")
    with pytest.raises(Unbrauchbar):
        lies("")
    with pytest.raises(Unbrauchbar):
        lies(None)


def test_block_ohne_datei_zeile():
    with pytest.raises(Unbrauchbar, match="Block 1.*datei"):
        lies("<<<<<<< SEARCH\na\n=======\nb\n>>>>>>> REPLACE\n")


def test_block_ohne_ende():
    with pytest.raises(Unbrauchbar, match="Block 1 \\(src/a.py\\).*ohne Ende"):
        lies("datei: src/a.py\n<<<<<<< SEARCH\na\n=======\nb\n")
    with pytest.raises(Unbrauchbar, match="Block 1.*ohne Ende"):
        lies("datei: src/a.py\n<<<<<<< SEARCH\na\n")


def test_zweiter_block_ohne_ende_nennt_nummer_zwei():
    antwort = _block("src/a.py", "a\n", "b\n") + "<<<<<<< SEARCH\nc\n=======\nd\n"
    with pytest.raises(Unbrauchbar, match="Block 2"):
        lies(antwort)


def test_leerer_replace_teil_ist_leer():
    b = lies("datei: src/a.py\n<<<<<<< SEARCH\na\n=======\n>>>>>>> REPLACE\n")
    assert b[0].replace == ""


# --- anwenden --------------------------------------------------------------------------------

def test_ersetzt_genau_einmal(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"a = 1\nb = 2\n")
    stand = wende_an(tmp_path, lies(_block("src/a.py", "b = 2\n", "b = 3\n")), ["src/a.py"], [])
    assert datei.read_bytes() == b"a = 1\nb = 3\n"
    assert stand.vorher == {"src/a.py": b"a = 1\nb = 2\n"}


def test_search_nicht_vorhanden(tmp_path):
    _schreibe(tmp_path, "src/a.py", b"a = 1\n")
    with pytest.raises(Unbrauchbar, match="Block 1 \\(src/a.py\\).*nicht in der Datei"):
        wende_an(tmp_path, lies(_block("src/a.py", "z\n", "y\n")), ["src/a.py"], [])


def test_search_zweimal_vorhanden(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"x\ny\nx\n")
    with pytest.raises(Unbrauchbar, match="2-mal"):
        wende_an(tmp_path, lies(_block("src/a.py", "x\n", "z\n")), ["src/a.py"], [])
    assert datei.read_bytes() == b"x\ny\nx\n"


def test_search_einmal_mitten_in_einer_zeile_zaehlt_nicht(tmp_path):
    _schreibe(tmp_path, "src/a.py", b"abx\n")
    with pytest.raises(Unbrauchbar, match="nicht in der Datei"):
        wende_an(tmp_path, lies(_block("src/a.py", "x\n", "z\n")), ["src/a.py"], [])


def test_ueberlappende_fundstellen_zaehlen(tmp_path):
    _schreibe(tmp_path, "src/a.py", b"a\na\na\n")
    with pytest.raises(Unbrauchbar, match="2-mal"):
        wende_an(tmp_path, lies(_block("src/a.py", "a\na\n", "z\n")), ["src/a.py"], [])


def test_neue_datei(tmp_path):
    stand = wende_an(tmp_path, lies(_block("src/neu/b.py", "", "x = 1\n")), [], ["src/neu/b.py"])
    assert (tmp_path / "src/neu/b.py").read_bytes() == b"x = 1\n"
    assert stand.neu == ["src/neu/b.py"]


def test_search_nur_aus_leerzeichen_gilt_als_leer(tmp_path):
    wende_an(tmp_path, lies(_block("src/b.py", "  \n\n", "x = 1\n")), [], ["src/b.py"])
    assert (tmp_path / "src/b.py").read_bytes() == b"x = 1\n"


def test_neue_datei_die_es_schon_gibt(tmp_path):
    datei = _schreibe(tmp_path, "src/b.py", b"alt\n")
    with pytest.raises(Unbrauchbar, match="schon angelegt"):
        wende_an(tmp_path, lies(_block("src/b.py", "", "x\n")), [], ["src/b.py"])
    assert datei.read_bytes() == b"alt\n"


def test_neue_datei_zweimal_in_einer_antwort(tmp_path):
    antwort = _block("src/b.py", "", "x\n") + _block("src/b.py", "", "y\n")
    with pytest.raises(Unbrauchbar, match="Block 2.*schon angelegt"):
        wende_an(tmp_path, lies(antwort), [], ["src/b.py"])
    assert not (tmp_path / "src/b.py").exists()


def test_leerer_search_bei_bestehender_datei(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"alt\n")
    with pytest.raises(Unbrauchbar, match="leerer SEARCH-Teil bei einer bestehenden Datei"):
        wende_an(tmp_path, lies(_block("src/a.py", "", "x\n")), ["src/a.py"], [])
    assert datei.read_bytes() == b"alt\n"


def test_pfad_ausserhalb_von_aendern_und_neu(tmp_path):
    _schreibe(tmp_path, "src/c.py", b"a\n")
    with pytest.raises(Unbrauchbar, match="Pfad nicht erlaubt"):
        wende_an(tmp_path, lies(_block("src/c.py", "a\n", "b\n")), ["src/a.py"], ["src/b.py"])
    with pytest.raises(Unbrauchbar, match="Pfad nicht erlaubt"):
        wende_an(tmp_path, lies(_block("./src/a.py", "a\n", "b\n")), ["src/a.py"], [])


def test_zweiter_block_arbeitet_auf_dem_ergebnis_des_ersten(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"a\n")
    antwort = _block("src/a.py", "a\n", "b\n") + _block("src/a.py", "b\n", "c\n")
    wende_an(tmp_path, lies(antwort), ["src/a.py"], [])
    assert datei.read_bytes() == b"c\n"


def test_zweiter_block_auf_neue_datei_des_ersten(tmp_path):
    antwort = _block("src/b.py", "", "x = 1\n") + _block("src/b.py", "x = 1\n", "x = 2\n")
    wende_an(tmp_path, lies(antwort), [], ["src/b.py"])
    assert (tmp_path / "src/b.py").read_bytes() == b"x = 2\n"


def test_crlf_datei_bleibt_crlf_byte_fuer_byte(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"a\r\nb\r\nc\r\n")
    wende_an(tmp_path, lies(_block("src/a.py", "b\n", "x\ny\n")), ["src/a.py"], [])
    assert datei.read_bytes() == b"a\r\nx\r\ny\r\nc\r\n"


def test_lf_datei_bleibt_lf_byte_fuer_byte(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"a\nb\nc\n")
    wende_an(tmp_path, lies(_block("src/a.py", "b\n", "x\ny\n")), ["src/a.py"], [])
    assert datei.read_bytes() == b"a\nx\ny\nc\n"


def test_gemischte_zeilenenden_werden_abgelehnt_und_nichts_geschrieben(tmp_path):
    roh = b"a\nb\nc\r\nd\ne\n"
    datei = _schreibe(tmp_path, "src/a.py", roh)
    with pytest.raises(Unbrauchbar, match="gemischte Zeilenenden"):
        wende_an(tmp_path, lies(_block("src/a.py", "a\n", "x\n")), ["src/a.py"], [])
    assert datei.read_bytes() == roh


def test_bom_bleibt(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"\xef\xbb\xbfa\r\nb\r\n")
    wende_an(tmp_path, lies(_block("src/a.py", "b\n", "c\n")), ["src/a.py"], [])
    assert datei.read_bytes() == b"\xef\xbb\xbfa\r\nc\r\n"


def test_fehlendes_letztes_zeilenende_fehlt_wieder(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"a\nb")
    wende_an(tmp_path, lies(_block("src/a.py", "b\n", "c\n")), ["src/a.py"], [])
    assert datei.read_bytes() == b"a\nc"


def test_neue_datei_lf_ohne_bom(tmp_path):
    wende_an(tmp_path, lies(_block("src/b.py", "", "ä\nb\n")), [], ["src/b.py"])
    assert (tmp_path / "src/b.py").read_bytes() == "ä\nb\n".encode("utf-8")


def test_datei_nicht_als_utf8_lesbar(tmp_path):
    datei = _schreibe(tmp_path, "src/a.py", b"\xff\xfe\x00a\n")
    with pytest.raises(Unbrauchbar, match="UTF-8"):
        wende_an(tmp_path, lies(_block("src/a.py", "a\n", "b\n")), ["src/a.py"], [])
    assert datei.read_bytes() == b"\xff\xfe\x00a\n"


def test_scheiternder_dritter_block_laesst_alle_dateien_unberuehrt(tmp_path):
    a = _schreibe(tmp_path, "src/a.py", b"a\n")
    b = _schreibe(tmp_path, "src/b.py", b"b\r\n")
    antwort = (_block("src/a.py", "a\n", "a2\n") + _block("src/b.py", "b\n", "b2\n")
               + _block("src/a.py", "fehlt\n", "x\n") + _block("src/n.py", "", "n\n"))
    with pytest.raises(Unbrauchbar, match="Block 3"):
        wende_an(tmp_path, lies(antwort), ["src/a.py", "src/b.py"], ["src/n.py"])
    assert a.read_bytes() == b"a\n"
    assert b.read_bytes() == b"b\r\n"
    assert not (tmp_path / "src/n.py").exists()


# --- zurücksetzen und diff -------------------------------------------------------------------

def test_zuruecksetzen_stellt_beide_formen_byteweise_her(tmp_path):
    crlf = _schreibe(tmp_path, "src/a.py", b"\xef\xbb\xbfa\r\nb\r\n")
    lf = _schreibe(tmp_path, "src/c.py", b"c\nd")
    antwort = (_block("src/a.py", "a\n", "x\n") + _block("src/c.py", "d\n", "e\n")
               + _block("tief/neu/n.py", "", "n\n"))
    stand = wende_an(tmp_path, lies(antwort), ["src/a.py", "src/c.py"], ["tief/neu/n.py"])
    assert (tmp_path / "tief/neu/n.py").exists()
    zuruecksetzen(tmp_path, stand)
    assert crlf.read_bytes() == b"\xef\xbb\xbfa\r\nb\r\n"
    assert lf.read_bytes() == b"c\nd"
    assert not (tmp_path / "tief").exists()


def test_diff_zeigt_vorher_gegen_jetzt(tmp_path):
    _schreibe(tmp_path, "src/a.py", b"a\nb\n")
    antwort = _block("src/a.py", "b\n", "c\n") + _block("src/n.py", "", "neu\n")
    stand = wende_an(tmp_path, lies(antwort), ["src/a.py"], ["src/n.py"])
    d = diff(tmp_path, stand)
    assert "--- a/src/a.py" in d and "+++ b/src/a.py" in d
    assert "-b\n" in d and "+c\n" in d
    assert "--- /dev/null" in d and "+++ b/src/n.py" in d and "+neu\n" in d


def test_diff_ohne_aenderung_ist_leer(tmp_path):
    _schreibe(tmp_path, "src/a.py", b"a\n")
    stand = wende_an(tmp_path, lies(_block("src/a.py", "a\n", "a\n")), ["src/a.py"], [])
    assert diff(tmp_path, stand) == ""
