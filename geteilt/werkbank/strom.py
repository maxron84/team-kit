"""Was das lokale Team an Strom kostet (Welle S91, Kit-BL-422; seit Welle S97 der ganze Rechner, Kit-BL-695), ohne
Modell.

Der Owner am 2026-12-11, wörtlich: „Mir fällt gerade ein, wie wird lokal abgerechnet? kWh? Wenn ja, Grundlage?“ und „Die
Kosten pro kWh sollen pro lokalem Projekt bestimmt werden, Standard sind 35 Cent.“ Am 2026-12-27: „Außerdem brauche ich
Hilfe bei der Kostenaufstellung des lokalen Teamkits, also die Energiekosten, wo finde ich diese?“ Am 2026-12-28:
„Außerdem auch noch die lokale Kostenermittlung bitte auf das ganze System ausweiten, nicht nur die GPU.“

- Die Grafikkarte ist gemessen: Jede NVIDIA-Karte zählt ihre Energie selbst (NVML, Millijoule seit dem Start des
  Treibers). Zählt sie nicht, fehlt die Zahl, und die Aufstellung sagt es.
- Der Prozessor ist gemessen, wo er es ohne Root-Rechte sagt, sonst aus seiner Auslastung gerechnet (prozessor.py).
- Der Rest ist gerechnet (rest_wh): die Grundlast für Mainboard, Speicher, Platten und Lüfter (einstellen grundlast,
  40 Watt) und der Verlust im Netzteil. An einem Messgerät an der Steckdose lässt sie sich einstellen (steckdose).
- Gezählt wird, solange das Kit arbeitet: ein Befehl der Werkbank von Anfang bis Ende (lauf), also auch die Tests und
  die App-Probe, und jede Antwort des Beraters (Gespraech). Die Zeit, in der der Rechner auf den Menschen wartet, nicht,
  und auch das Einrichten und die Updates des Kits nicht; das sagt die Aufstellung.
- Was der Berater für das alte Projekt unter legacy/ braucht, steht für sich (Welle S125, Kit-BL-790). Der Owner am
  2026-12-31: „Hinweis, in der folgenden Aufstellung fehlen in diesem Fall die Stromkosten für das extrahieren der legacy
  codebasis“. Sie steckten in den Gesprächen, und nichts sagte es. Das Holen selbst (legacy.py) braucht kein Modell und
  eine halbe Sekunde.
- Gebucht wird in Wh: Ein Lauf trägt es in seine Zeilen im Protokoll (karte_wh, karte_s, prozessor_wh; abholen) und
  was nach der letzten Zeile kommt nach <Notizordner>/stromverbrauch.jsonl, der Berater nach
  <Notizordner>/consultant/stromverbrauch.jsonl. Den Rest und die Cent rechnet erst die Aufstellung, mit dem Preis des
  Projekts (werkbank.toml, [benchmark] strompreis in Euro je kWh, Vorgabe 0,35).
"""

import contextlib
import ctypes
import functools
import json
import os
import re
import sys
import threading
import time
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

import einstellungen
import kitpfade
import prozessor

SCHALTER = "WERKBANK_STROMZAEHLER"  # leer: Karte und Prozessor; aus: keine Messung; sonst eine Datei (Tests): in der
#                                     ersten Zeile die Karte, in der zweiten der Prozessor, je in Millijoule
LAEUFT = "WERKBANK_STROM_LAEUFT"  # gesetzt, solange ein Befehl zählt; einer, den er startet, zählt nicht noch einmal
BIBLIOTHEKEN = ("nvml.dll",) if sys.platform == "win32" else ("libnvidia-ml.so.1",)
MJ_JE_WH = 3_600_000
DATEINAME = "stromverbrauch.jsonl"  # nicht strom: /strom/ hält unbrauchbare Antworten fest (K26)
GESPRAECHE = "Gespräche"
ALTES, ALTES_PROJEKT = "legacy", "Altes Projekt"  # die art einer Antwort dazu, und wie der Mensch es liest
WARTEN_KW = 0.1  # grob, was ein Rechner zieht, der nur wartet; nur für den Satz unter der Aufstellung
WIRKUNG = 0.9  # so viel von dem, was die Steckdose liefert, kommt hinter dem Netzteil an
SCHLUSS_AB_S = 1.0  # was ein Befehl nach seiner letzten Zeile noch zog, bucht er ab so vielen Sekunden
CENT_VON, CENT_BIS = 1, 1000
_KARTEN = {"geladen": False, "nvml": None, "griffe": []}
_OFFEN = {"wh": 0.0, "s": 0.0, "prozessor": None, "zaehlt": False, "quelle": ""}  # zaehlt: es gab schon eine Messung
_LAUFEND = {"zahl": 0, "messung": None}  # Welle S96: Blöcke, die gerade messen, und ihre eine Messung
_SPERRE = threading.RLock()


def _karten():
    """(NVML, Griffe der Karten), einmal je Prozess geladen; (None, []) ohne Treiber oder ohne Karte."""
    if not _KARTEN["geladen"]:
        _KARTEN["geladen"] = True
        for name in BIBLIOTHEKEN:
            try:
                nvml = ctypes.CDLL(name)
                anzahl = ctypes.c_uint()
                if nvml.nvmlInit_v2() or nvml.nvmlDeviceGetCount_v2(ctypes.byref(anzahl)):
                    continue
                griffe = []
                for i in range(anzahl.value):
                    griff = ctypes.c_void_p()
                    if not nvml.nvmlDeviceGetHandleByIndex_v2(i, ctypes.byref(griff)):
                        griffe.append(griff)
            except (OSError, AttributeError):
                continue
            _KARTEN["nvml"], _KARTEN["griffe"] = nvml, griffe
            break
    return _KARTEN["nvml"], _KARTEN["griffe"]


def zaehler():
    """Der Stand des Energiezählers aller NVIDIA-Karten zusammen, in Millijoule; None, wenn keine zählt."""
    schalter = (os.environ.get(SCHALTER) or "").strip()
    if schalter == "aus":
        return None
    if schalter:
        return _aus_datei(schalter, 0)
    nvml, griffe = _karten()
    summe, eine = 0, False
    for griff in griffe:
        stand = ctypes.c_ulonglong()
        try:
            if nvml.nvmlDeviceGetTotalEnergyConsumption(griff, ctypes.byref(stand)):
                continue
        except AttributeError:  # ein Treiber ohne diesen Zähler
            return None
        summe, eine = summe + stand.value, True
    return summe if eine else None


def _aus_datei(datei, zeile):
    """Der Stand in Zeile zeile der Datei aus SCHALTER; None, wenn dort keine Zahl steht."""
    try:
        return int(Path(datei).read_text(encoding="utf-8").split()[zeile])
    except (OSError, ValueError, IndexError):
        return None


def _prozessor(an):
    """Der Stand des Prozessors in Millijoule: mit an beginnt eine Messung, ohne endet sie. None ohne einen Zähler."""
    schalter = (os.environ.get(SCHALTER) or "").strip()
    if schalter == "aus":
        return None
    if schalter:
        return _aus_datei(schalter, 1)
    joule = prozessor.ZAEHLER.an() if an else prozessor.ZAEHLER.aus()
    return None if joule is None else joule * 1000


class Verbrauch(NamedTuple):
    """Was gemessen ist: die Karte in Wh, die Sekunden, der Prozessor in Wh; None, was niemand zählt."""
    karte_wh: float | None
    karte_s: float | None
    prozessor_wh: float | None


class Messung:
    """Die Energie der Karte und des Prozessors seit dem Anlegen."""

    def __init__(self):
        self.karte, self.prozessor, self.start = zaehler(), _prozessor(True), time.monotonic()

    def wert(self):
        """Verbrauch seit dem Anlegen, einmal zu lesen: Danach zählt der Prozessor für sie nicht mehr. Zählt die Karte
        nicht oder begann ihr Zähler neu, fehlt ihre Zahl."""
        dauer, karte, kern = time.monotonic() - self.start, zaehler(), _prozessor(False)

        def wh(anfang, ende):
            return None if anfang is None or ende is None or ende < anfang else (ende - anfang) / MJ_JE_WH
        return Verbrauch(wh(self.karte, karte), dauer, wh(self.prozessor, kern))


def _buchen(weiter):
    """Bucht, was die laufende Messung bis jetzt zählt; mit weiter beginnt sie von vorn. Nur unter _SPERRE."""
    messung, _LAUFEND["messung"] = _LAUFEND["messung"], None
    if messung is not None:
        wh, dauer, kern = messung.wert()
        if wh is not None:
            _OFFEN.update(wh=_OFFEN["wh"] + wh, s=_OFFEN["s"] + dauer, zaehlt=True)
            if kern is not None:
                _OFFEN["prozessor"] = (_OFFEN["prozessor"] or 0.0) + kern
    if weiter:
        _LAUFEND["messung"] = Messung()


@contextlib.contextmanager
def messen():
    """Zählt die Energie des Blocks zu dem, was abholen das nächste Mal liefert, auch wenn der Block mit einem Fehler
    endet: Der Strom ist dann trotzdem verbraucht. Überschneiden sich mehrere Blöcke (Anfragen zugleich, Welle S96,
    Kit-BL-694), zählt die gemeinsame Zeit einmal."""
    with _SPERRE:
        if not _LAUFEND["zahl"]:
            _LAUFEND["messung"] = Messung()
        _LAUFEND["zahl"] += 1
    try:
        yield
    finally:
        with _SPERRE:
            _LAUFEND["zahl"] -= 1
            if not _LAUFEND["zahl"]:
                _buchen(False)


def offen():
    """Was seit dem letzten abholen gemessen wurde, als Verbrauch; lauter None, solange dieser Prozess noch nichts
    gemessen hat. Läuft gerade eine Messung (ein Befehl, eine Anfrage im Voraus), zählt sie bis hier mit."""
    with _SPERRE:
        if _LAUFEND["zahl"]:
            _buchen(True)
        if not _OFFEN["zaehlt"]:
            return Verbrauch(None, None, None)
        kern = _OFFEN["prozessor"]
        return Verbrauch(round(_OFFEN["wh"], 4), round(_OFFEN["s"], 2), None if kern is None else round(kern, 4))


def abholen(quelle=None):
    """Wie offen, danach beginnt die Summe von vorn: Jede Messung steht in genau einer Zeile des Protokolls. Schreibt
    ein Lauf mehrere Zeilen auf einmal (bau, je Versuch eine), trägt die erste alles und die anderen 0. quelle ist die
    der Zeile; zu ihr gehört, was der Befehl danach noch braucht (lauf)."""
    with _SPERRE:
        werte = offen()
        _OFFEN.update(wh=0.0, s=0.0, prozessor=None if _OFFEN["prozessor"] is None else 0.0,
                      quelle=quelle or _OFFEN["quelle"])
    return werte


@contextlib.contextmanager
def lauf(wurzel, art):
    """Ein Befehl der Werkbank im Projekt unter wurzel, der von Anfang bis Ende zählt (Welle S97, Kit-BL-695), auch was
    er an Tests fährt. Was nach seiner letzten Zeile im Protokoll kommt, und den ganzen Verbrauch eines Befehls ohne
    eine, bucht er am Ende nach <Notizordner>/stromverbrauch.jsonl, wenn es den Ordner gibt. Startet er selbst einen
    Befehl der Werkbank, zählt der nicht noch einmal (LAEUFT)."""
    if os.environ.get(LAEUFT) or zaehler() is None:
        yield
        return
    os.environ[LAEUFT] = "1"
    try:
        with messen():
            yield
    finally:
        os.environ.pop(LAEUFT, None)
        quelle, werte = _OFFEN["quelle"], abholen()
        if werte.karte_wh is not None and werte.karte_s >= SCHLUSS_AB_S and notizen(wurzel).is_dir():
            _schreiben(notizen(wurzel) / DATEINAME, {"art": art, "quelle": quelle}, werte)


def _schreiben(datei, kopf, werte):
    """Hängt eine Zeile mit Zeit, kopf und dem Verbrauch werte an; ein Fehler dabei hält niemanden auf."""
    zeile = {"zeit": datetime.now().astimezone().isoformat(timespec="seconds"), **kopf,
             **{name: wert if wert is None else round(wert, 4) for name, wert in werte._asdict().items()}}
    try:
        datei.parent.mkdir(parents=True, exist_ok=True)
        with open(datei, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(zeile, ensure_ascii=False) + "\n")
    except OSError as fehler:
        sys.stderr.write(f"[strom] nicht gebucht: {fehler}\n")


def hier(url):
    """Ob die Adresse auf diesen Rechner zeigt; nur dann ist es diese Karte, die rechnet."""
    try:
        return (urllib.parse.urlsplit(str(url)).hostname or "") in ("127.0.0.1", "localhost", "::1")
    except ValueError:
        return False


def gezaehlt(funktion):
    """Für lmrest.auftrag: Jede Anfrage an ein Modell auf diesem Rechner wird gemessen; mit schluessel geht sie zu
    OpenRouter, dort rechnet nicht diese Karte."""
    @functools.wraps(funktion)
    def mit(url, *args, **werte):
        if werte.get("schluessel") or not hier(url):
            return funktion(url, *args, **werte)
        with messen():
            return funktion(url, *args, **werte)
    return mit


class Gespraech:
    """Die Antworten des Beraters: je Antwort eine Zeile in <Notizordner>/consultant/stromverbrauch.jsonl, ihre art ist
    legacy, wenn es um das alte Projekt ging (Welle S125, Kit-BL-790), sonst gespraech. Überschneiden sich zwei
    Anfragen, zählen sie zusammen einmal; die letzte schreibt. Ein Fehler beim Schreiben hält kein Gespräch auf."""

    def __init__(self, ordner):
        self.datei = Path(ordner) / "consultant" / DATEINAME
        self.sperre, self.laufen, self.messung, self.altes = threading.Lock(), 0, None, False

    def rein(self):
        with self.sperre:
            if not self.laufen:
                self.messung = Messung()
            self.laufen += 1

    def raus(self, altes=False):
        with self.sperre:
            self.laufen -= 1
            self.altes = self.altes or altes
            if self.laufen or self.messung is None:
                return
            werte, self.messung = self.messung.wert(), None
            art, self.altes = ALTES if self.altes else "gespraech", False
            if werte.karte_wh is not None:
                _schreiben(self.datei, {"art": art}, werte)


# --- Aufstellung ------------------------------------------------------------------------------------------------------

_KASKADE = re.compile(r"(?:^|/)team-kaskade-(\d+)-")
ARBEIT = (("plan", "Planen"), ("aushaertung", "Tests schreiben"), ("bau", "Bauen"), ("fix", "Fehler beheben"),
          ("frank", "Fehler beheben"), ("frankfix", "Fehler beheben"), ("doppel", "Fehler beheben"),
          ("harry", "Prüfen"), ("marv", "Prüfen"), ("durchsicht", "Prüfen"), ("axel", "Ursachen suchen"),
          ("abschluss", "Abschluss"), ("probe", "Proben"), ("absturzprobe", "Proben"), ("suite", "Tests fahren"),
          ("spezialist", "Entwürfe zeichnen"))


def _zeilen(pfad):
    """Die lesbaren Zeilen einer JSONL-Datei als dict; ohne Datei leer."""
    try:
        text = Path(pfad).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    zeilen = []
    for zeile in text.split("\n"):
        try:
            wert = json.loads(zeile)
        except ValueError:
            continue
        if isinstance(wert, dict):
            zeilen.append(wert)
    return zeilen


def _zahl(wert):
    return float(wert) if isinstance(wert, (int, float)) and not isinstance(wert, bool) else 0.0


def _arbeit(eintrag):
    """Wofür eine Zeile des Protokolls steht: ein Bau unter <Plan-Ordner>/frank/ behebt einen Fehler."""
    art = str(eintrag.get("art") or "")
    if art == "bau" and "/frank/" in str(eintrag.get("quelle") or ""):
        art = "fix"
    return dict(ARBEIT).get(art, "Sonstiges")


def _gemessen(eintrag):
    return isinstance(eintrag.get("karte_wh"), (int, float))


def _nur_karte(eintrag):
    """Eine Zeile von vor Welle S97, oder niemand zählt den Prozessor."""
    return _gemessen(eintrag) and not isinstance(eintrag.get("prozessor_wh"), (int, float))


def rest_wh(karte_wh, prozessor_wh, sekunden):
    """Was außer Karte und Prozessor dazukommt, an der Steckdose: die Grundlast (einstellen grundlast) und der
    Verlust im Netzteil über allem."""
    grundlast = einstellungen.geltend()[0]["grundlast"] * sekunden / 3600
    return (karte_wh + prozessor_wh + grundlast) / WIRKUNG - karte_wh - prozessor_wh


def teile(eintraege):
    """{"karte", "prozessor", "rest"} in Wh über die gemessenen Zeilen; bei einer nur mit der Karte zählt nur sie."""
    werte = {"karte": 0.0, "prozessor": 0.0, "rest": 0.0}
    for e in filter(_gemessen, eintraege):
        werte["karte"] += _zahl(e["karte_wh"])
        if not _nur_karte(e):
            werte["prozessor"] += _zahl(e["prozessor_wh"])
            werte["rest"] += rest_wh(_zahl(e["karte_wh"]), _zahl(e["prozessor_wh"]), _zahl(e.get("karte_s")))
    return werte


def summe(eintraege):
    """(Wh des ganzen Rechners, Sekunden) über die gemessenen Zeilen; (None, 0.0), wenn keine gemessen ist."""
    gemessen = [e for e in eintraege if _gemessen(e)]
    if not gemessen:
        return None, 0.0
    return sum(teile(gemessen).values()), sum(_zahl(e.get("karte_s")) for e in gemessen)


def eintraege_lesen(wurzel):
    """Die Zeilen des Protokolls und dazwischen, der Zeit nach, was die Befehle nach ihrer letzten Zeile brauchten."""
    zeilen = _zeilen(notizen(wurzel) / "protokoll.jsonl")
    for schluss in _zeilen(notizen(wurzel) / DATEINAME):
        stelle = next((i for i in range(len(zeilen), 0, -1) if _zeit(zeilen[i - 1]) <= _zeit(schluss)), 0)
        zeilen.insert(stelle, schluss)
    return zeilen


def _zeit(eintrag):
    try:
        return datetime.fromisoformat(str(eintrag.get("zeit"))).timestamp()
    except ValueError:
        return 0.0


ENTWUERFE = float("inf")  # der Schlüssel in je_kaskade für Entwürfe, zu denen noch keine Kaskade da ist


def je_kaskade(eintraege):
    """Die Zeilen des Protokolls je Kaskade als {Nummer: [Zeilen]}. Eine Zeile ohne Nummer (ein Fix von Frank, eine
    Akte) gehört zur Kaskade, die zuletzt genannt wurde; vor der ersten zählt sie unter 0. Entwürfe entstehen, bevor der
    Auftrag steht: Sie gehören zur nächsten, die genannt wird, bis dahin unter ENTWUERFE (Welle S135, Kit-BL-824)."""
    gruppen, zuletzt, davor = {}, 0, []
    for eintrag in eintraege:
        if eintrag.get("art") == "spezialist":
            davor.append(eintrag)
            continue
        treffer = _KASKADE.search(str(eintrag.get("quelle") or ""))
        if treffer:
            zuletzt = int(treffer.group(1))
            gruppen.setdefault(zuletzt, []).extend(davor)
            davor = []
        gruppen.setdefault(zuletzt, []).append(eintrag)
    return {**gruppen, ENTWUERFE: davor} if davor else gruppen


def notizen(wurzel):
    """Der Notizordner des Projekts unter wurzel (WERKBANK_NOTIZEN, Vorgabe notizen)."""
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
    return ordner if ordner.is_absolute() else Path(wurzel) / ordner


def _komma(zahl, stellen):
    return f"{zahl:.{stellen}f}".replace(".", ",")


def dauer_text(sekunden):
    minuten = round(sekunden / 60)
    if minuten < 1:
        return f"{sekunden:.0f} s"
    return f"{minuten} min" if minuten < 60 else f"{minuten // 60} h {minuten % 60:02d} min"


def kwh_text(wh):
    kwh = wh / 1000
    return f"{_komma(kwh, 2 if kwh >= 0.1 else 3)} kWh"


def kosten_text(wh, preis):
    """Was wh bei preis (Euro je kWh) kostet: unter einem Euro in Cent mit einer Stelle, sonst in Euro."""
    cent = wh / 1000 * preis * 100
    return f"{_komma(cent, 1)} Cent" if cent < 99.95 else f"{_komma(cent / 100, 2)} Euro"


def preis_text(preis):
    return f"{_komma(preis * 100, 2).rstrip('0').rstrip(',')} Cent"


def satz(eintraege, preis):
    """Ein Satz über die Zeilen eines Laufs oder einer Kaskade, etwa „0,18 kWh, rund 6,3 Cent für den ganzen Rechner,
    davon 4,9 Cent für die Grafikkarte“; leer, wenn nichts gemessen ist."""
    wh, _ = summe(eintraege)
    if wh is None:
        return ""
    if any(_nur_karte(e) for e in eintraege):
        return f"{kwh_text(wh)}, rund {kosten_text(wh, preis)} (nur die Grafikkarte)"
    return (f"{kwh_text(wh)}, rund {kosten_text(wh, preis)} für den ganzen Rechner, davon "
            f"{kosten_text(teile(eintraege)['karte'], preis)} für die Grafikkarte")


def commitzeile():
    """Was dieser Befehl seit dem letzten abholen brauchte, für den Commit eines Baus; leer ohne Messung."""
    werte = offen()
    if werte.karte_wh is None:
        return ""
    if werte.prozessor_wh is None:
        return f"{werte.karte_wh:.2f} Wh (nur die Karte)"
    return f"{summe([werte._asdict()])[0]:.2f} Wh (der ganze Rechner, die Karte davon {werte.karte_wh:.2f} Wh)"


def satz_kaskade(wurzel, nummer):
    """satz für die Kaskade nummer im Projekt unter wurzel, mit seinem Preis; leer ohne Messung oder wenn werkbank.toml
    nicht in Ordnung ist (das sagt der Befehl strom selbst)."""
    eintraege = je_kaskade(eintraege_lesen(wurzel)).get(nummer, [])
    if summe(eintraege)[0] is None:
        return ""
    import benchmark  # spät, wie in preis
    try:
        return satz(eintraege, preis(wurzel))
    except benchmark.BenchmarkFalsch:
        return ""


def _tabelle(zeilen):
    """Die Zeilen (Was, Zeit, Strom, Kosten) als Text in Spalten; die erste ist der Kopf."""
    breiten = [max(len(z[i]) for z in zeilen) for i in range(4)]
    return "\n".join((z[0].ljust(breiten[0]) + "".join("   " + z[i].rjust(breiten[i]) for i in range(1, 4))).rstrip()
                     for z in zeilen)


def _woher(eintraege, preis):
    """Der Satz, welcher Teil des Rechners den Strom brauchte und woher die Zahl kommt; dazu einer, wenn Zeilen nur die
    Karte zählen."""
    alt = sum(1 for e in eintraege if _nur_karte(e))
    werte, saetze = teile(eintraege), []
    if alt < sum(1 for e in eintraege if _gemessen(e)):
        art = prozessor.ZAEHLER.art() if (os.environ.get(SCHALTER) or "") == "" else prozessor.GEMESSEN
        kern = "gemessen" if art == prozessor.GEMESSEN else "aus seiner Auslastung gerechnet"
        grundlast = einstellungen.geltend()[0]["grundlast"]
        karte_c, kern_c, rest_c = (kosten_text(werte[teil], preis) for teil in ("karte", "prozessor", "rest"))
        saetze.append(f"Woher: Grafikkarte {karte_c} (gemessen), Prozessor {kern_c} ({kern}), der Rest {rest_c} "
                      f"(gerechnet: {grundlast} Watt für Mainboard, Speicher und Lüfter, dazu "
                      f"{round(100 - 100 * WIRKUNG)} % Verlust im Netzteil).")
    if alt:
        saetze.append(f"Nur die Grafikkarte {'zählt 1 Eintrag' if alt == 1 else f'zählen {alt} Einträge'}: von vor "
                      "Welle S97, oder den Prozessor zählt hier niemand.")
    return saetze


def aufstellung(wurzel, preis):
    """Die Aufstellung des Projekts unter wurzel als Text: je Kaskade, für das alte Projekt und für die Gespräche Zeit,
    Strom und Kosten, die Summe, wofür der Strom ging und welcher Teil des Rechners ihn brauchte, was fehlt und wo der
    Preis steht."""
    eintraege = eintraege_lesen(wurzel)
    antworten = _zeilen(notizen(wurzel) / "consultant" / DATEINAME)
    altes = [e for e in antworten if e.get("art") == ALTES]
    gespraeche = [e for e in antworten if e.get("art") != ALTES]
    kopf = f"Strom dieses Projekts, der ganze Rechner; 1 kWh kostet {preis_text(preis)}."
    gruppen = [("Neue Entwürfe" if n == ENTWUERFE else f"Kaskade {n}" if n else "Ohne Kaskade", g)
               for n, g in sorted(je_kaskade(eintraege).items())]
    gruppen += [(ALTES_PROJEKT, altes), (GESPRAECHE, gespraeche)]
    zeilen, alle = [("", "Zeit", "Strom", "Kosten")], []
    for name, gruppe in gruppen:
        wh, sekunden = summe(gruppe)
        if wh is not None:
            zeilen.append((name, dauer_text(sekunden), kwh_text(wh), kosten_text(wh, preis)))
            alle += gruppe
    ohne = sum(1 for e in eintraege if e.get("modell") and not str(e["modell"]).startswith("openrouter/")
               and _zahl(e.get("sekunden")) and not _gemessen(e))
    text = [kopf, ""]
    gesamt, sekunden = summe(alle)
    if gesamt is None:
        text.append("Noch ist nichts gemessen." if not ohne else "Zu keinem Lauf liegt eine Messung vor.")
    else:
        zeilen.append(("Zusammen", dauer_text(sekunden), kwh_text(gesamt), kosten_text(gesamt, preis)))
        text += [_tabelle(zeilen), ""]
        arbeit = {}
        for name, eintrag in ([(_arbeit(e), e) for e in eintraege] + [(ALTES_PROJEKT, e) for e in altes]
                              + [(GESPRAECHE, e) for e in gespraeche]):
            if _gemessen(eintrag):
                arbeit[name] = arbeit.get(name, 0.0) + summe([eintrag])[0]
        text.append("Wofür: " + ", ".join(f"{name} {kosten_text(wh, preis)}" for name, wh in
                                          sorted(arbeit.items(), key=lambda paar: -paar[1])) + ".")
        text += _woher(alle, preis)
    if ohne:
        wie_viele = "1 Lauf. Er ist" if ohne == 1 else f"{ohne} Läufe. Sie sind"
        text.append(f"Nicht gemessen: {wie_viele} älter als die Messung (Welle S91), oder die Karte zählt ihren Strom "
                    "nicht, oder das Modell läuft auf einem anderen Rechner.")
    if kitpfade.altes_projekt(wurzel) and any(_gemessen(e) and "art" not in e for e in gespraeche):
        text.append("In den Gesprächen steckt auch, was der Berater vor Welle S125 für das alte Projekt brauchte; seitdem "
                    "steht es für sich.")
    text.append("Nicht dabei: der Bildschirm, das Einrichten und die Updates des Kits, und die Zeit, in der der Rechner "
                "auf dich wartet; dann braucht er grob "
                f"{_komma(WARTEN_KW, 1)} kWh je Stunde, das sind rund {kosten_text(WARTEN_KW * 1000, preis)}.")
    text.append("Dein Strom kostet etwas anderes? Sag dem Berater: „Mein Strom kostet 31 Cent.“ Von Hand: "
                f"{kitpfade.PYTHON} team/werkbank/werkbank.py strom 31")
    return "\n".join(text)


def preis(wurzel):
    """Der Preis des Projekts in Euro je kWh; die Datei prüft benchmark.strompreis (BenchmarkFalsch)."""
    import benchmark  # spät: benchmark zieht den Stresstest und die Steuerung von LM Studio nach sich
    return benchmark.strompreis(wurzel)


def preis_setzen(wurzel, angabe):
    """Schreibt den Preis angabe (Cent je kWh, etwa „31“, „31,5“ oder „31 Cent“) nach werkbank.toml, [benchmark]
    strompreis, und lässt alles andere stehen. Liefert den Preis in Euro; ValueError mit einem Satz für den Menschen."""
    treffer = re.fullmatch(r"(\d{1,4})(?:[.,](\d{1,2}))?(?:\s*(?:ct|cent))?", " ".join(str(angabe).split()).lower())
    cent = float(f"{treffer.group(1)}.{treffer.group(2) or 0}") if treffer else 0
    if not CENT_VON <= cent <= CENT_BIS:
        raise ValueError(f"„{angabe}“ ist kein Preis: erlaubt sind {CENT_VON} bis {CENT_BIS} Cent je kWh, etwa 31 oder "
                         "31,5")
    pfad = Path(wurzel) / "werkbank.toml"
    if not pfad.is_file():
        raise ValueError("werkbank.toml fehlt; ruf den Befehl aus der Wurzel des Projekts auf")
    neu = f"strompreis = {round(cent / 100, 4)!r}"
    zeilen = pfad.read_text(encoding="utf-8-sig").split("\n")
    kopf = next((i for i, z in enumerate(zeilen) if re.fullmatch(r"\[benchmark\]\s*(?:#.*)?", z.strip())), None)
    if kopf is None:
        while zeilen and not zeilen[-1].strip():
            zeilen.pop()
        zeilen += ["", "[benchmark]", neu, ""]
    else:
        ende = next((i for i in range(kopf + 1, len(zeilen)) if zeilen[i].lstrip().startswith("[")), len(zeilen))
        stelle = next((i for i in range(kopf + 1, ende) if re.match(r"\s*strompreis\s*=", zeilen[i])), None)
        if stelle is None:
            zeilen.insert(kopf + 1, neu)
        else:
            zeilen[stelle] = neu
    pfad.write_text("\n".join(zeilen), encoding="utf-8", newline="\n")
    return cent / 100


def _ruhe():
    """(Karte, Prozessor) in Watt, wenn der Rechner nichts tut: Gleich nach einer Antwort des Beraters zieht die Karte
    noch mehr, darum misst es je 3 s, bis es nicht mehr sinkt, höchstens 24 s (Cline wartet 30). None ohne Zähler."""
    beste = None
    for _ in range(8):
        messung = Messung()
        time.sleep(3)
        karte, sekunden, kern = messung.wert()
        if karte is None or kern is None:
            return None
        jetzt = (karte * 3600 / sekunden, kern * 3600 / sekunden)
        if beste is not None and sum(jetzt) > sum(beste) - 2:
            return min(beste, jetzt, key=sum)
        beste = jetzt
    return beste


def steckdose(angabe):
    """Stellt die Grundlast dieses Rechners nach einem Messgerät an der Steckdose ein, das angabe Watt zeigt („85“ oder
    „85 Watt“), wenn nichts läuft: was davon hinter dem Netzteil ankommt, ohne das, was Karte und Prozessor in Ruhe
    ziehen. Liefert den Satz für den Menschen; ValueError mit einem Satz, wenn es nicht passt."""
    treffer = re.fullmatch(r"(\d{1,4})(?:[.,]\d+)?(?:\s*(?:w|watt))?", " ".join(str(angabe).split()).lower())
    if not treffer:
        raise ValueError(f"„{angabe}“ ist keine Leistung: Schreib, wie viel Watt das Messgerät zeigt, etwa 85")
    ruhe = _ruhe()
    if ruhe is None:
        raise ValueError("Karte oder Prozessor zählt hier niemand; die Grundlast von Hand: werkbank.py einstellen "
                         "grundlast=<Watt>")
    grundlast = round(int(treffer.group(1)) * WIRKUNG - sum(ruhe))
    if grundlast < 0:
        raise ValueError(f"{treffer.group(1)} Watt passen nicht: Karte und Prozessor ziehen gerade schon "
                         f"{sum(ruhe):.0f} Watt. Hängt der ganze Rechner an dem Messgerät, und läuft gerade nichts?")
    einstellungen.setzen([f"grundlast={grundlast}"])
    return (f"Gilt ab jetzt auf diesem Rechner: In Ruhe ziehen die Karte {ruhe[0]:.0f} und der Prozessor {ruhe[1]:.0f} "
            f"Watt, für den Rest bleiben {grundlast} Watt (werkbank.py einstellen, grundlast).")


def main(werte, wurzel):
    """werkbank.py strom [<Cent je kWh> | steckdose <Watt>]: die Aufstellung; mit einer Zahl vorher der neue Preis."""
    import benchmark  # spät, wie in preis
    try:
        if werte and werte[0].lower() == "steckdose":
            print(steckdose(" ".join(werte[1:])))
            return 0
        if werte:
            neu = preis_setzen(wurzel, " ".join(werte))
            print(f"Gilt ab jetzt für dieses Projekt: {preis_text(neu)} je kWh (werkbank.toml, [benchmark] "
                  "strompreis). Committe werkbank.toml.\n")
        print(aufstellung(wurzel, preis(wurzel)))
    except (ValueError, benchmark.BenchmarkFalsch) as fehler:
        print(f"strom: {fehler}", file=sys.stderr)
        return 3
    return 0
