"""Änderungsblöcke aus der Antwort des Modells lesen und auf Dateien anwenden."""

import difflib
from dataclasses import dataclass, field
from pathlib import Path

MARKE_SEARCH = "<<<<<<< SEARCH"
MARKE_TRENNER = "======="
MARKE_REPLACE = ">>>>>>> REPLACE"
BOM = "﻿"


class Unbrauchbar(Exception):
    """Die Antwort ist als Änderung nicht brauchbar; der Text ist der Grund für das Modell."""


@dataclass
class Block:
    nummer: int
    pfad: str
    search: str
    replace: str


@dataclass
class Stand:
    """Was vor dem Anwenden war: Bytes jeder berührten Datei, neu angelegte Pfade und Ordner."""
    vorher: dict = field(default_factory=dict)
    neu: list = field(default_factory=list)
    ordner: list = field(default_factory=list)


def _teil(zeilen):
    return "".join(z + "\n" for z in zeilen)


def lies(antwort):
    """Die Blöcke der Antwort in ihrer Reihenfolge."""
    zeilen = (antwort or "").replace("\r\n", "\n").split("\n")
    bloecke = []
    pfad = None
    i = 0
    while i < len(zeilen):
        zeile = zeilen[i].strip()
        if zeile.startswith("datei:"):
            pfad = zeile[len("datei:"):].strip()
        elif zeile == MARKE_SEARCH:
            nummer = len(bloecke) + 1
            if pfad is None:
                raise Unbrauchbar(f"Block {nummer}: keine datei:-Zeile davor")
            such, ersatz, j = [], [], i + 1
            while j < len(zeilen) and zeilen[j].strip() != MARKE_TRENNER:
                such.append(zeilen[j])
                j += 1
            if j >= len(zeilen):
                raise Unbrauchbar(f"Block {nummer} ({pfad}): Block ohne Ende (Zeile {MARKE_TRENNER} fehlt)")
            j += 1
            while j < len(zeilen) and zeilen[j].strip() != MARKE_REPLACE:
                ersatz.append(zeilen[j])
                j += 1
            if j >= len(zeilen):
                raise Unbrauchbar(f"Block {nummer} ({pfad}): Block ohne Ende (Zeile {MARKE_REPLACE} fehlt)")
            bloecke.append(Block(nummer, pfad, _teil(such), _teil(ersatz)))
            i = j
        i += 1
    if not bloecke:
        raise Unbrauchbar("kein Änderungsblock in der Antwort")
    return bloecke


def _treffer(inhalt, such):
    """Anzahl der Fundstellen von `such` an einem Zeilenanfang (auch überlappende)."""
    n, pos = 0, inhalt.find(such)
    while pos != -1:
        if pos == 0 or inhalt[pos - 1] == "\n":
            n += 1
        pos = inhalt.find(such, pos + 1)
    return n


def _ersetze(inhalt, such, ersatz):
    pos = inhalt.find(such)
    while pos != -1:
        if pos == 0 or inhalt[pos - 1] == "\n":
            return inhalt[:pos] + ersatz + inhalt[pos + len(such):]
        pos = inhalt.find(such, pos + 1)
    raise AssertionError("Fundstelle verschwunden")


@dataclass
class _Datei:
    inhalt: str            # mit LF, ohne BOM, mit Zeilenende am Ende (außer leer)
    crlf: bool
    bom: bool
    zeilenende: bool       # hatte die Datei ein Zeilenende am Ende?
    neu: bool


def _lies_datei(wurzel, pfad, nummer):
    roh = (Path(wurzel) / pfad).read_bytes()
    try:
        text = roh.decode("utf-8")
    except UnicodeDecodeError:
        raise Unbrauchbar(f"Block {nummer} ({pfad}): Datei nicht als UTF-8 lesbar") from None
    bom = text.startswith(BOM)
    if bom:
        text = text[1:]
    crlf = "\r\n" in text
    if crlf and "\n" in text.replace("\r\n", ""):
        raise Unbrauchbar(f"Block {nummer} ({pfad}): gemischte Zeilenenden (LF und CRLF) in der Datei, "
                          "sie würde beim Schreiben vereinheitlicht")
    text = text.replace("\r\n", "\n")
    zeilenende = text.endswith("\n") or text == ""
    if not zeilenende:
        text += "\n"
    return _Datei(text, crlf, bom, zeilenende, False)


def _bytes(datei):
    text = datei.inhalt
    if not datei.zeilenende and text.endswith("\n"):
        text = text[:-1]
    if datei.crlf:
        text = text.replace("\n", "\r\n")
    if datei.bom:
        text = BOM + text
    return text.encode("utf-8")


def erste_abweichung(inhalt, such):
    """Die erste Zeile des SEARCH-Teils, die an der ähnlichsten Stelle der Datei anders steht (K27, Lücke aus K26).
    Ähnlichst heißt: Dort stimmen die meisten Zeilen des SEARCH-Teils, bei Gleichstand gilt die erste Stelle. Liefert
    (Nummer im SEARCH-Teil ab 1, Zeile im SEARCH-Teil, Nummer in der Datei ab 1, Zeile der Datei oder None hinter
    dem Dateiende) oder None, wenn an keiner Stelle ab Zeile 1 eine Zeile des SEARCH-Teils gleich steht; das gilt
    auch, wenn eine gleiche Zeile erst passen würde, begänne der SEARCH-Teil vor Zeile 1 (K29)."""
    zeilen = inhalt.split("\n")
    if zeilen and zeilen[-1] == "":
        zeilen = zeilen[:-1]
    teil = such.split("\n")
    if teil and teil[-1] == "":
        teil = teil[:-1]
    beste, treffer = None, 0
    for start in range(len(zeilen)):
        gleich = sum(1 for k, z in enumerate(teil) if start + k < len(zeilen) and zeilen[start + k] == z)
        if gleich > treffer:
            beste, treffer = start, gleich
    if beste is None:
        return None
    for k, z in enumerate(teil):
        dort = zeilen[beste + k] if beste + k < len(zeilen) else None
        if dort != z:
            return k + 1, z, beste + k + 1, dort
    return None


def abweichung_text(inhalt, such):
    """Der Grund für einen SEARCH-Teil, der nicht in der Datei steht (K27): mit der ersten abweichenden Zeile aus
    erste_abweichung, beide Zeilen in repr und auf 120 Zeichen gekürzt; ohne ähnliche Stelle nur der Satz."""
    gefunden = erste_abweichung(inhalt, such)
    if gefunden is None:
        return "SEARCH-Teil steht so nicht in der Datei"
    k, zeile, nr, dort = gefunden
    dort_text = "(Dateiende)" if dort is None else repr(dort[:120])
    return (f"SEARCH-Teil steht so nicht in der Datei; erste Abweichung in Zeile {k} des SEARCH-Teils: "
            f"{zeile[:120]!r}, in der Datei Zeile {nr}: {dort_text}")


def wende_an(wurzel, bloecke, aendern, neu):
    """Wendet alle Blöcke an, alles oder nichts; liefert den Stand von vorher."""
    wurzel = Path(wurzel)
    dateien = {}
    for block in bloecke:
        ort = f"Block {block.nummer} ({block.pfad})"
        if block.pfad not in aendern and block.pfad not in neu:
            raise Unbrauchbar(f"{ort}: Pfad nicht erlaubt")
        leer = not block.search.strip()
        datei = dateien.get(block.pfad)
        if leer:
            da = wurzel / block.pfad
            # Welle S134 (Kit-BL-831): In einer leeren Datei gibt es nichts zu suchen; jeder Versuch scheiterte hier
            if block.pfad not in neu and datei is None and da.is_file() and not da.read_bytes().strip():
                dateien[block.pfad] = _Datei(block.replace, False, False, True, False)
                continue
            if block.pfad not in neu:
                raise Unbrauchbar(f"{ort}: leerer SEARCH-Teil bei einer bestehenden Datei")
            if datei is not None:
                raise Unbrauchbar(f"{ort}: neue Datei schon angelegt")
            if (wurzel / block.pfad).exists():
                raise Unbrauchbar(f"{ort}: neue Datei schon angelegt (sie existiert)")
            dateien[block.pfad] = _Datei(block.replace, False, False, True, True)
            continue
        if datei is None:
            if not (wurzel / block.pfad).is_file():
                raise Unbrauchbar(f"{ort}: SEARCH-Teil steht so nicht in der Datei (die Datei gibt es nicht)")
            datei = dateien[block.pfad] = _lies_datei(wurzel, block.pfad, block.nummer)
        n = _treffer(datei.inhalt, block.search)
        if n == 0:
            raise Unbrauchbar(f"{ort}: {abweichung_text(datei.inhalt, block.search)}")
        if n > 1:
            raise Unbrauchbar(f"{ort}: SEARCH-Teil steht {n}-mal in der Datei, er muss genau einmal vorkommen")
        datei.inhalt = _ersetze(datei.inhalt, block.search, block.replace)

    stand = Stand()
    for pfad, datei in dateien.items():
        ziel = wurzel / pfad
        if datei.neu:
            stand.neu.append(pfad)
            fehlend = []
            ordner = ziel.parent
            while not ordner.exists():
                fehlend.append(ordner)
                ordner = ordner.parent
            stand.ordner.extend(str(o) for o in fehlend)
        else:
            stand.vorher[pfad] = ziel.read_bytes()
    try:
        for pfad, datei in dateien.items():
            ziel = wurzel / pfad
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_bytes(_bytes(datei))
    except OSError as fehler:
        zuruecksetzen(wurzel, stand)
        raise Unbrauchbar(f"Schreiben fehlgeschlagen: {fehler}") from None
    return stand


def zuruecksetzen(wurzel, stand):
    """Stellt die Bytes wieder her und löscht Neues."""
    wurzel = Path(wurzel)
    for pfad, inhalt in stand.vorher.items():
        (wurzel / pfad).write_bytes(inhalt)
    for pfad in stand.neu:
        try:
            (wurzel / pfad).unlink()
        except FileNotFoundError:
            pass
    for ordner in sorted(stand.ordner, key=len, reverse=True):
        try:
            Path(ordner).rmdir()
        except OSError:
            pass


def _zeilen(roh):
    return roh.decode("utf-8", errors="replace").splitlines(keepends=True)


def diff(wurzel, stand):
    """Unified Diff vorher gegen jetzt, für den Bericht."""
    wurzel = Path(wurzel)
    teile = []
    for pfad, vorher in stand.vorher.items():
        jetzt = (wurzel / pfad).read_bytes()
        teile.extend(difflib.unified_diff(_zeilen(vorher), _zeilen(jetzt),
                                          f"a/{pfad}", f"b/{pfad}"))
    for pfad in stand.neu:
        ziel = wurzel / pfad
        jetzt = ziel.read_bytes() if ziel.exists() else b""
        teile.extend(difflib.unified_diff([], _zeilen(jetzt), "/dev/null", f"b/{pfad}"))
    return "".join(z if z.endswith("\n") else z + "\n" for z in teile)
