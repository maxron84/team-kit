"""Bilder, die auf die Karte passen (Welle S131, Kit-BL-805).

DER ANLASS (2027-01-01)
    Ein Bildschirmfoto in voller Größe, 3840 mal 2160 Punkte, beendete das Modell des Beraters: Dem Teil, der Bilder
    liest, fehlten auf einer Karte mit 16 GB 478 MiB. Das Bild steht im Gespräch, und jede weitere Anfrage schickt es
    wieder mit. Mit einem Viertel der Punkte kam die Antwort nach 17 Sekunden.

WAS HIER GESCHIEHT
    Hat ein Bild mehr als GRENZE Punkte, macht passend es kleiner: Je vier Punkte werden einer, ihr Mittel, bis es
    reicht. Das geht ohne fremde Pakete, aber nur mit einem PNG, und so legt der Rechner ein Bildschirmfoto ab. Ein
    Foto als JPEG oder WebP kann Python allein nicht lesen; an seiner Stelle steht ein Satz, der sagt, was zu tun ist.
"""
import base64
import binascii
import hashlib
import re
import struct
import zlib
from array import array
from itertools import accumulate

# Gemessen, jedes Mal frisch geladen: 1920 mal 1080 ging mit dem Fenster von 72k und mit dem von 128k, 2560 mal 1440
# nur mit dem großen, 2000 mal 2000 mit keinem. Nach jedem Abbruch scheiterte auch die nächste Frage
GRENZE = 1920 * 1080
HOECHSTENS = 50_000_000  # darüber rechnet niemand, das dauerte zu lange
GEMERKT = 40  # so viele Bilder eines Gesprächs höchstens
PNG = b"\x89PNG\r\n\x1a\n"
KANAELE = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}  # Art der Farbe im Kopf eines PNG: Bytes je Punkt
ADRESSE = re.compile(r"data:(image/[\w.+-]+);base64,", re.I)
ZU_GROSS = ("[Hinweis des Kits] Hier stand ein Bild mit {breite} × {hoehe} Punkten (Kit-BL-805). So groß passt es nicht "
            "auf die Grafikkarte, du siehst es nicht. Sag das dem Menschen in einem Satz und bitte ihn, das Bild zu "
            "öffnen und dir ein Bildschirmfoto davon zu geben (die Druck-Taste): Das macht das Kit passend.")


def masse(daten):
    """(Breite, Höhe) eines PNG, JPEG, WebP oder GIF aus seinem Kopf; None, wenn es keines davon ist."""
    try:
        if daten.startswith(PNG):
            return struct.unpack(">II", daten[16:24])
        if daten[:4] == b"GIF8":
            return struct.unpack("<HH", daten[6:10])
        if daten[:4] == b"RIFF" and daten[8:12] == b"WEBP":
            art = daten[12:16]
            if art == b"VP8X":
                return tuple(1 + int.from_bytes(daten[a:a + 3], "little") for a in (24, 27))
            if art == b"VP8L":
                z = int.from_bytes(daten[21:25], "little")
                return (z & 0x3FFF) + 1, (z >> 14 & 0x3FFF) + 1
            return tuple(z & 0x3FFF for z in struct.unpack("<HH", daten[26:30]))
        i = 2 if daten[:2] == b"\xff\xd8" else len(daten)
        while i + 9 <= len(daten):
            art = daten[i + 1]
            if 0xC0 <= art <= 0xCF and art not in (0xC4, 0xC8, 0xCC):  # hier steht, wie groß das JPEG ist
                return struct.unpack(">HH", daten[i + 5:i + 9])[::-1]
            i += 1 if art == 0xFF else 2 + int.from_bytes(daten[i + 2:i + 4], "big")
    except struct.error:
        pass
    return None


def _lies(daten):
    """(Breite, Höhe, Kanäle, Zeilen) eines PNG mit 8 Bit je Kanal, ohne Interlace; sonst None. Die Filter rechnet es
    über ganze Spalten und Zeilen: Ein Bild mit acht Millionen Punkten ist so in einer halben Sekunde gelesen."""
    breite, hoehe, tiefe, art, _, _, versetzt = struct.unpack(">IIBBBBB", daten[16:29])
    k = KANAELE.get(art)
    if tiefe != 8 or versetzt or k is None:
        return None
    teile, palette, i = [], b"", 8
    while i < len(daten):
        n, name = struct.unpack(">I4s", daten[i:i + 8])
        if name == b"IDAT":
            teile.append(daten[i + 8:i + 8 + n])
        elif name == b"PLTE":
            palette = daten[i + 8:i + 8 + n]
        i += 12 + n
    roh, lang = zlib.decompress(b"".join(teile)), breite * k
    if len(roh) != hoehe * (lang + 1):
        return None
    tief, hoch = (int.from_bytes(b * lang, "little") for b in (b"\x7f", b"\x80"))
    davor, zeilen = bytes(lang), []
    for y in range(hoehe):
        art_der_zeile, z = roh[y * (lang + 1)], roh[y * (lang + 1) + 1:(y + 1) * (lang + 1)]
        if art_der_zeile == 1:
            neu = bytearray(lang)
            for c in range(k):
                neu[c::k] = array("I", accumulate(z[c::k])).tobytes()[::4]
            z = bytes(neu)
        elif art_der_zeile == 2:  # jede Zeile als eine große Zahl, ohne Übertrag zwischen den Bytes
            p, q = int.from_bytes(z, "little"), int.from_bytes(davor, "little")
            z = (((p & tief) + (q & tief)) ^ ((p ^ q) & hoch)).to_bytes(lang, "little")
        elif art_der_zeile in (3, 4):
            neu = bytearray(lang)
            for c in range(k):
                neu[c::k] = (_mittel_filter if art_der_zeile == 3 else _paeth)(z[c::k], davor[c::k])
            z = bytes(neu)
        zeilen.append(z)
        davor = z
    if art != 3:
        return breite, hoehe, k, zeilen
    farben = [palette[c::3].ljust(256, b"\0") for c in range(3)]
    bunt = []
    for z in zeilen:
        neu = bytearray(breite * 3)
        for c in range(3):
            neu[c::3] = z.translate(farben[c])
        bunt.append(bytes(neu))
    return breite, hoehe, 3, bunt


def _mittel_filter(spalte, darueber):
    """Filter 3 des PNG für einen Kanal: das Mittel aus dem Punkt links und dem darüber."""
    links, raus = 0, bytearray()
    for v, o in zip(spalte, darueber):
        links = (v + (links + o >> 1)) & 255
        raus.append(links)
    return raus


def _paeth(spalte, darueber):
    """Filter 4 des PNG für einen Kanal: der Nachbar, der links + oben - schräg am nächsten liegt."""
    links = schraeg = 0
    raus = bytearray()
    for v, o in zip(spalte, darueber):
        a, b = o - schraeg, links - schraeg
        c = a + b
        a, b, c = (a if a >= 0 else -a), (b if b >= 0 else -b), (c if c >= 0 else -c)
        links = (v + (links if a <= b and a <= c else o if b <= c else schraeg)) & 255
        schraeg = o
        raus.append(links)
    return raus


def _halb(breite, hoehe, k, zeilen):
    """Je vier Punkte werden einer, ihr Mittel, höchstens eins daneben; gerechnet über ganze Zeilen."""
    schmal = breite // 2
    lang = schmal * k
    sieben = int.from_bytes(b"\x7f" * lang, "little")

    def mittel(a, b):
        return (a & b) + (((a ^ b) >> 1) & sieben)

    def paare(z):
        links, rechts = bytearray(lang), bytearray(lang)
        for c in range(k):
            links[c::k], rechts[c::k] = z[c:2 * lang:2 * k], z[c + k:2 * lang:2 * k]
        return mittel(int.from_bytes(links, "little"), int.from_bytes(rechts, "little"))
    return schmal, hoehe // 2, k, [mittel(paare(zeilen[y]), paare(zeilen[y + 1])).to_bytes(lang, "little")
                                   for y in range(0, hoehe - 1, 2)]


def _schreibe(breite, hoehe, k, zeilen):
    def stueck(name, inhalt):
        return struct.pack(">I", len(inhalt)) + name + inhalt + struct.pack(">I", zlib.crc32(name + inhalt))
    art = {1: 0, 2: 4, 3: 2, 4: 6}[k]
    return (PNG + stueck(b"IHDR", struct.pack(">IIBBBBB", breite, hoehe, 8, art, 0, 0, 0))
            + stueck(b"IDAT", zlib.compress(b"".join(b"\0" + z for z in zeilen), 6)) + stueck(b"IEND", b""))


def passend(daten, grenze=None):
    """(Bild, Maße, alte Maße) für die Bytes eines Bildes: unverändert, wenn es passt oder niemand seine Maße kennt;
    kleiner, wenn es ein PNG ist; Bild None, wenn es zu groß ist und sich hier nicht verkleinern lässt."""
    grenze = grenze or GRENZE
    alt = masse(daten)
    if alt is None or alt[0] * alt[1] <= grenze:
        return daten, alt, alt
    bild = None
    if daten.startswith(PNG) and alt[0] * alt[1] <= HOECHSTENS:
        try:
            bild = _lies(daten)
        except (struct.error, zlib.error, IndexError, ValueError):
            pass
    if bild is None:
        return None, None, alt
    while bild[0] * bild[1] > grenze:
        bild = _halb(*bild)
    return _schreibe(*bild), bild[:2], alt


def einpassen(nachrichten, gemerkt):
    """Macht die Bilder in nachrichten (die einer Anfrage an /chat/completions) passend, an Ort und Stelle; was zu groß
    bleibt, wird zu ZU_GROSS. gemerkt trägt das Ergebnis je Bild, denn jede Anfrage schickt das ganze Gespräch mit.
    Ergebnis: (ob sich etwas geändert hat, je neues Bild ein Satz für das Terminal)."""
    geaendert, saetze = False, []
    for n in nachrichten:
        if not isinstance(n, dict) or not isinstance(n.get("content"), list):
            continue
        for i, teil in enumerate(n["content"]):
            bild = teil.get("image_url") if isinstance(teil, dict) and teil.get("type") == "image_url" else None
            url = bild.get("url") if isinstance(bild, dict) else bild
            kopf = ADRESSE.match(url) if isinstance(url, str) else None
            if not kopf:
                continue
            wer = hashlib.sha256(url.encode("utf-8", "replace")).hexdigest()
            if wer not in gemerkt:
                if len(gemerkt) >= GEMERKT:
                    gemerkt.clear()
                gemerkt[wer], satz = _teil(teil, url, kopf)
                saetze += [satz] if satz else []
            if gemerkt[wer] is not None:
                n["content"][i], geaendert = gemerkt[wer], True
    return geaendert, saetze


def _teil(teil, url, kopf):
    """(was an die Stelle eines Bildes kommt, ein Satz dazu); (None, "") lässt es, wie es ist."""
    try:
        daten = base64.b64decode(url[kopf.end():], validate=False)
    except (binascii.Error, ValueError):
        return None, ""
    neu, da, alt = passend(daten)
    if neu is daten:
        return None, ""
    if neu is None:
        return ({"type": "text", "text": ZU_GROSS.format(breite=alt[0], hoehe=alt[1])},
                f"Ein Bild mit {alt[0]} × {alt[1]} Punkten ist zu groß für die Karte; der Berater sieht es nicht und "
                "bittet dich um ein Bildschirmfoto davon (Kit-BL-805).")
    url = "data:image/png;base64," + base64.b64encode(neu).decode("ascii")
    return ({**teil, "image_url": {**teil["image_url"], "url": url} if isinstance(teil["image_url"], dict) else url},
            f"Bild von {alt[0]} × {alt[1]} auf {da[0]} × {da[1]} Punkte verkleinert, so passt es auf die Karte "
            "(Kit-BL-805).")
