"""Welle S105 (Kit-BL-722): Das Kit lädt jede Seite im Browser-Projekt selbst, drückt jeden Knopf und füllt jedes
Formular aus.

DER ANLASS (2026-12-29, ein Durchlauf mit dem echten Modell)
    Ein fertiges Ratespiel zeigte nach dem Laden nur „Versuche: 0“. Der Start gab der Funktion, die zeichnet, den ganzen
    body, und sie leerte ihn zuerst: Überschrift, Feld und Knopf waren weg. Jeder Abnahmetest war grün, denn die Tests
    zu src/main.js und src/index.html lasen beide nur als Text, und auch Harry und Marv sahen es nicht.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist selbstredend
    zu beheben.“

WAS DAS MODUL TUT, ohne Modell, in einer Kopie, über die Brücke zu Node (js/jsbruecke.py)
    probe: jede Seite unter src/ laden; vergleichen, was in der Datei steht und was danach noch da ist; dann handeln wie
        ein Mensch: jedes Formular ausfüllen und abschicken, jeden Knopf drücken, drei Handgriffe tief, danach jedes
        Feld mit leeren, zu langen und unsinnigen Angaben, und die Seite mit dem, was sie speicherte, noch einmal laden.
        Ein Fund ist ein Absturz (im Browser: Es geschieht nichts mehr), ein Element, das beim Laden verschwindet, ein
        Formular, das die Seite neu lädt, ein Knopf, auf den niemand hört, eine Datei, die es nicht gibt, und ein Eintrag,
        den die Seite speichert, obwohl niemand etwas eingab (Seite.leer; Welle S106, Kit-BL-728). Gab es die Seite
        schon vor der Kaskade, trägt die Probe mit der Fassung von damals etwas ein und öffnet mit diesen Daten die
        neue: Was der Mensch gespeichert hat, muss noch zu sehen sein (Seite.altdaten; Welle S106, Kit-BL-729). Lässt
        sich das Gespeicherte nicht lesen, sagt die Seite es und hebt es auf (Seite.unlesbar).
    Seit Welle S122 (Kit-BL-777) sieht sich das Kit jede Seite dazu im echten Browser an, denn wie sie aussieht, weiß die
        Brücke nicht: blickprobe.py, mit eigenen Arten von Pannen.
    Melden und beheben wie in PHP und Flutter: im Plan an der Stufe, die es richtet (planer.app_vorab), nach dem Bau als
        Fund mit Test für Frank (absturzprobe.harry, nach_fix), von Hand mit werkbank.py absturzprobe.

GRENZEN
    Die Brücke ist eine Attrappe, kein Browser: Aussehen sieht sie nicht, nur ob ein Stil etwas versteckt; das ist die
    Sache von blickprobe, wenn es Firefox gibt. Braucht der
    Code etwas, das nur ein echter Browser hat (FREMD, Lauf.nur_browser), ist sein Scheitern kein Fund. Ins Netz geht
    nichts: Fragt eine Seite dort etwas (NETZ), zählt nicht, was ohne die Antwort fehlt. Sie läuft höchstens ZEIT_S
    Sekunden.
"""
import contextlib
import importlib.util
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import textwrap
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import bausteine
import blickprobe
import kitpfade
import selbstpruefung

HEUTE, NICHT = "HEAD", "nicht gelaufen"  # wie in appprobe
ZEIT_S = 40
FRIST_S = 10  # so lange darf ein Durchgang dauern
ANSICHTEN = 40  # so viele verschiedene Ansichten geht ein Rundgang höchstens ab
TIEFE = 3
NEBENHER = min(12, max(2, (os.cpu_count() or 2) - 2))
UHR = "2026-03-15T10:00"
TEXT, FRUEHER = "Milch kaufen", "Brot von gestern"  # der zweite steht für das, was schon da war
WERTE = {"number": "5", "range": "5", "date": "2026-03-15", "time": "10:30", "month": "2026-03", "week": "2026-W11",
         "datetime-local": "2026-03-15T10:30", "email": "anna@example.org", "url": "https://example.org",
         "tel": "030 123456", "color": "#336699"}
EXTREM = ("", "   ", "abc", "0", "-1", "1,5", "9" * 20, "x" * 300, "<b>&\"'</b>", "Grüße 🎉", "31.02.2026")
EXTREM_ZAHL = ("", "0", "-1", "1.5", "9" * 20)
WICHTIG = ("form", "input", "select", "textarea", "button", "h1")
FELDER = ("input", "select", "textarea")
KEINE_EINGABE = ("submit", "button", "reset", "image", "hidden", "file")
TIPPEN = ("text", "search", "number", "email", "tel", "url", "textarea")  # Felder, die der Mensch auch leer lassen kann
OFT = 12  # so oft füllt die Probe ein Formular aus, bevor sie es leer abschickt: Ein Ratespiel ist dann zu Ende
ARTEN = {"start": "kritisch", "weg": "kritisch", "laden": "kritisch", "altdaten": "kritisch", "neu": "hoch",
         "bedienen": "hoch", "haengt": "hoch", "tot": "hoch", "sichtbar": "hoch", "fehlt": "mittel", "eingabe": "mittel",
         "leer": "mittel", "unlesbar": "mittel", **blickprobe.ARTEN}
ARTEN = dict(sorted(ARTEN.items(), key=lambda a: ("kritisch", "hoch", "mittel").index(a[1])))
NETZ = ("fetch ins Netz", "XMLHttpRequest", "WebSocket", "EventSource")  # wie die Brücke es nennt (Lauf.nur_browser)
FREMD = """innerHTML outerHTML insertAdjacentHTML setHTML setHTMLUnsafe write writeln createTreeWalker createNodeIterator
    evaluate caretPositionFromPoint queryCommandState adoptedStyleSheets getAnimations exitPointerLock requestPointerLock
    compareDocumentPosition isEqualNode isSameNode getAttributeNode setAttributeNode computedStyleMap assignedNodes
    assignedSlot assignedElements getBBox getTotalLength getPointAtLength createSVGPoint captureStream setRangeText
    showPicker moveBefore requestPictureInPicture dataTransfer clipboardData CSSStyleSheet DataTransfer DOMRect DOMPoint
    DOMMatrix MediaSource MediaStream PaymentRequest cookieStore trustedTypes scheduler EyeDropper Highlight Range
    showOpenFilePicker showSaveFilePicker SpeechRecognition webkitSpeechRecognition webkitRequestAnimationFrame""".split()
_FREMD = re.compile(rf"\b(?:{'|'.join(FREMD)})\b")
_KEINE_FUNKTION = re.compile(r"(\w+) is not (?:a function|defined|a constructor)")
_REGEL = re.compile(r"([^{}]+)\{([^{}]*)\}")
_VERSTECKT = re.compile(r"(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*hidden)", re.IGNORECASE)
_ZEIGT = re.compile(r"(?:^|;)\s*display\s*:\s*(?!none)[a-z]", re.IGNORECASE)
_VERWEIS = re.compile(r"<(link|script|img|a|audio|video|source)\b([^>]*)>", re.IGNORECASE)
_MODUL = re.compile(r"""(?:\bfrom\s*|\bimport\s*\(?\s*)["'](\.{1,2}/[^"']+)["']""")
_BRUECKE = []


@dataclass(frozen=True)
class Griff:
    """Ein Handgriff: was der Mensch tut (satz), seine Ereignisse für die Brücke, und das Feld mit dem Wert, um den es
    geht. knopf: der Selektor eines Knopfs, der nur über einen Zuhörer etwas tut."""
    satz: str
    ereignisse: tuple
    feld: str = ""
    wert: str | None = None
    knopf: str = ""

    @property
    def kurz(self):
        """Woran man ihn von einem anderen unterscheidet: der Wert in seinem Feld oder die Tat."""
        return self.satz if self.wert is None else f"in „{self.feld}“ {_zeige(self.wert)}"


@dataclass
class Panne:
    """Eine Ursache: art (Schlüssel von ARTEN), die Seite, die Handgriffe bis dahin, Klasse, Meldung und Stellen des
    Fehlers, das geleerte Element oder die Regel im Stil (stelle), was verschwindet, fehlt oder nichts tut (was: Namen,
    wahl: Selektoren dazu), der Speicher am Anfang und die Dateien, in denen es sich richten lässt. selbst: Der Code wirft
    den Fehler selbst (throw), und niemand fängt ihn. davor: die Handgriffe in der Fassung von vor der Kaskade."""
    art: str
    seite: str
    griffe: tuple = ()
    klasse: str = ""
    meldung: str = ""
    stellen: list = field(default_factory=list)
    stelle: str = ""
    selbst: bool = False
    was: list = field(default_factory=list)
    wahl: list = field(default_factory=list)
    speicher: dict = field(default_factory=dict)
    dateien: list = field(default_factory=list)
    ebenso: list = field(default_factory=list)
    davor: tuple = ()

    @property
    def schweregrad(self):
        return ARTEN[self.art]


def _bruecke(ort):
    """Die Brücke zu Node aus js/ mit ort als Wurzel, als eigenes Modul, nie das der Tests (wie altbestand.bruecke)."""
    if not _BRUECKE:
        pfad = Path(__file__).resolve().parent / "js" / "jsbruecke.py"
        spec = importlib.util.spec_from_file_location("werkbank_jsbruecke", pfad)
        modul = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = modul
        spec.loader.exec_module(modul)
        modul.FRIST_S = FRIST_S
        _BRUECKE.append(modul)
    _BRUECKE[0].WURZEL = Path(ort).resolve()
    return _BRUECKE[0]


def _lies(pfad):
    return pfad.read_text(encoding="utf-8", errors="replace") if pfad.is_file() else ""


def _module(ort, seite):
    """Die Module, die eine Seite lädt, auch über andere, das nächste zuerst; relativ zur Wurzel."""
    ordner = posixpath.dirname(seite)
    offen = [posixpath.normpath(posixpath.join(ordner, m)) for m in
             re.findall(r"<script\b[^>]*\bsrc=[\"']([^\"':]+)[\"']", _lies(Path(ort) / seite), re.IGNORECASE)]
    for modul in offen:
        for ziel in _MODUL.findall(_lies(Path(ort) / modul)):
            ziel = posixpath.normpath(posixpath.join(posixpath.dirname(modul), ziel))
            if ziel not in offen:
                offen.append(ziel)
    return [m for m in offen if (Path(ort) / m).is_file()]


def _fehlende(ort, seite):
    """Stil, Skript, Bild und Seite, auf die sie zeigt und die es nicht gibt."""
    text = re.sub(r"<!--.*?-->", "", _lies(Path(ort) / seite), flags=re.DOTALL)
    raus = []
    for tag, rest in _VERWEIS.findall(text):
        m = re.search(r"\b(?:href|src)\s*=\s*[\"']([^\"'#?]+)", rest)
        ziel = m.group(1).strip() if m else ""
        if not ziel or re.match(r"[a-z][a-z0-9+.-]*:|//", ziel, re.IGNORECASE):
            continue
        if tag.lower() == "link" and "stylesheet" not in rest or tag.lower() == "a" and not ziel.endswith(".html"):
            continue
        pfad = posixpath.normpath(posixpath.join("" if ziel.startswith("/") else posixpath.dirname(seite), ziel.lstrip("/")))
        if not (Path(ort) / pfad).is_file():
            raus.append(ziel)
    return list(dict.fromkeys(raus))


def _regeln(ort, seite):
    """[(Datei, Selektor, was darin steht)] aus dem Stil der Seite, ohne das unter @media."""
    raus = []
    for tag, rest in _VERWEIS.findall(_lies(Path(ort) / seite)):
        m = re.search(r"\bhref\s*=\s*[\"']([^\"'#?:]+)", rest)
        if tag.lower() != "link" or not m:
            continue
        datei = posixpath.normpath(posixpath.join(posixpath.dirname(seite), m.group(1)))
        text = re.sub(r"/\*.*?\*/", "", _lies(Path(ort) / datei), flags=re.DOTALL)
        text = re.sub(r"@[^{};]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", text)
        raus += [(datei, w.strip(), regel) for wahl, regel in _REGEL.findall(text) for w in wahl.split(",")]
    return raus


class Seite:
    """Die Durchgänge auf einer Seite der Kopie."""

    def __init__(self, ort, pfad, ende, text=TEXT):
        self.ort, self.pfad, self.ende, self.text, self.b = Path(ort), pfad, ende, text, _bruecke(ort)
        self.module = _module(ort, pfad)
        self.code = "\n".join(_lies(self.ort / m) for m in self.module)
        self.regeln = _regeln(ort, pfad)
        self.durchgaenge, self.pannen, self.unbekannt, self.geklickt = 0, {}, set(), {}

    def spiele(self, griffe=(), speicher=None, module=True, **weiter):
        """(Lauf, None) oder (None, (Klasse, Meldung, Stelle)); beides None nach der Zeit oder wenn die Attrappe etwas
        nicht kennt, das ein Browser kann."""
        if time.monotonic() > self.ende:
            return None, None
        self.durchgaenge += 1
        try:
            lauf = self.b.im_seite(self.pfad, ereignisse=[e for g in griffe for e in g.ereignisse], uhr=UHR,
                                   speicher=speicher, module=module, **weiter)
            self.unbekannt.update(lauf.nur_browser)
            return lauf, None
        except self.b.JsFehler as e:
            self.unbekannt.update(e.nur_browser)
            fremd = self._fremd(e)
            if fremd:
                self.unbekannt.add(fremd)
            if fremd or any(n in NETZ for n in e.nur_browser):  # ohne die Antwort aus dem Netz geht es eben nicht weiter
                return None, None
            return None, (e.name, " ".join(e.nachricht.split()), e.stellen)
        except RuntimeError as e:
            return None, ("Haengt" if "nie endet" in str(e) else "Abbruch", str(e)[:300], [])

    def _fremd(self, e):
        """Was der Code hier brauchte und nur ein echter Browser hat, sonst leer."""
        m = _KEINE_FUNKTION.search(e.nachricht)
        if m and m.group(1) in FREMD:
            return m.group(1)
        if "gibt es in der Brücke nur" in e.nachricht:
            return "innerHTML"
        m = _FREMD.search(self._zeile(e.stellen))
        return m.group(0) if m and e.name in ("TypeError", "ReferenceError") else ""

    def _zeile(self, stellen):
        """Die Zeile im Code, in der ein Fehler entstand."""
        datei, _, zeile = (stellen or [""])[0].rpartition(":")
        zeilen = _lies(self.ort / datei).splitlines() if datei else []
        return zeilen[int(zeile) - 1] if zeile.isdigit() and 0 < int(zeile) <= len(zeilen) else ""

    def alle(self, folgen, speicher=None):
        """Spielt jede Folge von Handgriffen, mehrere zugleich."""
        with ThreadPoolExecutor(NEBENHER) as gruppe:
            return list(gruppe.map(lambda f: self.spiele(f, speicher), folgen))

    def melde(self, art, griffe, fehler, speicher=None):
        """Trägt den Fehler ein: je Ursache einmal, mit dem kürzesten Weg."""
        klasse, meldung, stellen = fehler
        if klasse == "SeiteNeuGeladen":
            art = "neu"
        elif klasse == "Haengt":
            art = "haengt"
        k = (klasse, re.sub(r"\d+", "#", meldung), *stellen[:1])
        da = self.pannen.get(k)
        if da is None:
            self.pannen[k] = Panne(art, self.pfad, tuple(griffe), klasse, meldung, stellen,
                                   selbst=bool(re.search(r"\bthrow\b", self._zeile(stellen))), speicher=dict(speicher or {}))
        elif len(da.ebenso) < 3 and griffe and griffe[-1].kurz not in [w[-1].kurz for w in (da.griffe, *da.ebenso) if w]:
            da.ebenso.append(tuple(griffe))

    # --- was auf der Seite steht ---

    def sichtbar(self, lauf):
        """[(Element, Weg)] für alles, was der Mensch sieht, soweit die Attrappe es weiß."""
        weg = [id(k) for _, _, treffer in self.nach_stil(lauf, _VERSTECKT) for k in treffer]
        return [(k, w) for k, w in self.b._wege([lauf.dom])
                if not self.b.versteckt(w, lambda knoten: id(knoten) in weg or _VERSTECKT.search(
                    knoten["attribute"].get("style", "")))]

    def nach_stil(self, lauf, muster):
        """[(Datei, Selektor, die Elemente dazu)] für jede Regel im Stil, in der muster steht."""
        raus = []
        for datei, wahl, regel in self.regeln:
            if muster.search(regel):
                try:
                    raus.append((datei, wahl, lauf.alle(wahl)))
                except self.b.BrueckenFehler:  # ein Selektor, den die Brücke nicht kennt, etwa mit :hover
                    pass
        return raus

    def trotzdem_sichtbar(self, ansichten):
        """Ein Element, das das Programm mit hidden versteckt und das der Stil trotzdem zeigt: Eine Regel mit display
        gilt im Browser stärker als hidden, wenn [hidden] nicht selbst mit !important dasteht."""
        if any("[hidden]" in wahl and re.search(r"display\s*:\s*none\s*!important", regel) for _, wahl, regel in self.regeln):
            return
        for griffe, lauf in ansichten:
            wege = {id(k): w for k, w in self.b._wege([lauf.dom]) if "hidden" in k["attribute"]}
            for datei, wahl, treffer in self.nach_stil(lauf, _ZEIGT):
                for k in treffer:
                    if id(k) in wege and f"sichtbar {wahl}" not in self.pannen:
                        self.pannen[f"sichtbar {wahl}"] = Panne(
                            "sichtbar", self.pfad, griffe, stelle=datei, was=[self._teil(lauf, k, wege[id(k)])], wahl=[wahl],
                            dateien=[datei])

    def _teil(self, lauf, knoten, weg):
        """Ein Teil der Seite mit seinem Artikel, etwa der Knopf „Raten“."""
        art = {"form": "das Formular", "h1": "die Überschrift", "button": "der Knopf"}.get(
            knoten["tag"], "das Feld" if knoten["tag"] in FELDER else "der Teil")
        return art if knoten["tag"] == "form" else f"{art} „{self.name(lauf, knoten, weg)}“"

    def wahl(self, lauf, weg):
        """Ein Selektor, der genau dieses Element trifft: seine id, sonst der Weg ab der nächsten id darüber."""
        teile = []
        for tiefe in range(len(weg), 0, -1):
            alle, i = weg[tiefe - 1]
            kennung = alle[i]["id"]
            if re.fullmatch(r"[\w-]+", kennung) and len(lauf.alle(f"#{kennung}")) == 1:
                return " > ".join([f"#{kennung}", *teile])
            if tiefe == 1:
                break
            teile.insert(0, f"{alle[i]['tag']}:nth-child({i + 1})")
        return " > ".join(["body", *teile])

    def name(self, lauf, knoten, weg):
        """Wie der Mensch das Element nennt: seine Aufschrift, bei einem Feld die daneben."""
        eigen = knoten["attribute"]
        if knoten["tag"] in FELDER and eigen.get("type") not in KEINE_EINGABE:
            label = lauf.alle(f'label[for="{knoten["id"]}"]') if knoten["id"] else []
            label += [alle[i] for alle, i in weg[:-1] if alle[i]["tag"] == "label"]
            name = self.b._worte(label[0]) if label else ""
        else:
            name = self.b._worte(knoten)
        name = " ".join((name or eigen.get("aria-label") or eigen.get("placeholder") or eigen.get("value")
                         or eigen.get("title") or eigen.get("name") or knoten["id"] or knoten["klasse"]
                         or knoten["tag"]).split()).rstrip(":")
        return name[:57] + " …" if len(name) > 60 else name

    # --- was der Mensch tut ---

    def _schreiben(self, lauf, knoten, weg, wert=None):
        """Das Ereignis, das ein Feld ausfüllt, oder None; wert statt eines üblichen."""
        art = knoten["attribute"].get("type", "text").lower() if knoten["tag"] == "input" else knoten["tag"]
        wahl, eigen = self.wahl(lauf, weg), knoten["attribute"]
        if "disabled" in eigen or "readonly" in eigen or art in KEINE_EINGABE:
            return None
        if art in ("checkbox", "radio"):
            return (wahl, "input", True)
        if art == "select":
            offen = [o for o in knoten["kinder"] if o["tag"] == "option" and "disabled" not in o["attribute"]]
            offen += [o for g in knoten["kinder"] if g["tag"] == "optgroup" for o in g["kinder"]]
            return (wahl, "input", offen[-1]["attribute"].get("value", self.b._worte(offen[-1]))) if offen else None
        if wert is None:
            wert = WERTE.get(art, self.text)
            grenze = eigen.get("max" if art in ("number", "range") and eigen.get("max", "").isdigit()
                               and int(eigen["max"]) < 5 else "min", "")
            if art in ("number", "range") and grenze.isdigit() and (int(grenze) > 5 or eigen.get("max") == grenze):
                wert = grenze
        return (wahl, "input", wert)

    def formulare(self, lauf, sicht):
        """[(Formular, sein Weg, [(Feld, Weg)], der Knopf mit Weg oder None)] für jedes Formular, das zu sehen ist; am
        Ende die Felder ohne Formular mit dem Formular None."""
        raus = []
        for form, weg in [(k, w) for k, w in sicht if k["tag"] == "form"]:
            darin = [(k, w) for k, w in sicht if len(w) > len(weg) and w[:len(weg)] == weg]
            felder = [(k, w) for k, w in darin if k["tag"] in FELDER and self._schreiben(lauf, k, w)]
            knopf = next(((k, w) for k, w in darin if "disabled" not in k["attribute"] and (
                k["tag"] == "button" and k["attribute"].get("type", "submit") == "submit"
                or k["tag"] == "input" and k["attribute"].get("type") == "submit")), None)
            raus.append((form, weg, felder, knopf))
        drin = [w for _, weg, _, _ in raus for _, w in sicht if w[:len(weg)] == weg]
        lose = [(k, w) for k, w in sicht if k["tag"] in FELDER and w not in drin and self._schreiben(lauf, k, w)]
        return raus + ([(None, None, lose, None)] if lose else [])

    def abschicken(self, lauf, formular, anders=None):
        """Ein Formular ausfüllen und abschicken, ein Feld davon mit anders = (Weg, Wert)."""
        form, weg, felder, knopf = formular
        tun, namen, feld = [], [], ""
        for k, w in felder:
            wert = anders[1] if anders and anders[0] == w else None
            tun.append(self._schreiben(lauf, k, w, wert))
            namen.append(f"„{self.name(lauf, k, w)}“")
            feld = self.name(lauf, k, w) if wert is not None else feld
        satz = f"{_und(namen)} ausfüllen" if namen else ""
        if form is not None:
            tun.append((self.wahl(lauf, knopf[1]), "click") if knopf else (self.wahl(lauf, weg), "submit"))
            druck = f"„{self.name(lauf, *knopf)}“ drücken" if knopf else "Enter drücken"
            satz = f"{satz} und {druck}" if satz else druck
        return Griff(satz, tuple(tun), feld, anders[1] if anders else None)

    def taten(self, lauf, tief):
        """Was der Mensch in dieser Ansicht tun kann. Von vielen gleichen Elementen nebeneinander, etwa den Feldern eines
        Bretts, nimmt er das erste, eins in der Mitte und das letzte."""
        sicht = self.sichtbar(lauf)
        formulare = self.formulare(lauf, sicht)
        raus = [self.abschicken(lauf, f) for f in formulare if f[2] or f[3]]
        schickt = [f[3][1] for f in formulare if f[3]]
        gruppen = {}
        for k, w in sicht:
            eigen, art = k["attribute"], k["attribute"].get("type", "").lower()
            knopf = k["tag"] == "button" or k["tag"] == "input" and art in ("button", "submit", "reset")
            anders = (k["tag"] == "summary" or eigen.get("role") == "button" or k["tag"] == "a" and
                      eigen.get("href", "#").startswith("#")
                      or "aria-label" in eigen and k["tag"] in ("div", "span", "td", "li", "img"))
            if (knopf or anders) and "disabled" not in eigen and w not in schickt:
                gruppen.setdefault((k["tag"], k["klasse"].split(" ")[0], len(w), id(w[-1][0]) if not k["id"] else k["id"]),
                                   []).append((k, w, knopf))
        for gruppe in gruppen.values():
            for k, w, knopf in gruppe if len(gruppe) < 4 else (gruppe[0], gruppe[len(gruppe) // 2], gruppe[-1]):
                wahl, eigen = self.wahl(lauf, w), k["attribute"]
                selbst = ("popovertarget", "commandfor", "command", "form", "onclick")  # dann tut es schon der Browser
                allein = knopf and not any(n in eigen for n in selbst) and (
                    eigen.get("type") == "button" or not any(alle[i]["tag"] == "form" for alle, i in w))
                raus.append(Griff(f"„{self.name(lauf, k, w)}“ drücken", ((wahl, "click"),), knopf=wahl if allein else ""))
        for f in formulare:
            if f[0] is None and len(f[2]) > 1:
                raus += [Griff(f"„{self.name(lauf, k, w)}“ ausfüllen", (self._schreiben(lauf, k, w),)) for k, w in f[2]]
        if tief < 2 and re.search(r"\bset(?:Timeout|Interval)\b|\brequestAnimationFrame\b", self.code):
            raus.append(Griff("drei Sekunden warten", (self.b.warte(3000),)))
        # Welle S124 (Kit-BL-786): Ein Knopf, der erst beim Rollen kommt, war hier nie zu sehen
        if tief < 2 and re.search(r"[\"'`]scroll[\"'`]|\bonscroll\b", self.code) and not lauf.gerollt:
            raus.append(Griff("nach unten rollen", (self.b.rolle(400),)))
        if tief < 2 and re.search(r"\bkey(?:down|up|press)\b", self.code):
            raus.append(Griff("die Pfeiltasten, die Leertaste, Enter und Esc drücken", tuple(
                ("body", "keydown", t) for t in ("ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", " ", "Enter", "Escape"))))
        return raus

    # --- der Rundgang ---

    def rundgang(self, art="", speicher=None, tiefe=TIEFE, hoechstens=ANSICHTEN):
        """Geht die Ansichten ab, die kurzen Wege zuerst: [(Handgriffe, Lauf)]. art: wie ein Absturz heißt, wenn schon
        etwas gespeichert war."""
        offen, gesehen, ansichten = [()], set(), []
        for tief in range(tiefe + 1):
            naechste = []
            for griffe, (lauf, fehler) in zip(offen, self.alle(offen, speicher)):
                if fehler:
                    self.melde(art or ("bedienen" if griffe else "start"), griffe, fehler, speicher)
                if lauf is None:
                    continue
                if griffe and griffe[-1].knopf and not art:
                    self.geklickt.setdefault(griffe[-1].knopf, []).append((lauf.zuhoerer[-1], griffe))
                k = re.sub(r"\d+", "#", json.dumps(lauf.dom, ensure_ascii=False, sort_keys=True))
                if k in gesehen or len(gesehen) >= hoechstens:
                    continue
                gesehen.add(k)
                ansichten.append((griffe, lauf))
                if tief < tiefe:
                    naechste += [(*griffe, g) for g in self.taten(lauf, tief)]
            offen = naechste
        return ansichten

    def verschwunden(self, danach):
        """Was in der Datei der Seite steht und nach dem Laden weg ist: Formulare, Felder, Knöpfe, die Überschrift."""
        vorher, _ = self.spiele(module=False)
        if vorher is None:
            return
        weg = []
        for k, w in self.sichtbar(vorher):
            if k["tag"] not in WICHTIG:
                continue
            gleich = danach.alle(f'[id="{k["id"]}"]') if k["id"] else danach.alle(k["tag"])
            if not gleich or not k["id"] and len(gleich) < len(vorher.alle(k["tag"])) and not any(
                    self.b._worte(g) == self.b._worte(k) and g["attribute"] == k["attribute"] for g in gleich):
                weg.append((k, w))
        if not weg:
            return
        gemeinsam = weg[0][1][:-1]
        for _, w in weg:
            while w[:len(gemeinsam)] != gemeinsam:
                gemeinsam = gemeinsam[:-1]
        while len(gemeinsam) > 1 and not (gemeinsam[-1][0][gemeinsam[-1][1]]["id"]
                                          and danach.alle(f'[id="{gemeinsam[-1][0][gemeinsam[-1][1]]["id"]}"]')):
            gemeinsam = gemeinsam[:-1]
        wurzel = gemeinsam[-1][0][gemeinsam[-1][1]]
        rest = " ".join(self.b._worte(danach.dom).split())
        self.pannen["weg"] = Panne(
            "weg", self.pfad, meldung=rest[:120], stelle=wurzel["id"], was=[self._teil(vorher, k, w) for k, w in weg],
            wahl=[f"#{k['id']}" if re.fullmatch(r"[\w-]+", k["id"]) else k["tag"] for k, _ in weg])

    def tote(self):
        """Ein Knopf, auf den in keiner Ansicht jemand hört."""
        for wahl, klicks in self.geklickt.items():
            if not any(zahl for zahl, _ in klicks):
                griffe = min((g for _, g in klicks), key=len)
                self.pannen[f"tot {wahl}"] = Panne("tot", self.pfad, griffe, was=[griffe[-1].satz.removesuffix(" drücken")],
                                                   wahl=[wahl])

    def eingaben(self, ansichten):
        """Jedes Feld jedes Formulars einmal mit jedem Wert aus EXTREM, die anderen richtig ausgefüllt."""
        gesehen, folgen = set(), []
        for griffe, lauf in ansichten:
            for f in self.formulare(lauf, self.sichtbar(lauf)):
                for k, w in f[2]:
                    art = k["attribute"].get("type", "text").lower() if k["tag"] == "input" else k["tag"]
                    schluessel = (self.wahl(lauf, w), art)
                    if schluessel in gesehen or art in ("checkbox", "radio", "select"):
                        continue
                    gesehen.add(schluessel)
                    folgen += [(*griffe, self.abschicken(lauf, f, (w, x)))
                               for x in (EXTREM_ZAHL if art in ("number", "range") else EXTREM)]
        for griffe, (_, fehler) in zip(folgen, self.alle(folgen)):
            if fehler:
                self.melde("eingabe", griffe, fehler)

    def leer(self, ansichten):
        """Welle S106 (Kit-BL-728): Ein Formular, in dem nichts steht, speichert nichts, weder gleich noch nachdem der
        Mensch es OFT mal ausgefüllt hat. Im Probeprojekt trug nach dem Sieg jeder weitere Druck auf „Raten“ denselben Sieg
        noch einmal in die Bestenliste ein; jeder Test war grün. Alles in einem Durchgang, denn im nächsten hat das Spiel
        eine andere Zahl."""
        gesehen = set()
        for griffe, lauf in ansichten:
            for form, _, felder, knopf in self.formulare(lauf, self.sichtbar(lauf)):
                arten = [k["attribute"].get("type", "text").lower() if k["tag"] == "input" else k["tag"] for k, _ in felder]
                wahlen = tuple(self.wahl(lauf, w) for _, w in felder)
                if form is None or not knopf or not felder or wahlen in gesehen or not set(arten) <= set(TIPPEN):
                    continue
                gesehen.add(wahlen)
                klick, name = (self.wahl(lauf, knopf[1]), "click"), self.name(lauf, *knopf)
                namen = _und(f"„{self.name(lauf, k, w)}“" for k, w in felder)
                nichts = Griff(f"„{name}“ drücken, ohne etwas einzutragen", (*((w, "input", "") for w in wahlen), klick))
                oft = Griff(f"{OFT}-mal {namen} ausfüllen (1, 2, 3 und so weiter) und „{name}“ drücken", tuple(
                    e for i in range(1, OFT + 1) for e in
                    (*((w, "input", str(i) if a == "number" else WERTE.get(a, f"{TEXT} {i}"))
                       for w, a in zip(wahlen, arten)), klick)))
                for davor in ((), (oft,)):
                    weg = (*griffe, *davor, nichts)
                    danach, _ = self.spiele(weg, zwischen=sum(len(g.ereignisse) for g in weg[:-1]))
                    neu = danach and _dazugekommen(danach.zwischen, danach.speicher)
                    if neu and any(k and self.wahl(danach, k[1]) == klick[0]
                                   for *_, k in self.formulare(danach, self.sichtbar(danach))):  # sonst kann es niemand
                        self.pannen[f"leer {klick[0]}"] = Panne("leer", self.pfad, weg, was=[name], wahl=[*neu[0]],
                                                               meldung=neu[1])
                        break

    def noch_einmal(self, ansichten):
        """Die Seite neu laden mit dem, was sie im Browser gespeichert hat."""
        voll = [(griffe, lauf.speicher) for griffe, lauf in ansichten if lauf.speicher]
        for griffe, speicher in voll[:1] + voll[-1:]:
            _, fehler = self.spiele(speicher=speicher)
            if fehler:
                self.melde("laden", griffe, fehler, speicher)

    def steht(self, text, lauf):
        """Ob der Mensch den Text auf der Seite liest, auch in einem Feld."""
        worte = self.b._worte
        return any(text in str(k["wert"]) or text in worte(k) and not any(text in worte(c) for c in k["kinder"])
                   for k, _ in self.sichtbar(lauf))

    def hinterlaesst(self):
        """Was diese Fassung behält, wenn der Mensch etwas einträgt: (Handgriffe, Speicher, der Text, wenn er ihn beim
        nächsten Öffnen noch liest, sonst leer); None, wenn sie nichts speichert. Am besten der kürzeste Weg mit Text,
        sonst der, nach dem am meisten gespeichert ist."""
        raus = []
        for griffe, lauf in self.rundgang(tiefe=2, hoechstens=12):
            danach = self.spiele(speicher=lauf.speicher)[0] if lauf.speicher else None
            if danach is not None:
                raus.append((griffe, lauf.speicher, self.text if self.steht(self.text, danach) else ""))
        return max(raus, key=lambda x: (bool(x[2]), 0 if x[2] else sum(map(len, x[1].values()))), default=None)

    def altdaten(self, frueher):
        """Welle S106 (Kit-BL-729): Was der Mensch mit der Fassung von vor der Kaskade gespeichert hat, zeigt die neue
        noch, gleich oder höchstens zwei Handgriffe weiter, und nichts davon lässt sie abstürzen (wie
        appprobe._altdaten)."""
        davor, speicher, text = frueher
        vorher = set(self.pannen)
        ansichten = self.rundgang("altdaten", speicher, tiefe=2, hoechstens=12)
        neu = [p for k, p in self.pannen.items() if k not in vorher]
        weg = text and ansichten and not any(self.steht(text, lauf) for _, lauf in ansichten)
        if weg and not neu:  # stürzt sie mit den alten Daten ab, ist das der Fund
            self.pannen["altdaten"] = Panne("altdaten", self.pfad, was=[text], speicher=speicher)
            neu = [self.pannen["altdaten"]]
        for p in neu:
            p.davor = davor

    def lesbar(self, lauf):
        """Jeder Text, den der Mensch auf der Seite liest, und was ein Fenster (alert) sagte."""
        return {" ".join(self.b._worte(k).split()) for k, _ in self.sichtbar(lauf) if not k["kinder"]} | {
            z for z in lauf.konsole if z.startswith("alert")}

    def unlesbar(self):
        """Welle S106 (Kit-BL-729): Lässt sich nicht lesen, was gespeichert ist, sagt die Seite es, und der nächste Eintrag
        überschreibt es nicht. In der Einkaufsliste der Probe löschte „Die Liste ist leer.“ die Meldung sofort wieder. Nur
        wenn die Seite zeigt, was der Mensch eintrug: Eine gemerkte Farbe braucht keine Meldung. Stürzt sie davon ab, geht
        nichts verloren, und das ist hier kein Fund."""
        griffe, speicher, text = self.hinterlaesst() or ((), {}, "")
        kaputt = {k: w.replace(text, FRUEHER)[:-1] for k, w in speicher.items() if text and text in w and w[:1] in "[{"}
        if not kaputt:
            return
        da = {**speicher, **kaputt}
        lauf, leer, weiter = (self.spiele(*x)[0] for x in (((), da), (), (griffe, da)))
        if not lauf or not leer or not weiter:
            return
        weg = [w for w in kaputt.values() if not any(x in s for s in weiter.speicher.values()
                                                     for x in (w, json.dumps(w, ensure_ascii=False)[1:-1]))]
        if weg or self.lesbar(lauf) <= self.lesbar(leer):
            self.pannen["unlesbar"] = Panne("unlesbar", self.pfad, griffe if weg else (), was=weg, speicher=da,
                                            wahl=sorted(self.lesbar(leer) - {""})[:4])

    def alles(self, frueher=None):
        """Der ganze Gang; danach stehen in pannen nur Fehler, die sich wiederholen. frueher: hinterlaesst der Fassung von
        vor der Kaskade."""
        ansichten = self.rundgang()
        if not self.unbekannt.intersection(NETZ):  # was erst eine Antwort aus dem Netz füllt, fehlt hier zu Recht
            if ansichten and ansichten[0][0] == ():
                self.verschwunden(ansichten[0][1])
            self.tote()
        self.trotzdem_sichtbar(ansichten)
        self.eingaben(ansichten)
        self.leer(ansichten)
        self.noch_einmal(ansichten)
        if frueher:
            self.altdaten(frueher)
        if any(lauf.speicher for _, lauf in ansichten):
            self.unlesbar()
        for k, p in list(self.pannen.items()):
            if p.klasse and self.spiele(() if p.art == "laden" else p.griffe, p.speicher or None)[1] is None:
                del self.pannen[k]  # Zufall oder die Zeit ist um
            else:
                p.dateien = p.dateien or self.dateien(p)
        return len(ansichten)

    def dateien(self, p):
        """Wo der Fix hingehört: wo der Fehler entstand; wirft der Code ihn selbst, zuerst, wer ihn am DOM fangen muss;
        sonst, wo das Programm auf den Knopf oder das Formular hört; verschwindet etwas, die Seite und wer das geleerte
        Element nennt."""
        am_dom = [m for m in self.module if "/logik/" not in m and "/daten/" not in m]
        texte = {m: _lies(self.ort / m) for m in am_dom}
        if p.art == "weg":
            muster = rf"[\"'#]{re.escape(p.stelle)}[\"'\]]" if p.stelle else r"\bbody\b"
            return [self.pfad, *([m for m in am_dom if re.search(muster, texte[m])] or am_dom[:1])]
        if p.art == "altdaten":  # wer liest, übersetzt auch, was früher anders aussah
            liest = [m for m in self.module if "localStorage" in _lies(self.ort / m)]
            return list(dict.fromkeys([*liest, *(s.rpartition(":")[0] for s in p.stellen), *am_dom[:1]]))[:3]
        if p.art == "unlesbar":  # aufheben muss es, wer liest; melden, wer ihn ruft
            liest = [m for m in self.module if "localStorage" in _lies(self.ort / m)]
            faengt = [m for m in am_dom if re.search(r"\bcatch\b", texte[m])] or am_dom[:1]
            return list(dict.fromkeys([*liest, *faengt] if p.was else [*faengt, *liest]))[:3]
        if p.stellen:
            wege = list(dict.fromkeys(s.rpartition(":")[0] for s in p.stellen))
            return sorted(wege, key=lambda d: "/logik/" in d)[:3] if p.selbst else wege[:3]
        ids = [w[1:] for g in p.griffe[-1:] for e in g.ereignisse for w in e[0].split(" > ")[:1] if w.startswith("#")]
        hoert = [m for m in am_dom if re.search(r"addEventListener|\.on(?:click|submit)\b", texte[m])]
        nennt = [m for m in am_dom if any(re.search(rf"[\"'#]{re.escape(i)}[\"']", texte[m]) for i in ids)]
        return list(dict.fromkeys([*[m for m in hoert if m in nennt], *hoert, *nennt, *am_dom[:1], self.pfad]))[:3]


def _listen(wert, weg):
    """Jede Liste in einem gespeicherten Wert mit ihrem Weg: (Schlüssel, Name im Objekt …)."""
    if isinstance(wert, list):
        yield weg, wert
    elif isinstance(wert, dict):
        for name, w in wert.items():
            yield from _listen(w, (*weg, name))


def _ohne_inhalt(eintrag):
    """Ob in einem Eintrag nur leerer Text steht, etwa "" oder {"name": "", "erledigt": false}. Eine große Zahl ist eine
    Uhrzeit, und die ist ein Inhalt: Wer um 10 Uhr ein Glas trank, darf die Notiz dazu leer lassen."""
    werte, offen = [], [eintrag]
    while offen:
        w = offen.pop()
        if isinstance(w, (dict, list)):
            offen += w.values() if isinstance(w, dict) else w
        else:
            werte.append(w)
    voll = [w for w in werte if isinstance(w, str) and w.strip()
            or isinstance(w, (int, float)) and not isinstance(w, bool) and abs(w) > 1e11]
    return not voll and any(w is None or isinstance(w, str) for w in werte)


def _dazugekommen(davor, danach):
    """(Weg der Liste, was geschah), wenn in einer gespeicherten Liste genau ein Eintrag dazukam, den niemand eingegeben
    hat: Es steht nichts darin, oder er stand schon da. Sonst None."""
    for schluessel, text in danach.items():
        try:
            alt = dict(_listen(json.loads(davor.get(schluessel, "null")), (schluessel,)))
            neu = dict(_listen(json.loads(text), (schluessel,)))
        except ValueError:
            continue
        for weg, liste in neu.items():
            vorher, rest = alt.get(weg, []), list(liste)
            for e in vorher:
                if e in rest:
                    rest.remove(e)
            if len(liste) != len(vorher) + 1 or len(rest) != 1:
                continue
            was = "derselbe wie einer davor" if rest[0] in vorher else "ohne Inhalt" if _ohne_inhalt(rest[0]) else ""
            if was:
                eintrag = json.dumps(rest[0], ensure_ascii=False)
                zahl = f"{len(liste)} {'Eintrag' if len(liste) == 1 else 'Einträge'} statt {len(vorher)}"
                return weg, f"Unter „{'“, „'.join(weg)}“ sind danach {zahl}, der neue {was}: {eintrag[:200]}"
    return None


def _seiten(ort):
    """Die Seiten unter src/, die Startseite zuerst."""
    src = Path(ort) / kitpfade.produktivcode()
    alle = sorted(p.relative_to(ort).as_posix() for p in src.rglob("*.html")) if src.is_dir() else []
    return sorted(alle, key=lambda s: (s.count("/"), not s.endswith("/index.html"), s))


def _frueher(wurzel, plan, ende):
    """{Seite: Seite.hinterlaesst} der Fassung von vor der Kaskade, zu der plan gehört (HEUTE: wie sie committet ist);
    leer, wenn es keine gab oder sie nicht läuft. Das hält die Probe nie auf."""
    raus = {}
    with contextlib.suppress(OSError, RuntimeError, ValueError, subprocess.SubprocessError, tarfile.TarError,
                             bausteine.BausteinFehler), \
            tempfile.TemporaryDirectory(prefix="werkbank-kopie-", ignore_cleanup_errors=True) as ort:
        sha = plan if plan == HEUTE else plan and bausteine.vor_dem_plan(wurzel, plan)
        if not sha or ".html" not in bausteine.git(wurzel, "ls-tree", "-r", "--name-only", sha, "--",
                                                   kitpfade.produktivcode()):
            return raus
        bausteine.fassung(wurzel, sha, ort)
        for pfad in _seiten(ort):
            seite = Seite(ort, pfad, ende, FRUEHER)
            behaelt = seite.hinterlaesst() if "localStorage" in seite.code else None
            if behaelt:
                raus[pfad] = behaelt
    return raus


def probe(wurzel, plan=None, zeit_s=ZEIT_S, stufen=None):
    """(Pannen, die schwersten zuerst; ein Satz zum Lauf). In einer Kopie des Arbeitsbaums. stufen (planer._stufen): die
    Vorlagen eines Plans, den noch niemand gebaut hat; sie stehen in der Kopie, und davor ist, was committet ist. plan:
    die Kaskade, die Harry prüft; danach muss noch da sein, was die Seite davor gespeichert hat."""
    beginn = time.monotonic()
    with bausteine.kopie(wurzel) as ort:
        grund = selbstpruefung._vorlagen_einsetzen(ort, stufen or ())
        if grund:
            return [], f"Seitenprobe: {NICHT}, {grund}"
        alle, pannen, ansichten, durchgaenge, ohne = _seiten(ort), [], 0, 0, []
        if not alle:
            return [], ""  # noch keine Seite
        if not shutil.which("node"):
            return [], f"Seitenprobe: {NICHT}, node fehlt"
        frueher = _frueher(wurzel, HEUTE if stufen else plan, beginn + zeit_s / 3)  # zuerst: Es gibt nur eine Brücke
        module, gemerkt = {}, {}
        for pfad in alle:
            fehlt = _fehlende(ort, pfad)
            if fehlt:
                pannen.append(Panne("fehlt", pfad, was=fehlt, dateien=[pfad]))
            seite = Seite(ort, pfad, beginn + zeit_s)
            module[pfad] = seite.module
            if not seite.module:
                continue
            try:
                ansichten += seite.alles(frueher.get(pfad))
            except (ValueError, OSError) as e:  # ein Skript, das die Brücke nicht lädt
                if not fehlt:
                    ohne.append(" ".join(str(e).split())[:200])
                continue
            durchgaenge += seite.durchgaenge
            netz, nur = seite.unbekannt.intersection(NETZ), sorted(seite.unbekannt.difference(NETZ))
            ohne += [f"{pfad} fragt etwas aus dem Netz, und hier gibt es keins"] * bool(netz)
            ohne += [f"{pfad} braucht {_und(nur)}, das {'hat' if len(nur) == 1 else 'haben'} nur ein echter Browser"] * bool(nur)
            pannen += seite.pannen.values()
            if "localStorage" in seite.code and blickprobe.da(ort):
                gemerkt[pfad] = (seite.hinterlaesst() or ((), {}))[1]
        blicke, gesehen = blickprobe.probe(ort, alle, module, gemerkt)  # Welle S122 (Kit-BL-777)
        for art, pfad, befunde, dateien in blicke:
            da = [p for p in pannen if p.seite == pfad]
            if art == "breite" and any(p.art in blickprobe.URSACHEN for p in da):
                continue  # dieselbe Ursache: Der Knopf zum Menü tut nichts oder kommt nicht so weit
            schon = {"Datei" if p.art == "fehlt" else p.klasse for p in da}  # fand die Brücke
            befunde = [b for b in befunde if art != "browser" or b.mehr["klasse"] not in schon]
            if befunde:
                pannen.append(Panne(art, pfad, was=befunde, dateien=dateien))
    pannen.sort(key=lambda p: list(ARTEN).index(p.art))
    satz = (f"Seitenprobe: {len(alle)} {'Seite' if len(alle) == 1 else 'Seiten'}, {ansichten} "
            f"{'Ansicht' if ansichten == 1 else 'Ansichten'}, {durchgaenge} Durchgänge in "
            f"{round(time.monotonic() - beginn)} s, {gesehen}, " + (f"{len(pannen)} Fehler" if pannen else "kein Fehler"))
    if ohne:
        satz += f"; nicht ganz geprüft: {'; '.join(ohne)}"
    if time.monotonic() > beginn + zeit_s:
        satz += f"; nach {zeit_s} s beendet, der Rest ist nicht geprüft"
    return pannen, satz


# --- Was sie sagt ----------------------------------------------------------------------------------------------------

def _und(liste):
    liste = list(liste)
    return " und ".join([", ".join(liste[:-1]), liste[-1]]) if len(liste) > 1 else "".join(liste)


def _zeige(wert):
    """Der Wert für den Menschen: ein langer mit seiner Länge, ein leerer mit Worten."""
    if not wert.strip():
        return "nur Leerzeichen" if wert else "nichts"
    return f"{len(wert)} Zeichen" if len(wert) > 40 else f"„{wert}“"


def titel(p):
    if p.art in blickprobe.ARTEN:
        return blickprobe.titel(p)
    kopf = p.seite.rpartition("/")[2]
    tat = p.griffe[-1].satz if p.griffe else ""
    if p.art == "weg":
        was = p.was if len(p.was) < 4 else [*p.was[:2], f"{len(p.was) - 2} weitere Teile der Seite"]
        satz = f"Beim Laden verschwinde{'n' if len(was) > 1 else 't'} {_und(was)}"
    elif p.art == "sichtbar":
        ihn = {"der": "ihn", "die": "sie"}.get(p.was[0].split()[0], "es")
        satz = f"{_gross(p.was[0])} bleibt zu sehen, obwohl das Programm {ihn} versteckt"
    elif p.art == "tot":
        satz = f"Der Knopf {p.was[0]} tut nichts"
    elif p.art == "fehlt":
        satz = f"Die Seite lädt {_und(p.was)}, und das gibt es nicht"
    elif p.art == "leer":
        satz = f"„{p.was[0]}“ speichert etwas, obwohl nichts eingetragen ist"
    elif p.art == "altdaten":
        satz = "Was vor dieser Kaskade gespeichert war, " + ("ist danach nicht mehr zu sehen" if p.was else
                                                            "lässt die Seite abstürzen")
    elif p.art == "unlesbar":
        satz = "Lässt sich das Gespeicherte nicht lesen, " + (
            "überschreibt der nächste Eintrag alles" if p.was else "sagt die Seite nichts davon")
    elif p.art == "eingabe" and p.griffe[-1].wert is not None:
        satz = f"Die Seite stürzt ab, wenn im Feld „{p.griffe[-1].feld}“ {_zeige(p.griffe[-1].wert)} steht"
    else:
        satz = {"start": "Die Seite stürzt beim Laden ab", "laden": "Mit dem, was sie gespeichert hat, stürzt die Seite "
                "beim Laden ab", "neu": f"Der Browser lädt die Seite neu, und alles ist weg: {tat}",
                "haengt": f"Die Seite hängt: {tat or 'das Laden'}"}.get(p.art, f"Die Seite stürzt ab: {tat}")
    return f"{kopf}: {satz}"


LEER_ELEMENT = '<div id="inhalt"></div>'
ZUSAGEN = {
    "start": ("Die Seite lädt", ["Sie zeigt, was in ihr steht, und den Anfang des Programms."]),
    "weg": ("Was in der Seite steht, bleibt stehen", [
        f"Was das Programm leert und neu zeichnet, ist ein eigenes, leeres Element der Seite, etwa {LEER_ELEMENT}: Es steht "
        "neben Überschrift, Formular und Knöpfen, nie um sie herum, und genau dieses Element bekommt die Funktion, die "
        "leert, nie document.body."]),
    "laden": ("Nach dem Neuladen geht es weiter", ["Die Seite liest, was sie selbst gespeichert hat, und zeigt es."]),
    "altdaten": ("Was der Mensch vor dem Umbau eintrug, ist danach noch da", [
        "Die Seite liest auch die Form von früher, zeigt, was darin steht, und speichert es in der neuen.",
        "Ein Feld, das es früher nicht gab, bekommt eine Vorgabe; der Schlüssel von früher bleibt, oder laden() übernimmt "
        "seinen Inhalt einmal (Karte speicher)."]),
    "neu": ("Abschicken lädt die Seite nicht neu", [
        "Der Code hört am Formular auf submit, nicht am Knopf auf click, und ruft zuerst ereignis.preventDefault()."]),
    "bedienen": ("Jeder Handgriff geht ohne Absturz", ["Die Seite tut, was der Mensch wollte, oder sagt, warum nicht."]),
    "haengt": ("Die Seite antwortet", ["Jede Schleife endet."]),
    "tot": ("Jeder Knopf tut etwas", [
        "Der Code hört auf seinen Klick (addEventListener) und tut, was darauf steht; ein Knopf, den niemand braucht, steht "
        "nicht in der Seite."]),
    "sichtbar": ("Was versteckt ist, sieht niemand", [
        "Im Stil steht [hidden] { display: none !important; }, vor allen anderen Regeln."]),
    "fehlt": ("Alles, was die Seite lädt, gibt es", ["Der Pfad gilt ab der Seite, etwa stil/style.css."]),
    "eingabe": ("Keine Eingabe lässt die Seite abstürzen", [
        "Sie sagt, was nicht stimmt, und trägt nichts ein, oder sie nimmt den Wert an und zeigt ihn."]),
    "leer": ("Ohne Eingabe speichert die Seite nichts", [
        "Steht in den Feldern nichts, sagt sie es und legt keinen Eintrag an.",
        "Ist ein Spiel oder eine Runde zu Ende, legt kein weiterer Druck sie noch einmal ab: Es zählt nur der Schritt, der "
        "sie beendet, etwa if (spiel.vorbei && !vorher.vorbei)."]),
    "unlesbar": ("Unlesbares meldet die Seite und hebt es auf", [
        "Sie sagt in einem Satz, dass sich das Gespeicherte nicht lesen lässt, und beginnt leer. Kein Zeichnen danach "
        "überschreibt den Satz, auch nicht der für die leere Liste.",
        "Das Unlesbare liegt danach unter einem zweiten Schlüssel, etwa <Schlüssel>.defekt; kein Eintrag überschreibt es "
        "(Karte speicher)."]),
}
SELBST = ("Den Fehler wirft der Code selbst, und niemand fängt ihn: Der Zuhörer am DOM ruft die Funktion in try, und im "
          "catch schreibt er die Meldung in die Seite.")


def _schritte(p):
    zuerst = f"{p.seite} im Browser öffnen"
    if p.davor or p.art == "altdaten":
        tat = "; ".join(g.satz for g in p.davor) or "öffnen"
        return [f"Mit der Seite, wie sie vor dieser Kaskade war: {tat}", "Die Seite von heute mit diesen Daten öffnen",
                *(_gross(g.satz) for g in p.griffe)]
    if p.art == "unlesbar":
        return [f"Im Browser liegt unter {_und([f'„{k}“' for k in p.speicher])} etwas, das sich nicht lesen lässt", zuerst,
                *(_gross(g.satz) for g in p.griffe)]
    if p.art == "laden":
        return [zuerst, *(_gross(g.satz) for g in p.griffe), "Die Seite neu laden"]
    schritte = [zuerst]
    for g in p.griffe:
        schritte.append(_gross(g.satz) + (f", in „{g.feld}“ steht dabei {_zeige(g.wert)}" if g.wert is not None else ""))
    return schritte


def _gross(satz):
    return satz[:1].upper() + satz[1:]


def fund(p):
    """Der Fund in der Form von sweep.block: was geschieht und was gelten muss."""
    if p.art in blickprobe.ARTEN:
        return blickprobe.fund(p)
    zusage, saetze = ZUSAGEN[p.art]
    schritte, saetze = _schritte(p), [*saetze, SELBST] if p.selbst else saetze
    if p.art == "weg":
        if not p.stelle and len(p.dateien) > 1:
            saetze = [*saetze, f"{p.dateien[0]} bekommt dieses Element, und {p.dateien[1]} übergibt es: "
                               'document.getElementById("inhalt"). Was der Code dort zeichnet, steht nicht noch einmal in '
                               "der Seite."]
        wurzel = f"das Element #{p.stelle}" if p.stelle else "den ganzen body"
        real = [f"Danach fehl{'en' if len(p.was) > 1 else 't'} {_und(p.was)}. Das Programm leert beim Start {wurzel} und "
                "zeichnet dort neu; auf der Seite steht nur noch: " + (f"„{p.meldung}“." if p.meldung else "nichts.")]
    elif p.art == "sichtbar":
        real = [f"Das Programm setzt hidden, aber {p.stelle} gibt demselben Element mit {p.wahl[0]} ein display. Im Browser "
                "gilt die Regel im Stil stärker als hidden: Der Mensch sieht es weiter."]
    elif p.art == "tot":
        real = [f"Der Knopf {p.was[0]} ({p.wahl[0]}) ist zu sehen und lässt sich drücken, aber im Code hört niemand auf den "
                "Klick. Es geschieht nichts."]
    elif p.art == "fehlt":
        real = [f"{_und(p.was)} {'gibt' if len(p.was) == 1 else 'geben'} es nicht; der Browser lässt es still weg."]
    elif p.art == "altdaten" and p.was:
        real = [f"„{p.was[0]}“ ist danach nicht mehr da, auch nicht zwei Handgriffe weiter."]
    elif p.art == "unlesbar":
        real = ["Danach steht es nirgends mehr: Was der Mensch eingetragen hatte, ist verloren."] if p.was else [
            "Auf der Seite steht nur, was auch ohne einen Eintrag dort stünde" + (
                f": {_und([f'„{w[:60]}“' for w in p.wahl])}" if p.wahl else "") + ". Der Mensch denkt, seine Einträge sind weg."]
    elif p.art in ("neu", "leer"):
        real = [f"{p.meldung.rstrip('.')}."]
    elif p.art == "haengt":
        real = ["Der Code endet nicht, vermutlich eine Schleife. Im Browser friert die Seite ein."]
    else:
        ort = f" ({p.stellen[0]})" if p.stellen else ""
        real = [f"{p.klasse}: {p.meldung[:300].rstrip('.')}{ort}. Der Mensch sieht keine Meldung, es geschieht nur nichts "
                "mehr."]
    if p.art in ("altdaten", "unlesbar"):
        real.append("Gespeichert war: " + "; ".join(f"{k} = {w[:300]}" for k, w in p.speicher.items()))
    if p.ebenso:
        real.append(f"Ebenso: {'; '.join(' → '.join([*(g.satz for g in weg[:-1]), weg[-1].kurz]) for weg in p.ebenso)}.")
    return {"titel": titel(p), "Schweregrad": p.schweregrad,
            "Reproschritte": [f"{i}. {s}" for i, s in enumerate(schritte, 1)] if len(schritte) > 1 else schritte,
            "Erwartung": [f'Zusicherung "{zusage}": {saetze[0]}', *saetze[1:]], "Realität": real}


SPIELE = '''

def spiele(ereignisse, **dazu):
    """Ein Element, das es nach dem Fix nicht mehr gibt, ist in Ordnung; ein Absturz macht den Test rot."""
    try:
        return im_seite(SEITE, ereignisse=ereignisse, uhr="{uhr}", **dazu)
    except JsFehler as fehler:
        if not fehler.nachricht.startswith("kein Element zu"):
            raise
        return None
'''


def _literal(wert):
    """Der Wert im Test; ein langer aus lauter gleichen Zeichen kurz."""
    if isinstance(wert, str) and len(wert) > 40 and len(set(wert)) == 1:
        return f'"{wert[0]}" * {len(wert)}'
    return json.dumps(wert, ensure_ascii=False) if isinstance(wert, str) else repr(wert)


def _liste(griffe):
    """Die Ereignisse als Zeilen im Test, je Handgriff eine oder mehrere."""
    teile = [f"({', '.join(_literal(t) for t in e)})" for g in griffe for e in g.ereignisse]
    kurz = f"[{', '.join(teile)}]"
    return kurz if len(kurz) < 90 else "[\n" + "".join(f"        {t},\n" for t in teile) + "    ]"


def reproducer(p, hm):
    """Der Test zum Fund: rot, solange es auf diesem Weg geschieht."""
    kopf = textwrap.fill(f'"""Reproducer zu {hm}, geschrieben von der Seitenprobe des Kits (Kit-BL-722): {titel(p)}."""', 118,
                         break_on_hyphens=False, break_long_words=False) + "\n"
    if p.art in blickprobe.ARTEN:
        return blickprobe.reproducer(p, kopf.replace("Kit-BL-722", "Kit-BL-777"))
    if p.art == "fehlt":
        ordner = posixpath.dirname(p.seite)
        pfade = [z.lstrip("/") if z.startswith("/") else posixpath.normpath(posixpath.join(ordner, z)) for z in p.was]
        return (f"{kopf}import re\nfrom pathlib import Path\n\nWURZEL = Path(__file__).resolve().parents[1]\n\n\n"
                f"def test_was_die_seite_laedt_gibt_es():\n    seite = (WURZEL / {_literal(p.seite)}).read_text("
                f"encoding=\"utf-8\")\n    for name, pfad in {list(zip(p.was, pfade))!r}:\n"
                "        genannt = re.search(rf\"=\\s*[\\\"']?{re.escape(name)}[\\\"'\\s>]\", seite)\n"
                "        assert not genannt or (WURZEL / pfad).is_file(), name\n")
    if p.art == "sichtbar":
        return (f"{kopf}import re\nfrom pathlib import Path\n\nWURZEL = Path(__file__).resolve().parents[1]\n\n\n"
                "def test_was_versteckt_ist_sieht_niemand():\n"
                f"    stil = (WURZEL / {_literal(p.stelle)}).read_text(encoding=\"utf-8\")\n"
                "    assert re.search(r\"\\[hidden\\][^{}]*\\{[^{}]*display:\\s*none\\s*!important\", stil)\n")
    namen = ("im_seite",) if p.art == "weg" else ("JsFehler", "im_seite")
    oben = f"{kopf}from jsbruecke import {', '.join(namen)}\n\nSEITE = {_literal(p.seite)}\n"
    if p.art == "weg":
        return (oben + "\n\ndef test_beim_laden_bleibt_stehen_was_in_der_seite_steht():\n    lauf = im_seite(SEITE)\n"
                f"    for wahl in {tuple(dict.fromkeys(p.wahl))!r}:\n        assert lauf.alle(wahl), "
                "f\"{wahl} ist nach dem Laden weg\"\n")
    oben += SPIELE.replace("{uhr}", UHR)
    if p.art == "leer":
        return (f"{kopf}import json\n\nfrom jsbruecke import im_seite\n\nSEITE = {_literal(p.seite)}\n"
                f"DAVOR = {textwrap.dedent('    ' + _liste(p.griffe[:-1]))}\nOHNE_EINGABE = {_liste(p.griffe[-1:])}\n\n\n"
                f"def eintraege(speicher):\n    wert = json.loads(speicher.get({_literal(p.wahl[0])}, \"null\"))\n"
                f"    for name in {tuple(p.wahl[1:])!r}:\n"
                "        wert = wert.get(name) if isinstance(wert, dict) else None\n    return len(wert or [])\n\n\n"
                "def test_ohne_eingabe_speichert_die_seite_nichts():\n"
                f"    lauf = im_seite(SEITE, ereignisse=DAVOR + OHNE_EINGABE, uhr=\"{UHR}\", zwischen=len(DAVOR))\n"
                "    assert eintraege(lauf.speicher) == eintraege(lauf.zwischen), \"Eingetragen war nichts\"\n")
    if p.art == "altdaten":
        frueher = "".join(f"    {_literal(k)}: {_literal(w)},\n" for k, w in p.speicher.items())
        frueher = f"\n# So speicherte die Seite vor dieser Kaskade\nFRUEHER = {{\n{frueher}}}\n"
        if p.was:
            return (f"{kopf}import json\n\nfrom jsbruecke import im_seite\n\nSEITE = {_literal(p.seite)}\n{frueher}\n\n"
                    "def test_was_frueher_gespeichert_war_ist_noch_da():\n"
                    f"    lauf = im_seite(SEITE, speicher=FRUEHER, uhr=\"{UHR}\")\n"
                    f"    assert {_literal(p.was[0])} in json.dumps(lauf.dom, ensure_ascii=False)\n")
        return oben + frueher + "".join(
            f"\n\ndef test_mit_den_daten_von_frueher_geht_es_weiter{f'_{i}' if p.ebenso else ''}():\n"
            f"    spiele({_liste(weg)}, speicher=FRUEHER)\n" for i, weg in enumerate([p.griffe, *p.ebenso], 1))
    if p.art == "unlesbar":
        da = "".join(f"    {_literal(k)}: {_literal(w)},\n" for k, w in p.speicher.items())
        kopf += f"from jsbruecke import im_seite\n\nSEITE = {_literal(p.seite)}\nUNLESBAR = {{\n{da}}}\n"
        if p.was:
            return (f"{kopf.replace('from jsbruecke', 'import json' + chr(10) * 2 + 'from jsbruecke')}\n\n"
                    "def test_kein_eintrag_ueberschreibt_es():\n"
                    f"    lauf = im_seite(SEITE, ereignisse={_liste(p.griffe)}, uhr=\"{UHR}\", speicher=UNLESBAR)\n"
                    f"    text = {_literal(p.was[0])}\n    assert any(x in da for da in lauf.speicher.values()\n"
                    "               for x in (text, json.dumps(text, ensure_ascii=False)[1:-1])), \"überschrieben\"\n")
        return (f"{kopf}\n\ndef worte(knoten):\n    if \"hidden\" in knoten[\"attribute\"]:\n        return set()\n"
                "    kinder = knoten[\"kinder\"]\n"
                "    return set().union(*map(worte, kinder)) if kinder else {\" \".join(knoten[\"text\"].split())}\n\n\n"
                "def test_die_seite_sagt_es():\n"
                f"    leer, lauf = (im_seite(SEITE, uhr=\"{UHR}\", speicher=da) for da in ({{}}, UNLESBAR))\n"
                "    sagt = [z for z in lauf.konsole if z.startswith(\"alert\")]\n"
                "    assert sagt or worte(lauf.dom) - worte(leer.dom), \"Der Mensch erfährt nichts davon\"\n")
    if p.art == "tot":
        return (oben + f"\n\ndef test_der_knopf_tut_etwas():\n    lauf = spiele({_liste(p.griffe)})\n"
                "    assert lauf is None or lauf.zuhoerer[-1] > 0, \"Auf den Klick hört niemand\"\n")
    if p.art == "laden":
        return (oben + f"\n\ndef test_nach_dem_neuladen_geht_es_weiter():\n    davor = spiele({_liste(p.griffe)})\n"
                "    if davor is not None:\n        spiele([], speicher=davor.speicher)\n")
    name = {"start": "die_seite_laedt", "neu": "abschicken_laedt_die_seite_nicht_neu", "haengt": "die_seite_antwortet",
            "eingabe": "keine_eingabe_laesst_die_seite_abstuerzen"}.get(p.art, "es_geht_ohne_absturz")
    return oben + "".join(f"\n\ndef test_{name}{f'_{i}' if p.ebenso else ''}():\n    spiele({_liste(weg)})\n"
                          for i, weg in enumerate([p.griffe, *p.ebenso], 1))
