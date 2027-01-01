"""REST-Kern: ein Auftrag an die OpenAI-kompatible Schnittstelle von LM Studio, als Strom."""

import base64
import contextlib
import http.client
import json
import os
import socket
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from dataclasses import dataclass
from pathlib import Path

import bildmass
import einstellungen
import meldung
import strom
import verschreiber

PAUSE_S = 300
DENKEN_ENDE = 2000
STROM_ENDE = 20
ZEILE_ENDE = 300
# Welle S82 (Kit-BL-596): Im Feld zeigten die Notizen nur die letzten 20 Stücke des Stroms, rund 20 Token; was das
# Modell vor einer leeren Antwort dachte, war nicht mehr zu sehen.
DENKEN_NOTIZ = 1500


class _JeFaden(threading.local):
    """Ein Wert je Faden, gelesen und gesetzt wie in einem dict: Fragt ein Faden im Voraus (Welle S96), gilt seine
    Grenze nur für ihn."""
    denken = None

    def __getitem__(self, name):
        return getattr(self, name)

    def __setitem__(self, name, wert):
        setattr(self, name, wert)


# Welle S82 (Kit-BL-598): die Grenze des Denkens, die denkgrenze setzt; None heißt ohne Grenze
_GRENZE = _JeFaden()
GRENZ_ANFANG = "Denken über "

MIME_NACH_ENDUNG = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
}


class LmRestFehler(Exception):
    """Basis der Fehler dieses Moduls."""


class ServerNichtErreichbar(LmRestFehler):
    """Exit 4."""


class AntwortUnbrauchbar(LmRestFehler):
    """Exit 5."""

    def __init__(self, text, ergebnis=None):
        self.ergebnis = ergebnis
        super().__init__(text)


class Abgebrochen(LmRestFehler):
    """Die Werkbank hat die Anfrage selbst abgebrochen (Begleiter.abbrechen, Welle S96, Kit-BL-694)."""


class Begleiter:
    """Eine laufende Anfrage von außen gesehen (Welle S96, Kit-BL-694): wie viele Stücke, rund Token, schon kamen, und
    abbrechen aus einem anderen Faden. name steht in den Meldungen, etwa „im Voraus: Test Stufe 2“; bei_stueck läuft
    nach jedem Stück."""

    def __init__(self, name="", bei_stueck=None):
        self.name, self.bei_stueck = name, bei_stueck
        self.stuecke, self.start, self.abgebrochen = 0, time.monotonic(), False
        self.antwort = None

    def abbrechen(self):
        self.abgebrochen = True
        try:  # weckt den Faden, der gerade liest; LM Studio hört auf, wenn die Verbindung schließt
            self.antwort.fp.raw._sock.shutdown(socket.SHUT_RDWR)
        except (AttributeError, OSError):
            pass


@dataclass
class Ergebnis:
    text: str
    prompt_token: int
    ausgabe_token: int
    denk_token: int
    einlesen_s: float
    erzeugen_s: float
    stopgrund: str
    usd: float = 0.0
    roh: str = ""
    denken: str = ""
    modell: str = ""  # Welle S96: welches Modell antwortete


def mime_typ(pfad):
    endung = Path(pfad).suffix.lower()
    if endung not in MIME_NACH_ENDUNG:
        raise ValueError(f"Bildart nicht unterstuetzt: {endung or pfad}")
    return MIME_NACH_ENDUNG[endung]


def bild_teil(pfad):
    """Das Bild als Teil der Nachricht. Ein PNG mit zu vielen Punkten geht kleiner mit, ein anderes lehnt es ab, bevor
    die Karte daran scheitert (bildmass; Welle S131, Kit-BL-805)."""
    art, (daten, _, alt) = mime_typ(pfad), bildmass.passend(Path(pfad).read_bytes())
    if daten is None:
        raise AntwortUnbrauchbar(f"{Path(pfad).name} hat {alt[0]} × {alt[1]} Punkte, das passt nicht auf die Karte. Mach "
                                 "ein Bildschirmfoto davon und nimm das (Kit-BL-805)")
    return {
        "type": "image_url",
        "image_url": {"url": f"data:{art};base64,{base64.b64encode(daten).decode('ascii')}"},
    }


def baue_koerper(modell, text, bilder, max_tokens, denkstufe):
    teile = [{"type": "text", "text": text}]
    teile.extend(bild_teil(b) for b in bilder)
    return {
        "model": modell,
        "messages": [{"role": "user", "content": teile}],
        "stream": True,
        "stream_options": {"include_usage": True},
        "max_tokens": max_tokens,
        "reasoning_effort": denkstufe,
    }


def _bereinige(text):
    # Denkanteile stehen nur am Anfang; gleiche Zeichenfolgen im Code bleiben (HM-17).
    text = text.lstrip()
    while text.startswith("<think>") and "</think>" in text:
        text = text.split("</think>", 1)[1].lstrip()
    if "</think>" in text:
        davor, rest = text.split("</think>", 1)
        if "<<<<<<<" not in davor:  # Denkanteil ohne Eroeffnungsmarke
            text = rest
    return text.strip()


def _fehlertext(fehler):
    try:
        return fehler.read().decode("utf-8", "replace").strip()
    except Exception:
        return ""


def strom_notiz(modell, grund, endgrund, usage, zeilen, dauer_s, fertig, denken=""):
    """Notiz zu einer unbrauchbaren Antwort, nachdem der Strom begonnen hat (K26): Grund, Modell, Endgrund, ob der Strom
    bis [DONE] kam, Token, Dauer und die letzten Zeilen des Stroms (höchstens STROM_ENDE, je höchstens ZEILE_ENDE
    Zeichen) unter <Notizordner>/strom/<Zeit>-<k>.md; seit Welle S82 (Kit-BL-596) dazu das Ende des Denkens (die
    letzten DENKEN_NOTIZ Zeichen von denken), eingerückt. Liefert den Pfad; lässt sich die Datei nicht schreiben,
    None."""
    u = usage if isinstance(usage, dict) else {}
    details = u.get("completion_tokens_details")
    denk_token = details.get("reasoning_tokens", "-") if isinstance(details, dict) else "-"
    zeilen = list(zeilen)[-STROM_ENDE:]
    text = (f"# Unbrauchbare Antwort: {grund}\n\n"
            f"- Modell: {modell}\n"
            f"- Endgrund: {endgrund or '-'}\n"
            f"- Strom bis [DONE]: {'ja' if fertig else 'nein'}\n"
            f"- Token: prompt {u.get('prompt_tokens', '-')}, ausgabe {u.get('completion_tokens', '-')}, "
            f"denken {denk_token}\n"
            f"- Dauer: {dauer_s:.1f} s\n\n"
            f"## Letzte {len(zeilen)} Zeilen des Stroms\n\n"
            + "".join(f"    {z[:ZEILE_ENDE]}\n" for z in zeilen))
    ende = str(denken or "")[-DENKEN_NOTIZ:]
    if ende.strip():
        text += (f"\n## Ende des Denkens (die letzten {len(ende)} Zeichen)\n\n"
                 + "".join(f"    {z}\n" for z in ende.split("\n")))
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "strom"
    zeit = time.strftime("%Y%m%d-%H%M%S")
    try:
        ordner.mkdir(parents=True, exist_ok=True)
        k = 1
        while (ordner / f"{zeit}-{k}.md").exists():
            k += 1
        pfad = ordner / f"{zeit}-{k}.md"
        pfad.write_text(text, encoding="utf-8", newline="\n")
    except OSError:
        return None
    return pfad


@contextlib.contextmanager
def denkgrenze(token):
    """Welle S82 (Kit-BL-598): Im Block bricht auftrag eine Antwort ab, deren Denken über token Stücke wächst, bevor ein
    Wort der Antwort kam: Die Verbindung schließt (LM Studio hört dann auf), und es kommt AntwortUnbrauchbar mit
    „Denken über <token> Token, abgebrochen“ samt Notiz. None heißt ohne Grenze. Im Feld dachte der Testschreiber
    bis zu 28 000 Token und gab dann eine leere Antwort; die Wiederholung mit dem Satz, warum sie leer blieb, war oft
    in einer Minute fertig."""
    alt = _GRENZE["denken"]
    _GRENZE["denken"] = token
    try:
        yield
    finally:
        _GRENZE["denken"] = alt


@strom.gezaehlt  # Welle S91 (Kit-BL-422): der Strom der Karte für diese Anfrage
def auftrag(url, modell, text, bilder=(), max_tokens=2048, denkstufe="low",
            pause_s=PAUSE_S, schluessel=None, zusatz=None, begleiter=None):
    """Schickt einen Auftrag und liest den Strom bis `data: [DONE]`. Mit `schluessel` geht der Kopf
    Authorization mit (OpenRouter), `zusatz` kommt in den Körper; ohne beide wie bisher. Ist die Antwort
    unbrauchbar, nachdem der Strom begonnen hat, legt strom_notiz eine Notiz an (K26). Mit begleiter (Begleiter,
    Welle S96) lässt sich die Anfrage aus einem anderen Faden abbrechen; dann kommt Abgebrochen, ohne Notiz."""
    daten = baue_koerper(modell, text, bilder, max_tokens, denkstufe)
    if zusatz:
        daten.update(zusatz)
    koerper = json.dumps(daten).encode("utf-8")
    kopf = {"Content-Type": "application/json"}
    werte = einstellungen.geltend()[0]  # Welle S30: Hoster und Schlüssel des lokalen Servers
    if schluessel or werte["schluessel"]:
        kopf["Authorization"] = f"Bearer {schluessel or werte['schluessel']}"
    name = "OpenRouter" if schluessel else einstellungen.HOSTER[werte["hoster"]]
    anfrage = urllib.request.Request(
        url.rstrip("/") + "/v1/chat/completions",
        data=koerper,
        headers=kopf,
        method="POST",
    )
    # Kit-BL-425: Anfrage, Lebenszeichen und Ende stehen auf dem Bildschirm, für jede Rolle an dieser einen Stelle.
    wer = f"{begleiter.name}: " if begleiter is not None and begleiter.name else ""  # Welle S96
    meldung.info("modell", f"{wer}Anfrage an {modell} ({name}), {len(text)} Zeichen"
                 + (f", {len(bilder)} Bild(er)" if bilder else ""))
    gesendet = time.monotonic()
    try:
        antwort = urllib.request.urlopen(anfrage, timeout=pause_s)
    except urllib.error.HTTPError as fehler:
        raise AntwortUnbrauchbar(
            f"{name} antwortet mit HTTP {fehler.code}: {_fehlertext(fehler)}"
        ) from fehler
    # K30: Zeitüberschreitung vor dem Strom mit der gemessenen Zeit seit dem Senden, nicht pause_s; Windows gibt
    # einen Verbindungsaufbau schon nach rund 21 s auf.
    except urllib.error.URLError as fehler:
        if isinstance(fehler.reason, TimeoutError):
            raise AntwortUnbrauchbar(
                f"{time.monotonic() - gesendet:.1f} s ohne neues Stueck von {url}"
            ) from fehler
        raise ServerNichtErreichbar(
            f"Server nicht erreichbar: {url} ({fehler.reason})"
        ) from fehler
    except TimeoutError as fehler:
        raise AntwortUnbrauchbar(f"{time.monotonic() - gesendet:.1f} s ohne neues Stueck von {url}") from fehler
    except OSError as fehler:
        raise ServerNichtErreichbar(f"Server nicht erreichbar: {url} ({fehler})") from fehler

    if begleiter is not None:
        begleiter.antwort = antwort
    antwortteile = []
    denkteile = []
    stopgrund = None
    usage = {}
    erstes = None
    fertig = False
    zeilen = deque(maxlen=STROM_ENDE)
    puls = meldung.puls_s()
    gemeldet = gesendet
    stuecke = denk_stuecke = 0
    grenze, zu_lang = _GRENZE["denken"], False
    try:
        with antwort:
            try:
                for roh in antwort:
                    if begleiter is not None:  # Welle S96
                        begleiter.stuecke = stuecke
                        if begleiter.bei_stueck is not None:
                            begleiter.bei_stueck()
                        if begleiter.abgebrochen:
                            break
                    zeile = roh.decode("utf-8", "replace").strip()
                    if zeile:
                        zeilen.append(zeile)
                    if not zeile.startswith("data:"):
                        continue
                    nutzlast = zeile[5:].strip()
                    if nutzlast == "[DONE]":
                        fertig = True
                        break
                    if erstes is None:
                        erstes = time.monotonic()
                    try:
                        stueck = json.loads(nutzlast)
                    except ValueError as fehler:
                        raise AntwortUnbrauchbar(
                            f"Stueck ohne gueltiges JSON: {nutzlast[:80]}"
                        ) from fehler
                    if not isinstance(stueck, dict):
                        raise AntwortUnbrauchbar(
                            f"Stueck ist kein Objekt: {nutzlast[:80]}"
                        )
                    if stueck.get("usage"):
                        if not isinstance(stueck["usage"], dict):
                            raise AntwortUnbrauchbar(
                                f"usage ist kein Objekt: {nutzlast[:80]}"
                            )
                        usage = stueck["usage"]
                        _details = usage.get("completion_tokens_details")
                        if _details is not None and not isinstance(_details, dict):
                            raise AntwortUnbrauchbar(
                                f"completion_tokens_details ist kein Objekt: {nutzlast[:80]}"
                            )
                    wahlen = stueck.get("choices") or []
                    if not isinstance(wahlen, list):
                        raise AntwortUnbrauchbar(
                            f"choices ist keine Liste: {nutzlast[:80]}"
                        )
                    for wahl in wahlen:
                        if not isinstance(wahl, dict):
                            raise AntwortUnbrauchbar(
                                f"Wahl ist kein Objekt: {nutzlast[:80]}"
                            )
                        delta = wahl.get("delta") or {}
                        if not isinstance(delta, dict):
                            raise AntwortUnbrauchbar(
                                f"delta ist kein Objekt: {nutzlast[:80]}"
                            )
                        inhalt = delta.get("content")
                        if inhalt is not None and not isinstance(inhalt, str):
                            raise AntwortUnbrauchbar(
                                f"content ist kein Text: {nutzlast[:80]}"
                            )
                        if isinstance(inhalt, str) and inhalt:
                            antwortteile.append(inhalt)
                            stuecke += 1
                        denk = delta.get("reasoning_content") or delta.get("reasoning")
                        if isinstance(denk, str) and denk:
                            denkteile.append(denk)
                            stuecke += 1
                            denk_stuecke += 1
                        if wahl.get("finish_reason"):
                            stopgrund = wahl["finish_reason"]
                    if puls and time.monotonic() - gemeldet >= puls:
                        gemeldet = time.monotonic()
                        meldung.info("modell", f"{wer}arbeitet seit {gemeldet - gesendet:.0f} s: rund {stuecke} "
                                               f"Token, davon {denk_stuecke} Denken")
                    if grenze and denk_stuecke > grenze and not antwortteile:
                        zu_lang = True  # Welle S82 (Kit-BL-598): die Verbindung schließt, LM Studio hört auf
                        break
            except TimeoutError as fehler:
                raise AntwortUnbrauchbar(f"{pause_s} s ohne neues Stueck von {url}") from fehler
            except (http.client.HTTPException, ConnectionError, ValueError) as fehler:
                if begleiter is not None and begleiter.abgebrochen:
                    raise Abgebrochen(wer) from None
                if isinstance(fehler, ValueError):
                    raise
                raise AntwortUnbrauchbar(f"Strom abgebrochen: {fehler}") from fehler
        ende = time.monotonic()
        if begleiter is not None and begleiter.abgebrochen:
            raise Abgebrochen(wer)

        if zu_lang:
            erstes = erstes if erstes is not None else ende
            raise AntwortUnbrauchbar(
                f"{GRENZ_ANFANG}{grenze} Token, abgebrochen",
                ergebnis=Ergebnis(text="", prompt_token=0, ausgabe_token=stuecke, denk_token=denk_stuecke,
                                  einlesen_s=erstes - gesendet, erzeugen_s=ende - erstes, stopgrund="denkgrenze",
                                  roh="", denken="".join(denkteile)[-DENKEN_ENDE:]),
            )
        if not fertig:
            raise AntwortUnbrauchbar("Strom endet ohne [DONE]")
        ergebnis_text = verschreiber.richten(_bereinige("".join(antwortteile)), text)  # Welle S93 (Kit-BL-667)
        erstes = erstes if erstes is not None else ende
        ergebnis = Ergebnis(
            text=ergebnis_text,
            prompt_token=usage.get("prompt_tokens", 0),
            ausgabe_token=usage.get("completion_tokens", 0),
            denk_token=(usage.get("completion_tokens_details") or {}).get(
                "reasoning_tokens", 0
            ),
            einlesen_s=erstes - gesendet,
            erzeugen_s=ende - erstes,
            stopgrund=stopgrund or "",
            usd=float(usage["cost"]) if type(usage.get("cost")) in (int, float) else 0.0,
            roh="".join(antwortteile),
            denken="".join(denkteile)[-DENKEN_ENDE:],
            modell=modell,
        )
        if stopgrund == "length":
            raise AntwortUnbrauchbar(
                f"Antwort abgeschnitten (finish_reason length bei max_tokens {max_tokens})",
                ergebnis=ergebnis,
            )
        if not ergebnis_text:
            raise AntwortUnbrauchbar("leere Antwort", ergebnis=ergebnis)
        meldung.info("modell", f"{wer}Antwort nach {ende - gesendet:.0f} s: {ergebnis.ausgabe_token} Token (davon "
                               f"{ergebnis.denk_token} Denken), Prompt {ergebnis.prompt_token} Token"
                               + (f", {ergebnis.usd:.4f} USD" if ergebnis.usd else ""))
        return ergebnis
    except AntwortUnbrauchbar as fehler:
        pfad = strom_notiz(modell, fehler, stopgrund, usage, zeilen, time.monotonic() - gesendet, fertig,
                           denken="".join(denkteile))  # Welle S82 (Kit-BL-596)
        meldung.warnung("modell", f"{wer}Antwort unbrauchbar nach {time.monotonic() - gesendet:.0f} s: {fehler}"
                                  + (f" (Notiz: {pfad})" if pfad else ""))
        raise
