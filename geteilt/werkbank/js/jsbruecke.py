"""Die Brücke von pytest zu JavaScript (vom T.E.A.M.-Kit, Kit-BL-395, Welle S75a). Nicht von Hand ändern: Ein Update
des Kits legt sie neu ab.

Die Tests des Projekts bleiben pytest; sie rufen eine exportierte Funktion eines ES-Moduls über Node auf:

    from jsbruecke import JsFehler, rufe

    def test_ein_leeres_gitter():
        assert rufe("src/logik/gitter.js", "leeresGitter", 2, 3, ".") == [[".", ".", "."], [".", ".", "."]]

    def test_eine_falsche_groesse():
        with pytest.raises(JsFehler, match="RangeError"):
            rufe("src/logik/gitter.js", "leeresGitter", 0, 1, ".")

Argumente und Ergebnis gehen als JSON hin und her: Zahlen, Texte, True/False, None, Listen und dicts. undefined kommt
als None, eine Funktion als Text "<funktion>", ein Element des DOM als dict wie unten. Wirft die Funktion, kommt
JsFehler mit name (etwa "RangeError") und nachricht. Jeder Aufruf ist ein eigener Lauf von Node: Nichts bleibt von
einem Aufruf zum nächsten.

Seit Welle S77a gehen auch NaN, Infinity und -Infinity hin und zurück, in jeder Tiefe; JSON kennt sie nicht, und Node
lehnte den Auftrag vorher ab, bevor der Code lief. Ein Ergebnis NaN prüft der Test mit math.isnan, denn NaN == NaN ist
falsch in Python wie in JavaScript. undefined als Argument ist UNDEFINIERT:

    def test_nan_ist_keine_gueltige_reihe():
        assert rufe("src/logik/gitter.js", "drehbareSteine", gitter, float("nan"), 4, "S") == []
        assert math.isnan(rufe("src/logik/zahlen.js", "mittel", []))
        assert rufe("src/logik/gitter.js", "drehbareSteine", gitter, UNDEFINIERT, 4, "S") == []

Was die Brücke nicht übertragen kann (etwa ein set oder bytes), ist BrueckenFehler: Das liegt am Aufruf des Tests,
nicht am Code (Welle S77a, Kit-BL-577).

Für Code am DOM gibt es im_dom: Vor dem Aufruf liegt ein kleines DOM bereit (document mit body), danach kommt der
Baum von body zurück, dazu je Merker die Argumente seiner Aufrufe und was die Konsole schrieb:

    def test_zeichne_und_klick():
        lauf = im_dom("src/oberflaeche/brett.js", "zeichne", [["S", "."]], element("main", id="spiel"), DOKUMENT)
        assert lauf.dom["kinder"][0]["kinder"][0] == {"tag": "div", "klasse": "zeile", "kinder": [...]}
        lauf = im_dom("src/oberflaeche/klick.js", "verdrahte", element("main", id="spiel"), merker("klicks"),
                      ereignisse=[("#spiel", "click")])
        assert lauf.aufrufe["klicks"] == [...]

Ein Element im Baum: {"tag": "div", "id": …, "klasse": …, "daten": {dataset}, "attribute": {…}, "kinder": […]} oder
statt kinder "text"; ein Feld trägt dazu "wert" (was gerade darin steht) oder "an" (True, wenn angekreuzt). Was leer
ist, steht nicht im dict, und gelesen kommt es leer, etwa lauf.dom["kinder"][0]["kinder"] == [] (Knoten, Welle S105).
Das DOM ist eine Attrappe, kein Browser: Elemente, Text, Klassen, dataset, Attribute, Felder, Ereignisse mit
Aufsteigen, querySelector mit Selektoren, innerHTML nur zum Leeren.

Seit Welle S75d trägt ein Element auch Kinder, etwa element("div", id="brett", kinder=[element("button",
klasse="zelle", z=2, s=3)]), und im_seite lädt die Seite selbst, wie der Browser sie lädt: ihren body, dann ihre
Module, dann die Ereignisse:

    def test_die_seite_startet_das_spiel():
        lauf = im_seite("src/index.html", ereignisse=[("#brett .zelle", "click")])
        assert len(lauf.dom["kinder"][0]["kinder"]) == 64

Felder, Tasten und Zeit (Welle S105, Kit-BL-715). Ein Ereignis mit einer Angabe tut, was der Mensch tut: ("#zahl",
"input", "25") schreibt in ein Feld, wählt einen Eintrag einer Auswahl oder kreuzt an (True, False), ("body", "keydown",
"ArrowLeft") drückt eine Taste, und ein Klick schickt ein Formular ab, sofern der Knopf nicht gesperrt ist. Die Uhr
steht, bis warte(ms) sie vorstellt; rolle(400) rollt die Seite 400 Pixel nach unten, und lauf.gerollt ist, wo sie am
Ende steht (Welle S124, Kit-BL-786):

    def test_raten():
        lauf = im_seite("src/index.html", ereignisse=[("#zahl", "input", "25"), ("#raten", "click"), warte(1000)])
        assert lauf.dom["kinder"][1]["text"] == "Die Zahl ist größer."

Dazu uhr="2026-12-28T10:00" (die Zeit am Anfang), speicher={"liste": "[]"} (localStorage am Anfang; danach steht er in
lauf.speicher) und antworten=[False] (für confirm und prompt, der Reihe nach; ohne sagt confirm True und prompt None).

Was danach auf der Seite steht, sagt der Lauf mit demselben Selektor wie der Browser (Kit-BL-722): lauf.text("#stand")
ist, was der Mensch dort liest, lauf.finde("#neu") das Element, lauf.alle("#liste li") jedes, lauf.sichtbar("#neu") ob
er es sieht, lauf.titel der Reiter, und lauf.laedt nennt Stil und Module, die die Seite einbindet. Was sie verließe,
druckte oder abspielte, steht in lauf.konsole, etwa "location: zwei.html". fetch liest die Dateien neben der Seite, und
ins Netz geht nichts; was nur ein echter Browser kann, nennt lauf.nur_browser. Hinter einer Seite darf stehen, was in der
Adresszeile stünde: im_seite("src/rezept.html?nr=3"). Auch was um den body herum steht, findet der Selektor (Kit-BL-772):
lauf.finde("html")["daten"], lauf.alle("script"), lauf.finde('meta[name="viewport"]'). dunkel=True ist ein System im
dunklen Modus und breite=360 ein Handy; danach antwortet matchMedia dem Code. Und im_dom beginnt mit
seite="src/index.html" auf der Seite des Projekts, ohne ihre Module; selektor("#brett") ist ein Element daraus:

    def test_ein_treffer():
        lauf = im_dom("src/oberflaeche/spiel.js", "starte", DOKUMENT, zustand, seite="src/index.html",
                      ereignisse=[("#zahl", "input", "50"), ("#raten", "submit")])
        assert lauf.text("#stand") == "Richtig!"

Bricht Node selbst ab, etwa weil der Speicher voll ist, oder läuft der Code länger als FRIST_S Sekunden, kommt
RuntimeError mit „die Brücke zu Node scheiterte“ und dem Grund, etwa „(Code -6, SIGABRT): FATAL ERROR: … JavaScript
heap out of memory“ (Welle S76b). Für die Werkbank ist das ein Fehler des Codes, nicht des Tests, wie JsFehler.
"""
import json
import math
import re
import shutil
import signal
import subprocess
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
BRUECKE = Path(__file__).resolve().with_name("jsbruecke.mjs")
FRIST_S = 60
DOKUMENT = {"$document": True}
UNDEFINIERT = {"$undefiniert": True}  # Welle S77a: undefined als Argument


class BrueckenFehler(ValueError):
    """Die Brücke kann den Aufruf nicht übertragen (Welle S77a, Kit-BL-577): ein Argument, das sie nicht trägt; das liegt
    am Test, nicht am Code."""


class JsFehler(Exception):
    """Die Funktion warf: name ist der Name des Fehlers in JavaScript (etwa RangeError), nachricht sein Text, stellen
    die Zeilen im Code des Projekts auf dem Weg dorthin, die innerste zuerst (etwa ["src/logik/regeln.js:12",
    "src/oberflaeche/spiel.js:20"]), nur_browser, was der Code dabei brauchte und nur ein echter Browser kann."""

    def __init__(self, name, nachricht, stellen=(), nur_browser=()):
        super().__init__(f"{name}: {nachricht}")
        self.name = name
        self.nachricht = nachricht
        self.stellen = list(stellen)
        self.nur_browser = list(nur_browser)


_LEER = {"id": str, "klasse": str, "text": str, "daten": dict, "attribute": dict, "kinder": list, "wert": str,
         "an": bool, "offen": bool}


class Knoten(dict):
    """Ein Element im Baum (Welle S105, Kit-BL-714). Was leer ist, steht nicht darin, damit ein Vergleich kurz bleibt;
    wer es trotzdem liest, bekommt es leer. Vorher brach ein Test, der eine leere Liste prüfte, mit KeyError ab.
    ganz: sein ganzer Text samt dem seiner Kinder, wenn er welche hat."""
    ganz = None

    def __missing__(self, name):
        if name == "text" and "kinder" in self:
            raise KeyError("text: Dieses Element hat Kinder, der Text steht bei ihnen")
        if name in _LEER:
            return _LEER[name]()
        raise KeyError(name)


def _baum(knoten):
    """Das dict aus Node als Knoten, seine Kinder auch."""
    neu = Knoten({k: [_baum(kind) for kind in v] if k == "kinder" else v for k, v in knoten.items() if k != "$text"})
    neu.ganz = knoten.get("$text")
    return neu


def _worte(knoten):
    """Was der Mensch in dem Element liest, samt dem Text seiner Kinder."""
    if knoten.ganz is not None:
        return knoten.ganz
    return dict.get(knoten, "text", "") or "".join(map(_worte, knoten["kinder"]))


# Welle S105 (Kit-BL-722): Selektoren wie in Node (teileSelektor, trifft), am Baum
_WORT = r"[\w-]+"
_TEIL = re.compile(rf"\s*([>+~,])\s*|(\s+)|(\*|{_WORT})|#({_WORT})|\.({_WORT})|"
                   rf"\[\s*({_WORT})\s*(?:([~^$*]?=)\s*(?:\"([^\"]*)\"|'([^']*)'|([^\]\s]+)))?\s*\]|"
                   rf":({_WORT})(?:\(((?:[^()]|\([^()]*\))*)\))?")
_VERGLEICH = {"=": lambda a, b: a == b, "^=": lambda a, b: b != "" and a.startswith(b),
              "$=": lambda a, b: b != "" and a.endswith(b), "*=": lambda a, b: b != "" and b in a,
              "~=": lambda a, b: b in a.split()}


def _eigenschaft(knoten, name):
    """Ein Attribut des Elements, wie es in der Seite steht; None, wenn es keins hat."""
    if name in ("id", "class"):
        return dict.get(knoten, {"class": "klasse"}.get(name, name))
    if name.startswith("data-"):
        return knoten["daten"].get(re.sub(r"-([a-z])", lambda m: m.group(1).upper(), name[5:]))
    return knoten["attribute"].get(name)


def _lage(knoten, i, geschwister, name, angabe):
    """Ob eine Pseudoklasse zutrifft; None, wenn die Brücke sie am Baum nicht kennt."""
    if name == "nth-child":
        return i % 2 == {"odd": 0, "even": 1}[angabe] if angabe in ("odd", "even") else str(i + 1) == angabe
    gesperrt = "disabled" in knoten["attribute"]
    return {"first-child": i == 0, "last-child": i == len(geschwister) - 1, "checked": knoten["an"],
            "disabled": gesperrt, "enabled": not gesperrt and knoten["tag"] in ("input", "select", "textarea", "button"),
            "empty": not knoten["kinder"] and not _worte(knoten), "root": knoten["tag"] == "html",
            "popover-open": knoten["offen"]}.get(name)


def _nennt(teil):
    """Merkt sich, dass der Teil ein Element beim Namen nennt (nicht * oder :first-child): Nur so findet er auch, was
    um den body herum steht (Welle S121, Kit-BL-772)."""
    teil.nennt = True
    return teil


def _bedingung(treffer, wahl):
    """(Knoten, Stelle, Geschwister) -> bool für einen Teil eines Selektors, etwa .zelle oder [data-z="2"]."""
    _, _, tag, id_, klasse, name, wie, a, b, c, lage, darin = treffer.groups()
    if tag == "*":
        return lambda k, i, alle: True
    if tag:
        return _nennt(lambda k, i, alle: tag == k["tag"])
    if id_:
        return _nennt(lambda k, i, alle: k["id"] == id_)
    if klasse:
        return _nennt(lambda k, i, alle: klasse in k["klasse"].split())
    if name:
        soll = next((w for w in (a, b, c) if w is not None), None)
        return _nennt(lambda k, i, alle: (ist := _eigenschaft(k, name.lower())) is not None and (
            not wie or _VERGLEICH[wie](ist, soll)))
    if lage == "not":
        nicht = _ketten(darin.strip())
        return lambda k, i, alle: not any(_passt(((alle, i),), kette) for kette in nicht)
    if _lage(Knoten(tag=""), 0, (), lage, (darin or "").strip()) is None:
        raise BrueckenFehler(f"Selektor nicht verstanden: {wahl}")
    return lambda k, i, alle: _lage(k, i, alle, lage, (darin or "").strip())


def _ketten(wahl):
    """Ein Selektor als Liste von Ketten aus (Verbinder, Bedingungen)."""
    ketten, i = [[(" ", [])]], 0
    while i < len(wahl):
        m = _TEIL.match(wahl, i)
        if not m or m.end() == i:
            raise BrueckenFehler(f"Selektor nicht verstanden: {wahl}")
        i = m.end()
        if m.group(1) == ",":
            ketten.append([(" ", [])])
        elif m.group(1) or m.group(2):
            ketten[-1].append((m.group(1) or " ", []))
        else:
            ketten[-1][-1][1].append(_bedingung(m, wahl))
    if any(not teile for kette in ketten for _, teile in kette):
        raise BrueckenFehler(f"Selektor nicht verstanden: {wahl}")
    return ketten


def _passt(weg, kette):
    """Ob das Element am Ende des Wegs zur Kette passt; ein Weg nennt je Ebene die Geschwister und die Stelle."""
    (verbinder, teile), davor, (alle, i) = kette[-1], kette[:-1], weg[-1]
    if not all(teil(alle[i], i, alle) for teil in teile):
        return False
    if not davor:
        return True
    wege = ([weg[:k] for k in range(len(weg) - 1, 0, -1)] if verbinder in " >"
            else [(*weg[:-1], (alle, k)) for k in range(i - 1, -1, -1)])
    return any(_passt(w, davor) for w in (wege[:1] if verbinder in ">+" else wege))


def _wege(alle, weg=()):
    """Jedes Element mit seinem Weg, in der Folge der Seite."""
    for i, knoten in enumerate(alle):
        yield knoten, (*weg, (alle, i))
        yield from _wege(knoten["kinder"], (*weg, (alle, i)))


@dataclass
class Lauf:
    """Ein Aufruf im DOM: wert (das Ergebnis), dom (der Baum von body), aufrufe (je Merker die Argumente seiner
    Aufrufe), konsole (die Zeilen von console.log und Verwandten, dazu alert, confirm und prompt), speicher (was in
    localStorage steht), fokus (das Element mit dem Fokus) und zuhoerer (je Ereignis, wie viele Zuhörer es rief; 0
    heißt: Darauf hört niemand)."""
    wert: object = None
    dom: dict = field(default_factory=dict)
    aufrufe: dict = field(default_factory=dict)
    konsole: list = field(default_factory=list)
    speicher: dict = field(default_factory=dict)
    fokus: dict = field(default_factory=dict)
    zuhoerer: list = field(default_factory=list)
    nur_browser: list = field(default_factory=list)  # was der Code brauchte und nur ein echter Browser kann
    titel: str = ""  # was im Reiter des Browsers steht
    laedt: list = field(default_factory=list)  # der Stil und die Module, die die Seite einbindet, wie sie dort stehen
    zwischen: dict = field(default_factory=dict)  # localStorage vor dem Ereignis, das im_seite(zwischen=…) nennt
    # Welle S121 (Kit-BL-772): html mit head und body darin, und die Skripte, die im body der Seite stehen. In dom
    # fehlen sie weiter: Dort zählen Tests, was der Mensch sieht
    rahmen: dict = field(default_factory=dict)
    skripte: list = field(default_factory=list)
    gerollt: int = 0  # wie weit die Seite am Ende gerollt ist, 0 ist ganz oben (Welle S124, Kit-BL-786)

    def __getattr__(self, name):
        """Welle S106 (Kit-BL-726): Der Testschreiber riet lauf.ergebnis, und erst eine Runde später hieß es wert."""
        raise AttributeError(f"Lauf kennt {name} nicht. Es gibt wert (das Ergebnis der Funktion), text(…), finde(…), "
                             "alle(…), sichtbar(…), dom, aufrufe, konsole, speicher, fokus, titel und gerollt")

    def _alles(self):
        """Jedes Element der Seite mit seinem Weg und ob es im body steht, in der Folge der Seite; die Skripte aus dem
        body zuletzt, dort stehen sie fast immer."""
        body = ()
        for knoten, weg in _wege([self.rahmen or self.dom]):
            body = weg if knoten is self.dom else body
            yield knoten, weg, any(alle[i] is self.dom for alle, i in weg)
        kinder = [*self.dom["kinder"], *self.skripte] if self.skripte else []
        for i in range(len(kinder) - len(self.skripte), len(kinder)):
            yield kinder[i], (*body, (kinder, i)), False

    def alle(self, wahl):
        """Jedes Element auf der Seite, das zum Selektor passt, etwa "#liste li", in der Folge der Seite. Was um den
        body herum steht (html, head, meta, link, script), nur, wenn der Selektor es nennt."""
        ketten = _ketten(str(wahl).strip())
        return [knoten for knoten, weg, drin in self._alles() if any(
            (drin or any(getattr(teil, "nennt", False) for teil in kette[-1][1])) and _passt(weg, kette)
            for kette in ketten)]

    def finde(self, wahl):
        """Das erste Element zum Selektor. Steht keins auf der Seite, ist der Test rot und sagt, was dort steht."""
        treffer = self.alle(wahl)
        if treffer:
            return treffer[0]
        da = [f"{k['tag']}{'#' * bool(k['id'])}{k['id']}{''.join(f'.{x}' for x in k['klasse'].split())}"
              for k, _ in _wege([self.dom])]
        # Welle S128 (Kit-BL-796): Dass etwas weg ist, prüfte das Modell mit finde(…) is None, und hier ist es dann rot
        raise AssertionError(f"kein Element zu {wahl} auf der Seite; dort steht: {', '.join(da[:40])}. Soll es fehlen, "
                             f"heißt die Prüfung: assert lauf.alle({str(wahl)!r}) == []")

    def text(self, wahl):
        """Was der Mensch im ersten Element zum Selektor liest, samt dem Text seiner Kinder, Leerraum als ein
        Leerzeichen; in einem Feld, was gerade darin steht (Welle S106, Kit-BL-730)."""
        knoten = self.finde(wahl)
        worte = knoten["wert"] if knoten["tag"] in ("input", "textarea") else _worte(knoten)
        return re.sub(r"[ \t\r\n]+", " ", str(worte)).strip()

    def sichtbar(self, wahl):
        """Ob der Mensch ein Element zum Selektor sieht: Eins steht da, und weder es selbst noch etwas darum herum ist
        versteckt. Was nur im Stil steht (.css), weiß die Brücke nicht."""
        ketten = _ketten(str(wahl).strip())
        return any(drin and any(_passt(weg, kette) for kette in ketten) and not versteckt(weg)
                   for _, weg, drin in self._alles())


def versteckt(weg, auch=lambda knoten: False):
    """Ob das Element am Ende des Wegs oder etwas darum herum versteckt ist: mit hidden oder display: none, in einem
    Dialog oder einem popover, das zu ist, oder in details, die zu sind. auch(knoten) sagt, was sonst noch versteckt."""
    for tief, (alle, i) in enumerate(weg):
        knoten = alle[i]
        eigen, stil = knoten["attribute"], knoten["attribute"].get("style", "")
        if ("hidden" in eigen or re.search(r"(?:^|;)\s*display\s*:\s*none", stil) or knoten["tag"] in ("template", "noscript")
                or knoten["tag"] == "dialog" and "open" not in eigen or "popover" in eigen and not knoten["offen"]
                or auch(knoten)):
            return True
        darin = weg[tief + 1:tief + 2]
        if knoten["tag"] == "details" and "open" not in eigen and darin and darin[0][0][darin[0][1]]["tag"] != "summary":
            return True
    return False


# Welle S105 (Kit-BL-715): was an diesen Elementen ein Attribut ist, auch wenn der Test es wie dataset schreibt
_ATTRIBUTE = {"input": "type value name placeholder checked disabled required readonly min max step pattern maxlength",
              "textarea": "name placeholder disabled required readonly maxlength rows cols",
              "select": "name disabled required", "option": "value selected disabled", "button": "type disabled",
              "form": "method action novalidate", "a": "href", "img": "src alt"}


def _gewaehlt(kind, wert):
    """Das <option> in einem <select>, gewählt, wenn es den Wert trägt."""
    knoten = kind.get("$element", {}) if isinstance(kind, dict) else {}
    eigen = knoten.get("attribute", {})
    if knoten.get("tag") != "option" or eigen.get("value", "".join(map(str, knoten.get("kinder", [])))) != wert:
        return kind
    return {"$element": {**knoten, "attribute": {**eigen, "selected": ""}}}


def element(tag, id=None, klasse=None, kinder=(), text=None, attribute=None, **daten):
    """Ein neues Element im body als Argument, etwa element("main", id="spiel"); daten werden sein dataset. kinder:
    weitere element(...) oder Texte darin, in ihrer Folge (Welle S75d); text ist kurz für einen Text als einziges
    Kind, attribute ein dict, etwa element("input", id="zahl", attribute={"type": "number"}) (Welle S105). Bei einem
    Feld gehen seine Attribute auch direkt: element("input", id="zahl", type="number"); for_ ist for an einem label.
    wert und an, wie das DOM danach heißt, setzen ein Feld vorab: element("input", id="zahl", wert="42")."""
    beschreibung = {"tag": tag}
    if tag in ("input", "option"):
        for eigen, name in (("wert", "value"), ("an", "checked" if tag == "input" else "selected")):
            if eigen in daten:
                daten[name] = daten.pop(eigen)
    elif tag == "textarea" and "wert" in daten:
        text = daten.pop("wert")
    elif tag == "select" and "wert" in daten:
        gewaehlt = str(daten.pop("wert"))
        kinder = [_gewaehlt(k, gewaehlt) for k in kinder]
    if id:
        beschreibung["id"] = id
    if klasse:
        beschreibung["klasse"] = klasse
    werte = {("for" if k in ("for_", "htmlFor") else k): v for k, v in (attribute or {}).items()}
    for name in [n for n in daten if n in _ATTRIBUTE.get(tag, "").split() or n == "for_"]:
        werte["for" if name == "for_" else name] = daten.pop(name)
    werte = {k: "" if v is True else str(v) for k, v in werte.items() if v is not False and v is not None}
    if werte:
        beschreibung["attribute"] = werte
    if daten:
        beschreibung["daten"] = {k: str(v) for k, v in daten.items()}
    if text is not None:
        kinder = [str(text), *kinder]
    if kinder:
        beschreibung["kinder"] = [k["$element"] if isinstance(k, dict) and "$element" in k else str(k) for k in kinder]
    return {"$element": beschreibung}


def warte(ms):
    """In ereignisse: Die Uhr geht um ms Millisekunden vor, und alles, was bis dahin fällig ist (setTimeout,
    setInterval, requestAnimationFrame), läuft (Welle S105)."""
    return ("", "warte", ms)


def rolle(pixel, wo="window"):
    """In ereignisse: Die Seite (oder mit wo="#liste" ein Element mit eigenem Balken) steht danach so viele Pixel unter
    ihrem Anfang, 0 ist ganz oben; wer auf scroll hört, erfährt es (Welle S124, Kit-BL-786). Höhen gibt es hier nicht:
    Die Seite rollt so weit, wie der Test sagt."""
    return (wo, "scroll", pixel)


def _ereignisse(liste):
    """Die Ereignisse, wie Node sie bekommt; was keins ist, liegt am Test."""
    fertig = []
    for e in [liste] if isinstance(liste, tuple) and liste and isinstance(liste[0], str) else liste:
        if not isinstance(e, (list, tuple)) or len(e) not in (2, 3) or not all(isinstance(t, str) for t in e[:2]):
            raise BrueckenFehler(f"das ist kein Ereignis: {e!r}. Eins ist (Selektor, Art), etwa (\"#los\", \"click\"), "
                                 "oder mit Angabe (\"#zahl\", \"input\", \"25\") oder warte(1000) oder rolle(400)")
        fertig.append(list(e))
    return fertig


def _dazu(uhr, speicher, antworten, dunkel=None, breite=None):
    """Uhr, Speicher, Antworten und was matchMedia sagt, für den Auftrag."""
    return {"uhr": None if uhr is None else str(uhr), "speicher": dict(speicher or {}), "antworten": list(antworten),
            "dunkel": dunkel, "breite": breite}


def selektor(text):
    """Das erste Element zu einem Selektor als Argument, etwa selektor("#spiel"), nach den Elementen davor."""
    return {"$selektor": text}


def merker(name):
    """Eine Funktion als Argument, die ihre Aufrufe merkt; sie stehen danach unter Lauf.aufrufe[name]."""
    return {"$merker": name}


_URSACHE = re.compile(r"^(?:FATAL ERROR|Segmentation fault|Aborted|Uncaught|\w*Error\b)|out of memory")


def _code(code):
    """Der Code, mit dem Node endete; ein negativer mit dem Namen seines Signals, etwa Code -6, SIGABRT."""
    try:
        return f"Code {code}, {signal.Signals(-code).name}" if code < 0 else f"Code {code}"
    except ValueError:
        return f"Code {code}"


def _ursache(stderr):
    """Die Zeilen von stderr, die den Abbruch nennen (Welle S76b), etwa FATAL ERROR: … JavaScript heap out of memory;
    ohne solche Zeile das Ende von stderr. Vorher kamen nur die letzten 800 Zeichen, bei einem vollen Speicher die
    Adressen des Stapels von V8."""
    zeilen = [z.strip() for z in stderr.splitlines() if z.strip()]
    kern = [z for z in zeilen if _URSACHE.search(z)]
    return " ".join(kern[:3])[:800] if kern else stderr.strip()[-800:]


_ZAHLEN = {"NaN": math.nan, "Infinity": math.inf, "-Infinity": -math.inf}


def _zu_json(wert):
    """Welle S77a (Kit-BL-576): der Wert, wie die Brücke ihn überträgt: NaN, Infinity und -Infinity als {"$zahl": …},
    in jeder Tiefe. JSON kennt sie nicht; vorher lehnte Node den Auftrag ab, und der Code lief nie."""
    if isinstance(wert, float) and not math.isfinite(wert):
        return {"$zahl": "NaN" if math.isnan(wert) else "Infinity" if wert > 0 else "-Infinity"}
    if isinstance(wert, (list, tuple)):
        return [_zu_json(w) for w in wert]
    if isinstance(wert, dict):
        return {k: _zu_json(v) for k, v in wert.items()}
    return wert


def _aus_json(objekt):
    """Welle S77a: {"$zahl": …} aus Node wieder als float (NaN, inf, -inf); jedes andere dict bleibt, wie es ist."""
    if len(objekt) == 1 and isinstance(objekt.get("$zahl"), str) and objekt["$zahl"] in _ZAHLEN:
        return _ZAHLEN[objekt["$zahl"]]
    return objekt


def _lauf(auftrag):
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js fehlt: node ist nicht im PATH")
    try:
        text = json.dumps(_zu_json(auftrag), allow_nan=False)
    except (TypeError, ValueError) as fehler:
        raise BrueckenFehler(f"die Brücke kann den Aufruf nicht übertragen: {fehler}. Sie trägt Zahlen (auch NaN und "
                             "Infinity), Texte, True, False, None, Listen und dicts mit Texten als Schlüssel; "
                             "undefined ist UNDEFINIERT") from None
    try:
        lauf = subprocess.run([node, str(BRUECKE)], input=text, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", cwd=WURZEL, timeout=FRIST_S, check=False)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"die Brücke zu Node scheiterte: Der Code lief länger als {FRIST_S} s, die Frist der "
                           "Brücke, etwa eine Schleife, die nie endet") from None
    zeilen = [z for z in lauf.stdout.splitlines() if z.strip()]
    if lauf.returncode != 0 or not zeilen:
        raise RuntimeError(f"die Brücke zu Node scheiterte ({_code(lauf.returncode)}): {_ursache(lauf.stderr)}")
    antwort = json.loads(zeilen[-1], object_hook=_aus_json)
    if "bruecke" in antwort:
        raise BrueckenFehler(f"die Brücke kann den Aufruf nicht übertragen: {antwort['bruecke']}")
    if "fehler" in antwort:
        f = antwort["fehler"]
        raise JsFehler(f["name"], f["nachricht"], f.get("stellen", ()), f.get("nur_browser", ()))
    return antwort


def rufe(modul, funktion, *argumente):
    """Ruft funktion aus modul (Pfad ab der Wurzel, etwa "src/logik/gitter.js") mit den Argumenten auf und liefert ihr
    Ergebnis als Python-Wert; ist funktion ein Wert, kommt er selbst. Wirft sie: JsFehler."""
    return _lauf({"modul": modul, "funktion": funktion, "argumente": list(argumente)})["wert"]


# Welle S75d: die Seite, wie der Browser sie lädt
LEERE_ELEMENTE = frozenset(("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
                            "track", "wbr"))


def _ohne_rand(kinder):
    """Die Kinder eines Elements ohne Leerraum an den Enden; vor, nach und zwischen Elementen bleibt ein Leerzeichen, wie
    im Browser: „Versuche: <span>0</span>“, „<b>Brot</b> <i>frisch</i>“ (Welle S105, Kit-BL-722)."""
    if kinder and isinstance(kinder[0], str):
        kinder[0] = kinder[0].lstrip()
    if kinder and isinstance(kinder[-1], str):
        kinder[-1] = kinder[-1].rstrip()
    kinder[:] = [k for k in kinder if k != ""]
    for kind in kinder:
        if isinstance(kind, dict):
            _ohne_rand(kind["kinder"])


class _Seite(HTMLParser):
    """Liest eine Seite: body ist die Liste der Elemente und Texte im body (ohne head, ohne Skripte, Leerraum wie bei
    _ohne_rand), module die Pfade aus <script type="module" src="…">, fehler der erste Grund, warum die Brücke die
    Seite nicht laden kann. Seit Welle S121 (Kit-BL-772) dazu kopf, die Elemente im head samt seinen Skripten, skripte,
    die aus dem body, und eigen, die Attribute von html, head und body."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.body, self.module, self.stile, self.fehler, self.titel = [], [], [], "", ""
        self.kopf, self.skripte, self.eigen = [], [], {"html": {}, "head": {}, "body": {}}
        self._stapel, self._im_head, self._im_skript, self._im_titel = [], False, False, False

    def _ziel(self):
        return self._stapel[-1]["kinder"] if self._stapel else self.kopf if self._im_head else self.body

    def handle_starttag(self, tag, attrs):
        self._element(tag, attrs, leer=tag in LEERE_ELEMENTE)

    def handle_startendtag(self, tag, attrs):
        self._element(tag, attrs, leer=True)

    def _element(self, tag, attrs, leer):
        werte = {k.lower(): ("" if v is None else v) for k, v in attrs}
        if tag == "script":
            if werte.get("type") != "module":
                self.fehler = self.fehler or "ein <script> ohne type=\"module\"; die Seite lädt ihre Module so"
            elif not werte.get("src"):
                self.fehler = self.fehler or "ein <script> ohne src; der Code gehört in ein Modul"
            else:
                self.module.append(werte["src"])
            self._im_skript = not leer
            (self.kopf if self._im_head else self.skripte).append({"tag": tag, "attribute": werte, "kinder": []})
            return
        if tag in ("html", "head", "body"):  # <body> beendet auch einen head ohne </head>
            self.eigen[tag].update(werte)
            self._im_head = tag == "head" and not leer or tag == "html" and self._im_head
            if tag != "html":
                self._stapel.clear()
            return
        self._im_titel = tag == "title" and not self._stapel  # nicht der Titel in einem <svg>
        if tag == "link" and "stylesheet" in werte.get("rel", "").split():
            self.stile.append(werte.get("href", ""))
        knoten = {"tag": tag, "attribute": werte, "kinder": []}
        self._ziel().append(knoten)
        if not leer:
            self._stapel.append(knoten)

    def handle_endtag(self, tag):
        if tag == "script":
            self._im_skript = False
        elif tag == "head":
            self._im_head = False
            self._stapel.clear()
        self._im_titel = False
        for i in range(len(self._stapel) - 1, -1, -1):
            if self._stapel[i]["tag"] == tag:
                del self._stapel[i:]
                break

    def handle_data(self, data):
        if self._im_titel:
            self.titel += data.strip()
        if (data.strip() or self._ziel()) and not self._im_skript and not (self._im_head and not self._stapel):
            roh = any(k["tag"] in ("pre", "textarea", "style") for k in self._stapel)
            self._ziel().append(data if roh else re.sub(r"[ \t\r\n]+", " ", data))

    def close(self):
        super().close()
        _ohne_rand(self.body)
        _ohne_rand(self.kopf)

    def rahmen(self):
        """Was um den body herum steht, für den Auftrag an Node."""
        return {"kopf": self.kopf, "eigen": self.eigen}


def im_seite(seite="src/index.html", ereignisse=(), uhr=None, speicher=None, antworten=(), module=True, zwischen=None,
             dunkel=None, breite=None):
    """Lädt die Seite (Pfad ab der Wurzel) wie ein Browser: ihren body (siehe _Seite), dann je <script type="module"
    src="…"> das Modul, dann die Ereignisse DOMContentLoaded und load; danach je (Selektor, Art) aus ereignisse ein
    Ereignis wie bei im_dom. Liefert einen Lauf ohne wert. Ein Skript ohne type="module" oder ohne src und ein Modul
    außerhalb des Projekts sind ValueError (Welle S75d), ebenso ein Modul, das es nicht gibt. Mit module=False steht die
    Seite da, wie sie in der Datei steht, ohne ihre Module; hinter der Seite darf stehen, was in der Adresszeile stünde,
    etwa "src/rezept.html?nr=3#zutaten" (Welle S105). Mit zwischen=n steht unter Lauf.zwischen, was vor dem Ereignis n
    (ab 0) in localStorage lag (Welle S106, Kit-BL-728). dunkel (True oder False) und breite (in Pixeln) sagen, was
    matchMedia dem Code antwortet; ohne sie trifft dort nichts zu (Welle S121, Kit-BL-772)."""
    adresse, seite = seite, re.split(r"[?#]", seite, maxsplit=1)[0]
    pfad = WURZEL / seite
    leser = _Seite()
    leser.feed(pfad.read_text(encoding="utf-8"))
    leser.close()
    if leser.fehler:
        raise ValueError(f"{seite}: {leser.fehler}")
    laden = []
    for src in leser.module if module else ():
        try:
            laden.append((pfad.parent / src).resolve().relative_to(WURZEL).as_posix())
        except ValueError:
            raise ValueError(f"{seite}: das Modul {src} liegt nicht im Projekt; der Pfad gilt ab der Seite, etwa "
                             "main.js") from None
    fehlt = [m for m in laden if not (WURZEL / m).is_file()]
    if fehlt:
        raise ValueError(f"{seite}: {', '.join(fehlt)} gibt es noch nicht, darum geschieht auf der Seite nichts. Was in der "
                         f"Seite selbst steht, zeigt im_seite(\"{seite}\", module=False)")
    antwort = _lauf({"seite": {"body": leser.body, "module": laden}, "ereignisse": _ereignisse(ereignisse),
                     "adresse": adresse, "titel": leser.titel, "zwischen": zwischen, **leser.rahmen(),
                     **_dazu(uhr, speicher, antworten, dunkel, breite)})
    return _ergebnis(antwort, leser)


def _ergebnis(antwort, leser):
    dom, html = _baum(antwort.get("dom", {})), _baum(antwort.get("html", {"tag": "html"}))
    html["kinder"] = [_baum(antwort.get("kopf", {"tag": "head"})), dom]
    return Lauf(antwort.get("wert"), dom, antwort.get("aufrufe", {}),
                antwort.get("konsole", []), antwort.get("speicher", {}), _baum(antwort.get("fokus", {})),
                antwort.get("zuhoerer", []), antwort.get("nur_browser", []), antwort.get("titel", ""),
                [*leser.stile, *leser.module], antwort.get("zwischen", {}), html,
                [Knoten({k: v for k, v in s.items() if v}) for s in leser.skripte], antwort.get("gerollt", 0))


def im_dom(modul, funktion, *argumente, seite=None, ereignisse=(), uhr=None, speicher=None, antworten=(), dunkel=None,
           breite=None):
    """Wie rufe, mit einem DOM: Danach geht je (Selektor, Art) aus ereignisse ein Ereignis an das erste passende
    Element, etwa ("#spiel .zelle", "click"). Liefert einen Lauf. Mit seite="src/index.html" steht vorher der body
    dieser Seite da, ohne ihre Module, und selektor("#brett") ist ein Element daraus (Kit-BL-722). Ereignisse mit einer
    Angabe, uhr, speicher und antworten stehen oben in diesem Modul (Welle S105), dunkel und breite bei im_seite."""
    leser = _Seite()
    if seite:
        leser.feed((WURZEL / seite).read_text(encoding="utf-8"))
        leser.close()
    antwort = _lauf({"modul": modul, "funktion": funktion, "argumente": list(argumente), "dom": True, "body": leser.body,
                     "ereignisse": _ereignisse(ereignisse), "adresse": seite, "titel": leser.titel, **leser.rahmen(),
                     **_dazu(uhr, speicher, antworten, dunkel, breite)})
    return _ergebnis(antwort, leser)
