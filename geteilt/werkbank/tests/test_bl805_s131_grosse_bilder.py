"""Welle S131 (Kit-BL-805): Ein Bild des ganzen Bildschirms, 3840 mal 2160 Punkte, beendete das Modell des Beraters: Dem
Teil, der Bilder liest, fehlte auf einer Karte mit 16 GB der Speicher. Und weil das Bild im Gespräch steht, schickt Cline
es mit jeder weiteren Anfrage wieder mit.

WAS HIER GEPRUEFT WIRD
    (1) Aus dem Kopf von PNG, JPEG, WebP und GIF liest das Kit die Maße, aus etwas anderem nichts.
    (2) Ein zu großes PNG wird halbiert, bis es passt; jeder Punkt ist das Mittel der vier, aus denen er wurde, bei jeder
        Art von Farbe und jedem Filter. Was passt, bleibt Byte für Byte.
    (3) Was sich nicht verkleinern lässt, geht nicht hinaus; an seiner Stelle steht, was zu tun ist.
    (4) So geht es durch den Vermittler, und je Bild rechnet er einmal. Zu OpenRouter geht jedes Bild, wie es ist.
    (5) Eine Notiz aus einem Bild nimmt denselben Weg.
"""
import base64
import http.client
import json
import random
import struct
import zlib

import pytest

import bildmass
import consultant
import lmrest
from test_bl463_s37_der_berater_faehrt import _LmStudio, lm_studio  # noqa: F401


def _stueck(name, inhalt):
    return struct.pack(">I", len(inhalt)) + name + inhalt + struct.pack(">I", zlib.crc32(name + inhalt))


def _filtern(art, z, davor, k):
    """Eine Zeile so gefiltert, wie ein PNG sie ablegt; die Umkehrung steht in bildmass."""
    raus = bytearray()
    for i, v in enumerate(z):
        a, b, c = (z[i - k] if i >= k else 0), davor[i], (davor[i - k] if i >= k else 0)
        p = a + b - c
        nah = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
        raus.append((v - (0, a, b, (a + b) // 2, nah)[art]) % 256)
    return bytes(raus)


def _png(breite, hoehe, farbe, filter_=None, tiefe=8, versetzt=0, saat=1):
    """(PNG, die Punkte zeilenweise als Bytes je Kanal) mit zufälligen Werten; filter_ None nimmt reihum alle."""
    zufall, k = random.Random(saat), bildmass.KANAELE[farbe]
    lang = breite * k * tiefe // 8
    palette = bytes(zufall.randrange(256) for _ in range(768))
    davor, roh, punkte = bytes(lang), b"", []
    for y in range(hoehe):
        z = bytes(zufall.randrange(256) for _ in range(lang))
        art = y % 5 if filter_ is None else filter_
        roh += bytes([art]) + _filtern(art, z, davor, k)
        davor = z
        punkte.append(b"".join(palette[3 * v:3 * v + 3] for v in z) if farbe == 3 else z)
    return (bildmass.PNG + _stueck(b"IHDR", struct.pack(">IIBBBBB", breite, hoehe, tiefe, farbe, 0, 0, versetzt))
            + (_stueck(b"PLTE", palette) if farbe == 3 else b"") + _stueck(b"tEXt", b"Titel\0Probe")
            + _stueck(b"IDAT", zlib.compress(roh)[:40]) + _stueck(b"IDAT", zlib.compress(roh)[40:])
            + _stueck(b"IEND", b"")), punkte


def _jpeg(breite, hoehe):
    kopf = b"\xff\xd8\xff\xe0" + struct.pack(">H", 16) + b"JFIF\0" + bytes(9)
    return kopf + b"\xff\xc4" + struct.pack(">H", 5) + bytes(3) + b"\xff\xff\xc2" + struct.pack(
        ">HBHHB", 11, 8, hoehe, breite, 1) + bytes(60)


# --- (1) die Maße ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("daten, masse", [
    (_png(7, 3, 2)[0], (7, 3)),
    (_jpeg(4032, 3024), (4032, 3024)),
    (b"GIF89a" + struct.pack("<HH", 640, 480) + bytes(9), (640, 480)),
    (b"RIFF\0\0\0\0WEBPVP8X" + bytes(8) + (4031).to_bytes(3, "little") + (3023).to_bytes(3, "little"), (4032, 3024)),
    (b"RIFF\0\0\0\0WEBPVP8L" + bytes(4) + b"\x2f" + (99 | 49 << 14).to_bytes(4, "little"), (100, 50)),
    (b"RIFF\0\0\0\0WEBPVP8 " + bytes(4) + b"\0\0\0\x9d\x01\x2a" + struct.pack("<HH", 800, 600), (800, 600)),
    (b"", None), (b"\xff\xd8", None), (b"%PDF-1.7 und mehr", None), (b"<svg xmlns='http://www.w3.org/2000/svg'/>", None),
    (bildmass.PNG + b"\0\0", None), (b"RIFF\0\0\0\0WAVEfmt ", None)])
def test_die_masse_stehen_im_kopf(daten, masse):
    assert bildmass.masse(daten) == masse


# --- (2) ein PNG wird kleiner ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("farbe", sorted(bildmass.KANAELE))
@pytest.mark.parametrize("breite, hoehe", [(12, 10), (13, 11)])
def test_jeder_punkt_ist_das_mittel_der_vier_darunter(farbe, breite, hoehe):
    daten, punkte = _png(breite, hoehe, farbe)
    neu, da, alt = bildmass.passend(daten, grenze=40)
    assert (da, alt) == ((6, 5), (breite, hoehe)) and bildmass.masse(neu) == (6, 5)
    k = 3 if farbe == 3 else bildmass.KANAELE[farbe]
    for y, zeile in enumerate(bildmass._lies(neu)[3]):
        for x in range(6 * k):
            i = x // k * 2 * k + x % k
            mittel = (punkte[2 * y][i] + punkte[2 * y][i + k] + punkte[2 * y + 1][i] + punkte[2 * y + 1][i + k]) / 4
            assert abs(zeile[x] - mittel) <= 1.5, (x, y, zeile[x], mittel)


@pytest.mark.parametrize("filter_", range(5))
def test_gelesen_wird_jeder_filter_genau(filter_):
    daten, punkte = _png(9, 6, 6, filter_)
    assert bildmass._lies(daten) == (9, 6, 4, punkte)


def test_es_wird_so_oft_halbiert_bis_es_passt_und_was_passt_bleibt():
    daten, _ = _png(40, 20, 2)
    assert bildmass.passend(daten, grenze=60)[1] == (10, 5)
    assert bildmass.passend(daten, grenze=800)[0] is daten and bildmass.passend(daten)[0] is daten


def test_ein_bild_des_ganzen_bildschirms_wird_ein_viertel_so_gross():
    zeile = b"\0" + bytes(3840 * 3)
    daten = (bildmass.PNG + _stueck(b"IHDR", struct.pack(">IIBBBBB", 3840, 2160, 8, 2, 0, 0, 0))
             + _stueck(b"IDAT", zlib.compress(zeile * 2160)) + _stueck(b"IEND", b""))
    assert bildmass.passend(daten)[1:] == ((1920, 1080), (3840, 2160))


# --- (3) was sich nicht verkleinern lässt ----------------------------------------------------------------------------

@pytest.mark.parametrize("daten", [
    _jpeg(4032, 3024), _png(2000, 2, 0, 0, tiefe=16)[0], _png(40, 30, 2, 0, versetzt=1)[0], _png(40, 30, 2, 0)[0][:200]],
    ids=["JPEG", "16 Bit", "versetzt abgelegt", "abgerissen"])
def test_was_zu_gross_bleibt_geht_nicht_hinaus(daten):
    assert bildmass.passend(daten, grenze=1000)[0] is None


def _teil(daten, art="png"):
    return {"type": "image_url", "image_url": {"url": f"data:image/{art};base64," + base64.b64encode(daten).decode(),
                                               "detail": "auto"}}


def test_statt_des_bildes_steht_da_was_zu_tun_ist(monkeypatch):
    nachrichten = [{"role": "user", "content": [{"type": "text", "text": "Schau"}, _teil(_jpeg(4032, 3024), "jpeg")]}]
    geaendert, saetze = bildmass.einpassen(nachrichten, {})
    text = nachrichten[0]["content"][1]
    assert geaendert and text["type"] == "text" and "4032 × 3024" in text["text"] and "Bildschirmfoto" in text["text"]
    assert len(saetze) == 1 and "zu groß für die Karte" in saetze[0]
    assert not consultant.hat_bild(nachrichten), "dann lädt LM Studio den Teil für Bilder nicht"


def test_was_kein_bild_ist_bleibt_wie_es_war():
    nachrichten = [{"role": "user", "content": "nur Text"}, {"role": "assistant", "content": None}, "kaputt",
                   {"role": "user", "content": ["kaputt", {"type": "image_url"}, {"type": "image_url", "image_url": None},
                                                {"type": "image_url", "image_url": {"url": "https://example.org/a.png"}},
                                                {"type": "image_url", "image_url": {"url": "data:image/png;base64,%%%"}},
                                                _teil(_png(4, 4, 2)[0])]}]
    vorher = json.dumps(nachrichten)
    assert bildmass.einpassen(nachrichten, {}) == (False, []) and json.dumps(nachrichten) == vorher


# --- (4) durch den Vermittler ----------------------------------------------------------------------------------------

def _schicke(server, nachrichten):
    verbindung = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=30)
    verbindung.request("POST", "/v1/chat/completions", headers={"Content-Type": "application/json"},
                       body=json.dumps({"model": "x", "stream": True, "messages": nachrichten}).encode())
    assert verbindung.getresponse().status == 200
    verbindung.close()


@pytest.mark.parametrize("schluessel, masse", [(None, (10, 5)), ("sk-probe", (40, 20))])
def test_der_berater_bekommt_es_kleiner_und_gerechnet_wird_einmal(lm_studio, monkeypatch, capfd, schluessel, masse):  # noqa: F811
    monkeypatch.setattr(bildmass, "GRENZE", 60)
    gerechnet, echt = [], bildmass._lies
    monkeypatch.setattr(bildmass, "_lies", lambda daten: gerechnet.append(1) or echt(daten))
    nachrichten = [{"role": "user", "content": [{"type": "text", "text": "So sieht es aus."}, _teil(_png(40, 20, 6)[0])]}]
    server = consultant.starte(lm_studio, None, port=0, schluessel=schluessel)
    try:
        _schicke(server, nachrichten)
        _schicke(server, [*nachrichten, {"role": "assistant", "content": "Ja."}, {"role": "user", "content": "Und jetzt?"}])
    finally:
        server.shutdown()
        server.server_close()
    for gesehen in _LmStudio.gesehen:
        bild = gesehen["messages"][0]["content"][1]["image_url"]
        assert bildmass.masse(base64.b64decode(bild["url"].split(",", 1)[1])) == masse and bild["detail"] == "auto"
    assert len(_LmStudio.gesehen) == 2 and len(gerechnet) == (0 if schluessel else 1)
    assert capfd.readouterr().err.count("Bild von 40 × 20 auf 10 × 5 Punkte verkleinert") == (0 if schluessel else 1)


# --- (5) eine Notiz aus einem Bild -----------------------------------------------------------------------------------

def test_eine_notiz_nimmt_denselben_weg(tmp_path, monkeypatch):
    monkeypatch.setattr(bildmass, "GRENZE", 60)
    (tmp_path / "a.png").write_bytes(_png(40, 20, 2)[0])
    (tmp_path / "foto.jpg").write_bytes(_jpeg(4032, 3024))
    url = lmrest.bild_teil(tmp_path / "a.png")["image_url"]["url"]
    assert url.startswith("data:image/png;base64,") and bildmass.masse(base64.b64decode(url.split(",", 1)[1])) == (10, 5)
    with pytest.raises(lmrest.AntwortUnbrauchbar, match=r"foto\.jpg hat 4032 × 3024 Punkte"):
        lmrest.bild_teil(tmp_path / "foto.jpg")
