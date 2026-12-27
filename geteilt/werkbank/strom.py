"""Was das lokale Modell an Strom kostet (Welle S91, Kit-BL-422), ohne Modell.

Der Owner am 2026-12-11, wörtlich: „Mir fällt gerade ein, wie wird lokal abgerechnet? kWh? Wenn ja, Grundlage?“ und „Die
Kosten pro kWh sollen pro lokalem Projekt bestimmt werden, Standard sind 35 Cent.“ Am 2026-12-27: „Außerdem brauche ich
Hilfe bei der Kostenaufstellung des lokalen Teamkits, also die Energiekosten, wo finde ich diese?“

- Gemessen wird die Grafikkarte: Jede NVIDIA-Karte zählt ihre Energie selbst (NVML, Millijoule seit dem Start des
  Treibers). Jede Anfrage an ein Modell auf diesem Rechner und jedes Laden liest den Zähler davor und danach (messen);
  geraten wird nichts. Zählt die Karte nicht, fehlt die Zahl, und die Aufstellung sagt es.
- Gebucht wird in Wh: Ein Lauf der Werkbank trägt es in seine Zeile im Protokoll (karte_wh, karte_s, abholen), ein
  Gespräch mit dem Berater in <Notizordner>/consultant/stromverbrauch.jsonl (Gespraech). Cent rechnet erst die
  Aufstellung, mit dem Preis des Projekts (werkbank.toml, [benchmark] strompreis in Euro je kWh, Vorgabe 0,35).
- Der Rest des Rechners zählt nicht mit; das sagt jede Ausgabe.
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

SCHALTER = "WERKBANK_STROMZAEHLER"  # leer: die Karte; aus: keine Messung; sonst eine Datei mit dem Stand (Tests)
BIBLIOTHEKEN = ("nvml.dll",) if sys.platform == "win32" else ("libnvidia-ml.so.1",)
MJ_JE_WH = 3_600_000
DATEINAME = "stromverbrauch.jsonl"  # nicht strom: /strom/ hält unbrauchbare Antworten fest (K26)
GESPRAECHE = "Gespräche"
REST_KW = 0.1  # grob, was der Rest eines Rechners mit Bildschirm zieht; nur für den Satz unter der Aufstellung
CENT_VON, CENT_BIS = 1, 1000
_KARTEN = {"geladen": False, "nvml": None, "griffe": []}
_OFFEN = {"wh": 0.0, "s": 0.0, "zaehlt": False}  # zaehlt: in diesem Prozess war schon eine Messung da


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
        try:
            return int(Path(schalter).read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            return None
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


class Messung:
    """Die Energie der Karte seit dem Anlegen."""

    def __init__(self):
        self.stand, self.start = zaehler(), time.monotonic()

    def wert(self):
        """(Wh, Sekunden) seit dem Anlegen; (None, Sekunden), wenn die Karte nicht zählt oder der Zähler neu begann."""
        dauer, jetzt = time.monotonic() - self.start, zaehler()
        if self.stand is None or jetzt is None or jetzt < self.stand:
            return None, dauer
        return (jetzt - self.stand) / MJ_JE_WH, dauer


@contextlib.contextmanager
def messen():
    """Zählt die Energie des Blocks zu dem, was abholen das nächste Mal liefert, auch wenn der Block mit einem Fehler
    endet: Der Strom ist dann trotzdem verbraucht."""
    messung = Messung()
    try:
        yield
    finally:
        wh, dauer = messung.wert()
        if wh is not None:
            _OFFEN.update(wh=_OFFEN["wh"] + wh, s=_OFFEN["s"] + dauer, zaehlt=True)


def offen():
    """Was seit dem letzten abholen gemessen wurde, als (Wh, Sekunden); (None, None), solange dieser Prozess noch
    nichts gemessen hat."""
    return (round(_OFFEN["wh"], 4), round(_OFFEN["s"], 2)) if _OFFEN["zaehlt"] else (None, None)


def abholen():
    """Wie offen, danach beginnt die Summe von vorn: Jede Messung steht in genau einer Zeile des Protokolls. Schreibt
    ein Lauf mehrere Zeilen auf einmal (bau, je Versuch eine), trägt die erste alles und die anderen 0."""
    werte = offen()
    _OFFEN.update(wh=0.0, s=0.0)
    return werte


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
    """Die Antworten des Beraters: je Antwort eine Zeile in <Notizordner>/consultant/stromverbrauch.jsonl. Überschneiden
    sich zwei Anfragen, zählen sie zusammen einmal; die letzte schreibt. Ein Fehler beim Schreiben hält kein Gespräch
    auf."""

    def __init__(self, ordner):
        self.datei = Path(ordner) / "consultant" / DATEINAME
        self.sperre, self.laufen, self.messung = threading.Lock(), 0, None

    def rein(self):
        with self.sperre:
            if not self.laufen:
                self.messung = Messung()
            self.laufen += 1

    def raus(self):
        with self.sperre:
            self.laufen -= 1
            if self.laufen or self.messung is None:
                return
            wh, dauer = self.messung.wert()
            self.messung = None
            if wh is None:
                return
            zeile = {"zeit": datetime.now().astimezone().isoformat(timespec="seconds"), "karte_wh": round(wh, 4),
                     "karte_s": round(dauer, 2)}
            try:
                self.datei.parent.mkdir(parents=True, exist_ok=True)
                with open(self.datei, "a", encoding="utf-8", newline="\n") as datei:
                    datei.write(json.dumps(zeile) + "\n")
            except OSError as fehler:
                sys.stderr.write(f"[strom] nicht gebucht: {fehler}\n")


# --- Aufstellung ------------------------------------------------------------------------------------------------------

_KASKADE = re.compile(r"(?:^|/)team-kaskade-(\d+)-")
ARBEIT = (("plan", "Planen"), ("aushaertung", "Tests schreiben"), ("bau", "Bauen"), ("fix", "Fehler beheben"),
          ("harry", "Prüfen"), ("marv", "Prüfen"), ("durchsicht", "Prüfen"), ("axel", "Ursachen suchen"),
          ("abschluss", "Abschluss"), ("probe", "Proben"))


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


def summe(eintraege):
    """(Wh, Sekunden) über die gemessenen Zeilen; (None, 0.0), wenn keine gemessen ist."""
    gemessen = [e for e in eintraege if isinstance(e.get("karte_wh"), (int, float))]
    if not gemessen:
        return None, 0.0
    return sum(_zahl(e["karte_wh"]) for e in gemessen), sum(_zahl(e.get("karte_s")) for e in gemessen)


def je_kaskade(eintraege):
    """Die Zeilen des Protokolls je Kaskade als {Nummer: [Zeilen]}. Eine Zeile ohne Nummer (ein Fix von Frank, eine
    Akte) gehört zur Kaskade, die zuletzt genannt wurde; vor der ersten zählt sie unter 0."""
    gruppen, zuletzt = {}, 0
    for eintrag in eintraege:
        treffer = _KASKADE.search(str(eintrag.get("quelle") or ""))
        if treffer:
            zuletzt = int(treffer.group(1))
        gruppen.setdefault(zuletzt, []).append(eintrag)
    return gruppen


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
    """Ein Satz über die Zeilen eines Laufs oder einer Kaskade, etwa „0,18 kWh, rund 6,3 Cent (nur die Grafikkarte)“;
    leer, wenn nichts gemessen ist."""
    wh, _ = summe(eintraege)
    return "" if wh is None else f"{kwh_text(wh)}, rund {kosten_text(wh, preis)} (nur die Grafikkarte)"


def satz_kaskade(wurzel, nummer):
    """satz für die Kaskade nummer im Projekt unter wurzel, mit seinem Preis; leer ohne Messung oder wenn werkbank.toml
    nicht in Ordnung ist (das sagt der Befehl strom selbst)."""
    eintraege = je_kaskade(_zeilen(notizen(wurzel) / "protokoll.jsonl")).get(nummer, [])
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


def aufstellung(wurzel, preis):
    """Die Aufstellung des Projekts unter wurzel als Text: je Kaskade und für die Gespräche Zeit, Strom und Kosten, die
    Summe, wofür der Strom ging, was nicht gemessen ist und wo der Preis steht."""
    ordner = notizen(wurzel)
    eintraege = _zeilen(ordner / "protokoll.jsonl")
    gespraeche = _zeilen(ordner / "consultant" / DATEINAME)
    kopf = f"Strom dieses Projekts, gemessen an der Grafikkarte; 1 kWh kostet {preis_text(preis)}."
    teile = [(f"Kaskade {n}" if n else "Ohne Kaskade", gruppe) for n, gruppe in sorted(je_kaskade(eintraege).items())]
    teile.append((GESPRAECHE, gespraeche))
    zeilen, alle = [("", "Zeit", "Strom", "Kosten")], []
    for name, gruppe in teile:
        wh, sekunden = summe(gruppe)
        if wh is not None:
            zeilen.append((name, dauer_text(sekunden), kwh_text(wh), kosten_text(wh, preis)))
            alle += gruppe
    ohne = sum(1 for e in eintraege if e.get("modell") and not str(e["modell"]).startswith("openrouter/")
               and _zahl(e.get("sekunden")) and not isinstance(e.get("karte_wh"), (int, float)))
    text = [kopf, ""]
    gesamt, sekunden = summe(alle)
    if gesamt is None:
        text.append("Noch ist nichts gemessen." if not ohne else "Zu keinem Lauf liegt eine Messung vor.")
    else:
        zeilen.append(("Zusammen", dauer_text(sekunden), kwh_text(gesamt), kosten_text(gesamt, preis)))
        text += [_tabelle(zeilen), ""]
        arbeit = {}
        for eintrag in eintraege:
            if isinstance(eintrag.get("karte_wh"), (int, float)):
                arbeit[_arbeit(eintrag)] = arbeit.get(_arbeit(eintrag), 0.0) + _zahl(eintrag["karte_wh"])
        for eintrag in gespraeche:
            arbeit[GESPRAECHE] = arbeit.get(GESPRAECHE, 0.0) + _zahl(eintrag.get("karte_wh"))
        text.append("Wofür: " + ", ".join(f"{name} {kosten_text(wh, preis)}" for name, wh in
                                          sorted(arbeit.items(), key=lambda paar: -paar[1])) + ".")
    if ohne:
        wie_viele = "1 Lauf. Er ist" if ohne == 1 else f"{ohne} Läufe. Sie sind"
        text.append(f"Nicht gemessen: {wie_viele} älter als die Messung (Welle S91), oder die Karte zählt ihren Strom "
                    "nicht, oder das Modell läuft auf einem anderen Rechner.")
    text.append(f"Nicht dabei: der Rest des Rechners. Er braucht grob {_komma(REST_KW, 1)} kWh je Stunde, in der er "
                f"läuft, das sind rund {kosten_text(REST_KW * 1000, preis)} je Stunde.")
    text.append("Dein Strom kostet etwas anderes? Sag dem Berater: „Mein Strom kostet 31 Cent.“ Von Hand: python3 "
                "team/werkbank/werkbank.py strom 31")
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


def main(werte, wurzel):
    """werkbank.py strom [<Cent je kWh>]: die Aufstellung; mit einer Zahl vorher der neue Preis."""
    import benchmark  # spät, wie in preis
    try:
        if werte:
            neu = preis_setzen(wurzel, " ".join(werte))
            print(f"Gilt ab jetzt für dieses Projekt: {preis_text(neu)} je kWh (werkbank.toml, [benchmark] "
                  "strompreis). Committe werkbank.toml.\n")
        print(aufstellung(wurzel, preis(wurzel)))
    except (ValueError, benchmark.BenchmarkFalsch) as fehler:
        print(f"strom: {fehler}", file=sys.stderr)
        return 3
    return 0
