"""Suchen und die Doku eines Dienstes lesen, für den Berater (Skizze H, Welle S68, Kit-BL-563, Kit-BL-564).

Der Owner am 2026-12-21: „Suchmaschine und REST API Dokus finden und nutzen hat als nächstes Prio 1, und zwar
beides.“ Zur Quelle der Treffer: „B, DuckDuckGo, bei Unzufriedenheit im Feldtest weichen wir auf A aus, so
notieren.“ A ist eine Suchmaschine auf seinem Rechner (SearXNG). Anlass: Im Feld riet der Berater die Antworten eines
Dienstes, die Tests prüften das Geratene, und erst die Handabnahme mit dem echten Schlüssel zeigte den Fehler
(Kit-BL-560). Eine Suchmaschine hatte er nicht; er öffnete Google, Bing und DuckDuckGo als Seite und fand die Doku nicht.

werkbank.py suche <Wörter>: fragt die HTML-Seite von DuckDuckGo, ohne Konto und Schlüssel, und zeigt die Treffer, je
Titel, Adresse und einen Satz, ohne Anzeigen. DuckDuckGo sperrt Abrufe, die es für einen Roboter hält (HTTP 202, eine
Seite mit „anomaly“); suche meldet das als Sperre, und zwischen zwei Suchen wartet es mindestens PAUSE Sekunden. Die
Adresse übersteuert WERKBANK_SUCHE_URL (für Tests).

werkbank.py doku <Adresse> [<Wort>]: holt eine Seite der Doku und zeigt ihre Beispielantworten: je Block mit JSON
die Überschrift darüber, den Abruf davor (etwa eine Zeile curl) und die Antwort, Listen auf LISTE Einträge gekürzt;
dazu jeden Abruf ohne Antwort. Mit einem Wort nur die Blöcke, deren Überschrift oder Abruf es nennt (etwa
standings): Das Fenster des Modells ist klein. Platzhalter wie [ ... way more ... ], Kommentare und Kommas am Ende liest es
nachsichtig. Liefert die Adresse selbst JSON, ist das die Antwort. Den ganzen Text legt es im Notizordner ab
(doku/<host>/<pfad>.md), zum Nachlesen.
"""
import html.parser
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SUCHE_URL = "https://html.duckduckgo.com/html/"
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
TIMEOUT = 20
PAUSE = 15
TREFFER = 8
LISTE = 2
EXIT_OK = 0
EXIT_AUFRUF = 2
EXIT_NICHTS = 3
EXIT_NETZ = 8
SPERRE = ("DuckDuckGo hält die Suche gerade für einen Roboter und antwortet nicht. In ein paar Minuten noch einmal, "
          "mit einer Suche; hilft das öfter nicht, sagt es der Berater dem Menschen: Dann richtet das Kit eine "
          "Suchmaschine auf seinem Rechner ein (SearXNG, Kit-BL-563).")
OHNE_BEISPIEL = ("Keine Beispielantwort auf der Seite. Manche Seiten zeigen ihre Beispiele erst im Browser: Dann eine "
                 "andere Seite derselben Doku, sonst ruft der Mensch die Antwort einmal selbst ab (Kit-BL-560).")
_WEG = {"script", "style", "nav", "footer", "noscript", "svg", "head"}
_BLOCK = {"p", "li", "td", "th", "dt", "dd", "blockquote"}


class NetzFalsch(Exception):
    """Die Seite ist nicht erreichbar oder der Server antwortet mit einem Fehler; der Text sagt, was."""


class SucheGesperrt(Exception):
    """DuckDuckGo hält die Suche für einen Roboter (HTTP 202, anomaly)."""


def notizordner():
    return Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")


def holen(url, timeout=TIMEOUT):
    """(Status, Inhaltstyp, Text) der Adresse url, mit der Kennung eines Browsers; der Text nach dem Zeichensatz der
    Antwort, sonst UTF-8. NetzFalsch, wenn keine Verbindung zustande kommt oder der Server mit einem Fehler antwortet."""
    anfrage = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json;q=0.9,*/*;q=0.8",
                                                   "Accept-Language": "de,en;q=0.7"})
    try:
        with urllib.request.urlopen(anfrage, timeout=timeout) as antwort:
            daten = antwort.read()
            typ = antwort.headers.get("Content-Type") or ""
            status = antwort.status
    except urllib.error.HTTPError as fehler:
        fehler.close()
        raise NetzFalsch(f"{url}: der Server antwortet mit {fehler.code}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as fehler:
        raise NetzFalsch(f"{url}: keine Verbindung ({getattr(fehler, 'reason', fehler)})") from None
    satz = re.search(r"charset=([\w-]+)", typ)
    try:
        text = daten.decode(satz.group(1) if satz else "utf-8", errors="replace")
    except LookupError:
        text = daten.decode("utf-8", errors="replace")
    return status, typ, text


# --- suche ----------------------------------------------------------------------------------------------------------

def _klassen(attrs):
    return set((dict(attrs).get("class") or "").split())


def ziel(href):
    """Die Adresse hinter einem Link von DuckDuckGo: Ein Umweg über /l/?uddg=<Adresse> wird aufgelöst, eine Adresse
    ohne Schema bekommt https:."""
    href = (href or "").strip()
    teile = urllib.parse.urlsplit(href if not href.startswith("//") else "https:" + href)
    if teile.path.startswith("/l/") and "duckduckgo.com" in (teile.netloc or "duckduckgo.com"):
        uddg = urllib.parse.parse_qs(teile.query).get("uddg")
        if uddg:
            return uddg[0]
    return "https:" + href if href.startswith("//") else href


class _Treffer(html.parser.HTMLParser):
    """Die Treffer der HTML-Seite von DuckDuckGo: je ein Link result__a (Titel und Adresse) und der Satz darunter
    (result__snippet); Anzeigen (result--ad) zählen nicht."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.liste, self._feld, self._puffer, self._anzeige, self._tiefe = [], None, [], 0, 0

    def handle_starttag(self, tag, attrs):
        klassen = _klassen(attrs)
        if tag == "div":
            self._tiefe += 1
            if "result--ad" in klassen and not self._anzeige:
                self._anzeige = self._tiefe
        if self._anzeige:
            return
        if tag == "a" and "result__a" in klassen:
            self.liste.append({"titel": "", "adresse": ziel(dict(attrs).get("href")), "satz": ""})
            self._feld, self._puffer = "titel", []
        elif "result__snippet" in klassen and self.liste:
            self._feld, self._puffer = "satz", []

    def handle_endtag(self, tag):
        if tag == "div":
            if self._anzeige == self._tiefe:
                self._anzeige = 0
            self._tiefe = max(0, self._tiefe - 1)
        if self._feld and tag in ("a", "div", "td") and self.liste:
            self.liste[-1][self._feld] = " ".join("".join(self._puffer).split())
            self._feld = None

    def handle_data(self, data):
        if self._feld:
            self._puffer.append(data)


def treffer(text, n=TREFFER):
    """Die ersten n Treffer einer Seite von DuckDuckGo, je {titel, adresse, satz}, ohne Anzeigen und ohne Doppel."""
    leser = _Treffer()
    leser.feed(text)
    leser.close()
    gesehen, liste = set(), []
    for t in leser.liste:
        if t["adresse"].startswith("http") and t["adresse"] not in gesehen and t["titel"]:
            gesehen.add(t["adresse"])
            liste.append(t)
    return liste[:n]


def gesperrt(status, text):
    """Ob DuckDuckGo die Suche als Roboter abweist: HTTP 202, oder eine Seite mit anomaly und ohne Treffer."""
    return status == 202 or ("anomaly" in text.lower() and "result__a" not in text)


def _warten(notizen, jetzt=None, schlafen=None):
    """Wartet, bis seit der letzten Suche PAUSE Sekunden vergangen sind, und merkt sich die Zeit dieser."""
    marke = Path(notizen) / "suche" / "zuletzt"
    jetzt = time.time() if jetzt is None else jetzt
    try:
        rest = PAUSE - (jetzt - float(marke.read_text(encoding="utf-8").strip()))
    except (OSError, ValueError):
        rest = 0
    if rest > 0:
        (schlafen or time.sleep)(rest)
        jetzt += rest
    marke.parent.mkdir(parents=True, exist_ok=True)
    marke.write_text(f"{jetzt:.0f}\n", encoding="utf-8")


def suche(woerter, notizen=None, n=TREFFER):
    """Die Treffer für woerter (Liste oder Text), je {titel, adresse, satz}. SucheGesperrt, NetzFalsch."""
    anfrage = " ".join(woerter) if isinstance(woerter, (list, tuple)) else str(woerter)
    _warten(notizen or notizordner())
    url = (os.environ.get("WERKBANK_SUCHE_URL") or SUCHE_URL) + "?" + urllib.parse.urlencode({"q": anfrage})
    status, _typ, text = holen(url)
    if gesperrt(status, text):
        raise SucheGesperrt(SPERRE)
    return treffer(text, n)


def main_suche(werte, wurzel=None):
    """werkbank.py suche <Wörter>. Exit 0: Treffer. 2: ohne Wörter. 3: keine Treffer. 8: gesperrt oder kein Netz."""
    werte = [w for w in (werte or []) if w.strip()]
    if not werte:
        print("werkbank: suche: Aufruf: werkbank.py suche <Wörter>, etwa: suche wetter api antwort beispiel",
              file=sys.stderr)
        return EXIT_AUFRUF
    notizen = notizordner()
    notizen = notizen if notizen.is_absolute() else Path(wurzel or Path.cwd()) / notizen
    try:
        liste = suche(werte, notizen)
    except SucheGesperrt as e:
        print(f"werkbank: suche: {e}", file=sys.stderr)
        return EXIT_NETZ
    except NetzFalsch as e:
        print(f"werkbank: suche: DuckDuckGo nicht erreichbar: {e}", file=sys.stderr)
        return EXIT_NETZ
    if not liste:
        print(f"Keine Treffer für: {' '.join(werte)}. Andere Wörter, etwa der Name des Dienstes, api und docs.")
        return EXIT_NICHTS
    print(f"Treffer für: {' '.join(werte)} (DuckDuckGo, Kit-BL-563)")
    for i, t in enumerate(liste, 1):
        print(f"{i}. {t['titel']}\n   {t['adresse']}" + (f"\n   {t['satz']}" if t["satz"] else ""))
    print("Die Beispielantworten einer Seite zeigt: werkbank.py doku <Adresse> (Kit-BL-564).")
    return EXIT_OK


# --- doku -----------------------------------------------------------------------------------------------------------

class _Leser(html.parser.HTMLParser):
    """Überschriften, Absätze und Codeblöcke einer Seite, je (art, text), in ihrer Folge; ohne Skripte, Stile und
    Navigation. Ein Codeblock ist ein pre; sein Text bleibt, wie er ist."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.teile, self._art, self._puffer, self._pre, self._weg = [], None, [], 0, 0

    def handle_starttag(self, tag, attrs):
        if tag in _WEG:
            self._weg += 1
        elif tag == "pre":
            if not self._pre:
                self._fertig()
                self._art = "code"
            self._pre += 1
        elif self._pre:
            return
        elif re.fullmatch(r"h[1-6]", tag):
            self._fertig()
            self._art = "titel"
        elif tag in _BLOCK:
            self._fertig()
            self._art = "text"
        elif tag == "br":
            self._puffer.append("\n")

    def handle_endtag(self, tag):
        if tag in _WEG:
            self._weg = max(0, self._weg - 1)
        elif tag == "pre":
            self._pre = max(0, self._pre - 1)
            if not self._pre:
                self._fertig()
        elif not self._pre and (re.fullmatch(r"h[1-6]", tag) or tag in _BLOCK):
            self._fertig()

    def handle_data(self, data):
        if not self._weg:
            self._puffer.append(data)

    def _fertig(self):
        text = "".join(self._puffer)
        text = text.strip("\n") if self._art == "code" else " ".join(text.split())
        if text.strip():
            self.teile.append((self._art or "text", text))
        self._art, self._puffer = None, []

    def close(self):
        super().close()
        self._fertig()


def als_json(text):
    """Der Wert in text als JSON, nachsichtig: Platzhalter wie [ ... ] oder { ... } werden leer, Zeilen mit ... oder
    // fallen weg, ein Komma vor } oder ] auch. None, wenn es auch so kein JSON ist."""
    try:
        return json.loads(text)
    except ValueError:
        pass
    roh = re.sub(r"\[\s*\.\.\.[^\[\]{}]*\]\s*,?", "[],", text)
    roh = re.sub(r"\{\s*\.\.\.[^\[\]{}]*\}\s*,?", "{},", roh)
    roh = re.sub(r"^\s*(?:\.\.\.|…)\s*,?\s*$", "", roh, flags=re.MULTILINE)
    roh = re.sub(r"^\s*//.*$", "", roh, flags=re.MULTILINE)
    roh = re.sub(r",(\s*[}\]])", r"\1", roh)
    try:
        return json.loads(roh)
    except ValueError:
        return None


def kuerzen(wert, liste=LISTE):
    """wert mit jeder Liste auf ihre ersten liste Einträge gekürzt, in jeder Tiefe."""
    if isinstance(wert, list):
        return [kuerzen(w, liste) for w in wert[:liste]]
    if isinstance(wert, dict):
        return {k: kuerzen(v, liste) for k, v in wert.items()}
    return wert


_ABRUF = re.compile(r"\b(?:curl|GET|POST|PUT|PATCH|DELETE|https?://)", re.IGNORECASE)


def beispiele(teile):
    """Aus den Teilen einer Seite (_Leser.teile) je Beispielantwort {titel, abruf, daten} und die Abrufe ohne Antwort
    danach, je {titel, abruf}. Ein Abruf ist ein kurzer Codeblock mit curl, einer Methode oder einer Adresse."""
    titel, abruf, liste, ohne = "", "", [], []
    for art, text in teile:
        if art == "titel":
            if abruf:
                ohne.append({"titel": titel, "abruf": abruf})
            titel, abruf = text, ""
        elif art == "code":
            daten = als_json(text) if text.lstrip()[:1] in "{[" else None
            if daten is not None and isinstance(daten, (dict, list)):
                liste.append({"titel": titel, "abruf": abruf, "daten": daten})
                abruf = ""
            elif len(text) <= 600 and _ABRUF.search(text):
                if abruf:
                    ohne.append({"titel": titel, "abruf": abruf})
                abruf = " ".join(text.split())
    if abruf:
        ohne.append({"titel": titel, "abruf": abruf})
    return liste, ohne


def ablage(url, notizen):
    """Der Pfad der Ablage im Notizordner: doku/<host>/<pfad>.md, nur Buchstaben, Ziffern, Punkt und Bindestrich."""
    teile = urllib.parse.urlsplit(url)
    pfad = re.sub(r"[^A-Za-z0-9.-]+", "-", (teile.path.strip("/") or "start") + (f"-{teile.query}" if teile.query
                                                                                     else "")).strip("-")
    return Path(notizen) / "doku" / re.sub(r"[^A-Za-z0-9.-]+", "-", teile.netloc or "seite") / f"{pfad[:120]}.md"


def doku(url, notizen=None):
    """Die Beispielantworten der Seite url: (liste, ohne, ablage) wie beispiele, die Ablage mit dem ganzen Text der
    Seite. Ist die Antwort selbst JSON, ist sie das eine Beispiel. NetzFalsch."""
    _status, typ, text = holen(url)
    if "json" in typ.lower() or text.lstrip()[:1] in "{[":
        daten = als_json(text)
        teile = [("titel", url), ("code", text)]
        liste = [{"titel": url, "abruf": f"GET {url}", "daten": daten}] if isinstance(daten, (dict, list)) else []
        ohne = []
    else:
        leser = _Leser()
        leser.feed(text)
        leser.close()
        teile = leser.teile
        liste, ohne = beispiele(teile)
    ziel_ = ablage(url, notizen or notizordner())
    ziel_.parent.mkdir(parents=True, exist_ok=True)
    zeilen = [f"# {url}", ""]
    for art, inhalt in teile:
        zeilen += ([f"## {inhalt}", ""] if art == "titel" else
                   ["```", inhalt, "```", ""] if art == "code" else [inhalt, ""])
    ziel_.write_text("\n".join(zeilen), encoding="utf-8", newline="\n")
    return liste, ohne, ziel_


def main_doku(werte, wurzel=None):
    """werkbank.py doku <Adresse> [<Wort>]. Exit 0: Beispielantworten. 2: Aufruf falsch. 3: keine Beispielantwort
    (mit dem Wort: keine, die es nennt). 8: kein Netz oder ein Fehler des Servers."""
    werte = list(werte or [])
    if len(werte) not in (1, 2) or not re.match(r"https?://", werte[0]):
        print("werkbank: doku: Aufruf: werkbank.py doku <Adresse> [<Wort>], die Adresse mit http:// oder https://",
              file=sys.stderr)
        return EXIT_AUFRUF
    wort = werte[1].lower() if len(werte) == 2 else ""
    notizen = notizordner()
    notizen = notizen if notizen.is_absolute() else Path(wurzel or Path.cwd()) / notizen
    try:
        liste, ohne, ziel_ = doku(werte[0], notizen)
    except NetzFalsch as e:
        print(f"werkbank: doku: {e}", file=sys.stderr)
        return EXIT_NETZ
    alle = len(liste)
    if wort:
        liste = [b for b in liste if wort in f"{b['titel']} {b['abruf']}".lower()]
        ohne = [o for o in ohne if wort in f"{o['titel']} {o['abruf']}".lower()]
    try:
        ziel_ = ziel_.relative_to(Path(wurzel or Path.cwd()))
    except ValueError:
        pass
    for b in liste:
        kurz = json.dumps(kuerzen(b["daten"]), ensure_ascii=False, indent=2)
        print(f"## {b['titel'] or 'ohne Überschrift'}" + (f"\nAbruf: {b['abruf']}" if b["abruf"] else ""))
        print(f"```json\n{kurz}\n```")
    for o in ohne:
        print(f"Abruf ohne Beispielantwort ({o['titel'] or 'ohne Überschrift'}): {o['abruf']}")
    print(f"Die ganze Seite als Text: {ziel_.as_posix()}" + (f"; Listen auf {LISTE} Einträge gekürzt (Kit-BL-564)."
                                                             if liste else "."))
    if not liste:
        print(f"Keine der {alle} Beispielantworten nennt „{werte[1]}“; ohne das Wort zeigt doku alle." if wort and alle
              else OHNE_BEISPIEL)
        return EXIT_NICHTS
    return EXIT_OK
