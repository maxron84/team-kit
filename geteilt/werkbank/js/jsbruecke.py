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
statt kinder "text"; was leer ist, fehlt. Das DOM ist eine Attrappe, kein Browser: Elemente, Text, Klassen, dataset,
Attribute, Ereignisse mit Aufsteigen, querySelector mit einfachen Selektoren, innerHTML nur zum Leeren.

Seit Welle S75d trägt ein Element auch Kinder, etwa element("div", id="brett", kinder=[element("button",
klasse="zelle", z=2, s=3)]), und im_seite lädt die Seite selbst, wie der Browser sie lädt: ihren body, dann ihre
Module, dann die Ereignisse:

    def test_die_seite_startet_das_spiel():
        lauf = im_seite("src/index.html", ereignisse=[("#brett .zelle", "click")])
        assert len(lauf.dom["kinder"][0]["kinder"]) == 64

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
    """Die Funktion warf: name ist der Name des Fehlers in JavaScript (etwa RangeError), nachricht sein Text."""

    def __init__(self, name, nachricht):
        super().__init__(f"{name}: {nachricht}")
        self.name = name
        self.nachricht = nachricht


@dataclass
class Lauf:
    """Ein Aufruf im DOM: wert (das Ergebnis), dom (der Baum von body), aufrufe (je Merker die Argumente seiner
    Aufrufe) und konsole (die Zeilen von console.log und Verwandten)."""
    wert: object = None
    dom: dict = field(default_factory=dict)
    aufrufe: dict = field(default_factory=dict)
    konsole: list = field(default_factory=list)


def element(tag, id=None, klasse=None, kinder=(), **daten):
    """Ein neues Element im body als Argument, etwa element("main", id="spiel"); daten werden sein dataset. kinder:
    weitere element(...) oder Texte darin, in ihrer Folge (Welle S75d)."""
    beschreibung = {"tag": tag}
    if id:
        beschreibung["id"] = id
    if klasse:
        beschreibung["klasse"] = klasse
    if daten:
        beschreibung["daten"] = {k: str(v) for k, v in daten.items()}
    if kinder:
        beschreibung["kinder"] = [k["$element"] if isinstance(k, dict) and "$element" in k else str(k) for k in kinder]
    return {"$element": beschreibung}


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
        raise JsFehler(antwort["fehler"]["name"], antwort["fehler"]["nachricht"])
    return antwort


def rufe(modul, funktion, *argumente):
    """Ruft funktion aus modul (Pfad ab der Wurzel, etwa "src/logik/gitter.js") mit den Argumenten auf und liefert ihr
    Ergebnis als Python-Wert; ist funktion ein Wert, kommt er selbst. Wirft sie: JsFehler."""
    return _lauf({"modul": modul, "funktion": funktion, "argumente": list(argumente)})["wert"]


# Welle S75d: die Seite, wie der Browser sie lädt
LEERE_ELEMENTE = frozenset(("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
                            "track", "wbr"))


class _Seite(HTMLParser):
    """Liest eine Seite: body ist die Liste der Elemente und Texte im body (ohne head, ohne Skripte, Text ohne
    Leerraum an den Enden), module die Pfade aus <script type="module" src="…">, fehler der erste Grund, warum die
    Brücke die Seite nicht laden kann."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.body, self.module, self.fehler = [], [], ""
        self._stapel, self._im_head, self._im_skript = [], False, False

    def _ziel(self):
        return self._stapel[-1]["kinder"] if self._stapel else self.body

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
            return
        if tag == "head":
            self._im_head = not leer
        if tag in ("html", "head", "body") or self._im_head:
            return
        knoten = {"tag": tag, "attribute": werte, "kinder": []}
        self._ziel().append(knoten)
        if not leer:
            self._stapel.append(knoten)

    def handle_endtag(self, tag):
        if tag == "script":
            self._im_skript = False
        elif tag == "head":
            self._im_head = False
        for i in range(len(self._stapel) - 1, -1, -1):
            if self._stapel[i]["tag"] == tag:
                del self._stapel[i:]
                break

    def handle_data(self, data):
        if data.strip() and not self._im_head and not self._im_skript:
            self._ziel().append(data.strip())


def im_seite(seite="src/index.html", ereignisse=()):
    """Lädt die Seite (Pfad ab der Wurzel) wie ein Browser: ihren body (siehe _Seite), dann je <script type="module"
    src="…"> das Modul, dann die Ereignisse DOMContentLoaded und load; danach je (Selektor, Art) aus ereignisse ein
    Ereignis wie bei im_dom. Liefert einen Lauf ohne wert. Ein Skript ohne type="module" oder ohne src und ein Modul
    außerhalb des Projekts sind ValueError (Welle S75d)."""
    pfad = WURZEL / seite
    leser = _Seite()
    leser.feed(pfad.read_text(encoding="utf-8"))
    leser.close()
    if leser.fehler:
        raise ValueError(f"{seite}: {leser.fehler}")
    module = []
    for src in leser.module:
        try:
            module.append((pfad.parent / src).resolve().relative_to(WURZEL).as_posix())
        except ValueError:
            raise ValueError(f"{seite}: das Modul {src} liegt nicht im Projekt; der Pfad gilt ab der Seite, etwa "
                             "main.js") from None
    antwort = _lauf({"seite": {"body": leser.body, "module": module}, "ereignisse": [list(e) for e in ereignisse]})
    return Lauf(None, antwort.get("dom", {}), antwort.get("aufrufe", {}), antwort.get("konsole", []))


def im_dom(modul, funktion, *argumente, ereignisse=()):
    """Wie rufe, mit einem DOM: Danach geht je (Selektor, Art) aus ereignisse ein Ereignis an das erste passende
    Element, etwa ("#spiel .zelle", "click"). Liefert einen Lauf."""
    antwort = _lauf({"modul": modul, "funktion": funktion, "argumente": list(argumente), "dom": True,
                     "ereignisse": [list(e) for e in ereignisse]})
    return Lauf(antwort.get("wert"), antwort.get("dom", {}), antwort.get("aufrufe", {}), antwort.get("konsole", []))
