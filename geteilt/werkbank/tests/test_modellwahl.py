import pytest

from modellwahl import (BYTE_JE_TOKEN, GRENZE_TURBO_TOKEN, GRENZE_GROSS_TOKEN, MODELL_TURBO, MODELL_GROSS, Abgelehnt,
                        waehle)

M32 = MODELL_TURBO
M64 = MODELL_GROSS

# Grenze in Token mal 3,5 Byte; die Zahlen hält seit K19 tests/test_bl8_fenster_eintraege.py fest
GRENZE_32K_BYTE = int(GRENZE_TURBO_TOKEN * BYTE_JE_TOKEN)
GRENZE_64K_BYTE = int(GRENZE_GROSS_TOKEN * BYTE_JE_TOKEN)


def _datei(tmp_path, name, inhalt):
    p = tmp_path / name
    p.write_bytes(inhalt)
    return p


PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 8
JPEG = b"\xff\xd8\xff\xe0" + b"x" * 8
GIF = b"GIF89a" + b"x" * 8
TIFF = b"II*" + bytes([0]) + b"x" * 8


@pytest.mark.parametrize(
    "name,inhalt",
    [("a.png", PNG), ("a.jpg", JPEG), ("a.JPEG", JPEG), ("a.gif", GIF)],
)
def test_bild_nimmt_32k_modell(tmp_path, name, inhalt):
    w = waehle(_datei(tmp_path, name, inhalt))
    assert (w.modell, w.art) == (M32, "bild")


def test_gif87a_gilt_als_gif(tmp_path):
    # HM-10: beide GIF-Kopfbytes (87a und 89a) zaehlen
    w = waehle(_datei(tmp_path, "a.gif", b"GIF87a" + b"x" * 8))
    assert (w.modell, w.art) == (M32, "bild")


@pytest.mark.parametrize("name", ["foto.png", "foto.jpg", "foto.gif"])
def test_bild_mit_fremdem_inhalt_abgelehnt(tmp_path, name):
    # HM-4: TIFF unter PNG-Namen darf nicht als Bild gelten
    with pytest.raises(Abgelehnt, match="Inhalt passt nicht"):
        waehle(_datei(tmp_path, name, TIFF))


def test_png_unter_jpg_namen_abgelehnt(tmp_path):
    with pytest.raises(Abgelehnt, match="Inhalt passt nicht"):
        waehle(_datei(tmp_path, "a.jpg", PNG))


def test_zu_grosses_bild_abgelehnt(tmp_path, monkeypatch):
    import modellwahl

    monkeypatch.setattr(modellwahl, "BILD_MAX_BYTE", 10)
    with pytest.raises(Abgelehnt, match="zu groß"):
        waehle(_datei(tmp_path, "a.png", PNG))


def test_nicht_lesbares_bild_abgelehnt(tmp_path, monkeypatch):
    p = _datei(tmp_path, "a.png", PNG)
    echt = type(p).open

    def sperre(self, *a, **k):
        if self == p:
            raise PermissionError(13, "Zugriff verweigert")
        return echt(self, *a, **k)

    monkeypatch.setattr(type(p), "open", sperre)
    with pytest.raises(Abgelehnt, match="nicht lesbar"):
        waehle(p)


@pytest.mark.parametrize("name", ["a.wav", "a.mp3", "a.m4a", "a.ogg", "a.flac"])
def test_ton_abgelehnt(tmp_path, name):
    with pytest.raises(Abgelehnt, match="Ton"):
        waehle(_datei(tmp_path, name, b"x"))


@pytest.mark.parametrize("name", ["a.bmp", "a.tif", "a.tiff", "a.webp", "a.heic"])
def test_bildformat_abgelehnt(tmp_path, name):
    with pytest.raises(Abgelehnt, match="PNG oder JPEG"):
        waehle(_datei(tmp_path, name, b"x"))


@pytest.mark.parametrize("name", ["a.pdf", "a.docx", "a.bin", "ohneendung"])
def test_andere_arten_abgelehnt(tmp_path, name):
    with pytest.raises(Abgelehnt):
        waehle(_datei(tmp_path, name, b"x"))


def test_leere_und_fehlende_datei(tmp_path):
    with pytest.raises(Abgelehnt, match="leer"):
        waehle(_datei(tmp_path, "a.txt", b""))
    with pytest.raises(Abgelehnt, match="fehlt"):
        waehle(tmp_path / "gibtsnicht.txt")


def test_kein_utf8(tmp_path):
    with pytest.raises(Abgelehnt, match="UTF-8"):
        waehle(_datei(tmp_path, "a.txt", "Größe".encode("latin-1")))


@pytest.mark.parametrize("endung", [".txt", ".md", ".markdown", ".csv", ".json", ".log"])
def test_textarten(tmp_path, endung):
    w = waehle(_datei(tmp_path, "a" + endung, b"hallo"))
    assert (w.modell, w.art) == (M32, "text")


def test_grenze_32k(tmp_path):
    assert waehle(_datei(tmp_path, "a.txt", b"a" * GRENZE_32K_BYTE)).modell == M32
    assert waehle(_datei(tmp_path, "b.txt", b"a" * (GRENZE_32K_BYTE + 1))).modell == M64


def test_grenze_64k(tmp_path):
    assert waehle(_datei(tmp_path, "a.txt", b"a" * GRENZE_64K_BYTE)).modell == M64
    with pytest.raises(Abgelehnt, match="zu lang"):
        waehle(_datei(tmp_path, "b.txt", b"a" * (GRENZE_64K_BYTE + 1)))
