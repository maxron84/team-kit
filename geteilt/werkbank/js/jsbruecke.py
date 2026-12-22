"""Die Brücke von pytest zu JavaScript (vom T.E.A.M.-Kit, Kit-BL-395, Welle S75a). Nicht von Hand ändern: Ein Update
des Kits legt sie neu ab.

Die Tests des Projekts bleiben pytest; sie rufen eine exportierte Funktion eines ES-Moduls über Node auf:

    from jsbruecke import JsFehler, rufe

    def test_ein_leeres_gitter():
        assert rufe("src/gitter.js", "leeresGitter", 2, 3, ".") == [[".", ".", "."], [".", ".", "."]]

    def test_eine_falsche_groesse():
        with pytest.raises(JsFehler, match="RangeError"):
            rufe("src/gitter.js", "leeresGitter", 0, 1, ".")

Argumente und Ergebnis gehen als JSON hin und her: Zahlen, Texte, True/False, None, Listen und dicts. undefined kommt
als None, eine Funktion als Text "<funktion>", ein Element des DOM als dict wie unten. Wirft die Funktion, kommt
JsFehler mit name (etwa "RangeError") und nachricht. Jeder Aufruf ist ein eigener Lauf von Node: Nichts bleibt von
einem Aufruf zum nächsten.

Für Code am DOM gibt es im_dom: Vor dem Aufruf liegt ein kleines DOM bereit (document mit body), danach kommt der
Baum von body zurück, dazu je Merker die Argumente seiner Aufrufe und was die Konsole schrieb:

    def test_zeichne_und_klick():
        lauf = im_dom("src/brett.js", "zeichne", [["S", "."]], element("main", id="spiel"), DOKUMENT)
        assert lauf.dom["kinder"][0]["kinder"][0] == {"tag": "div", "klasse": "zeile", "kinder": [...]}
        lauf = im_dom("src/klick.js", "verdrahte", element("main", id="spiel"), merker("klicks"),
                      ereignisse=[("#spiel", "click")])
        assert lauf.aufrufe["klicks"] == [...]

Ein Element im Baum: {"tag": "div", "id": …, "klasse": …, "daten": {dataset}, "attribute": {…}, "kinder": […]} oder
statt kinder "text"; was leer ist, fehlt. Das DOM ist eine Attrappe, kein Browser: Elemente, Text, Klassen, dataset,
Attribute, Ereignisse mit Aufsteigen, querySelector mit einfachen Selektoren, innerHTML nur zum Leeren.
"""
import json
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
BRUECKE = Path(__file__).resolve().with_name("jsbruecke.mjs")
FRIST_S = 60
DOKUMENT = {"$document": True}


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


def element(tag, id=None, klasse=None, **daten):
    """Ein neues Element im body als Argument, etwa element("main", id="spiel"); daten werden sein dataset."""
    beschreibung = {"tag": tag}
    if id:
        beschreibung["id"] = id
    if klasse:
        beschreibung["klasse"] = klasse
    if daten:
        beschreibung["daten"] = {k: str(v) for k, v in daten.items()}
    return {"$element": beschreibung}


def selektor(text):
    """Das erste Element zu einem Selektor als Argument, etwa selektor("#spiel"), nach den Elementen davor."""
    return {"$selektor": text}


def merker(name):
    """Eine Funktion als Argument, die ihre Aufrufe merkt; sie stehen danach unter Lauf.aufrufe[name]."""
    return {"$merker": name}


def _lauf(auftrag):
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js fehlt: node ist nicht im PATH")
    lauf = subprocess.run([node, str(BRUECKE)], input=json.dumps(auftrag), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", cwd=WURZEL, timeout=FRIST_S, check=False)
    zeilen = [z for z in lauf.stdout.splitlines() if z.strip()]
    if lauf.returncode != 0 or not zeilen:
        raise RuntimeError(f"die Brücke zu Node scheiterte (Code {lauf.returncode}): {lauf.stderr.strip()[-800:]}")
    antwort = json.loads(zeilen[-1])
    if "fehler" in antwort:
        raise JsFehler(antwort["fehler"]["name"], antwort["fehler"]["nachricht"])
    return antwort


def rufe(modul, funktion, *argumente):
    """Ruft funktion aus modul (Pfad ab der Wurzel, etwa "src/gitter.js") mit den Argumenten auf und liefert ihr
    Ergebnis als Python-Wert; ist funktion ein Wert, kommt er selbst. Wirft sie: JsFehler."""
    return _lauf({"modul": modul, "funktion": funktion, "argumente": list(argumente)})["wert"]


def im_dom(modul, funktion, *argumente, ereignisse=()):
    """Wie rufe, mit einem DOM: Danach geht je (Selektor, Art) aus ereignisse ein Ereignis an das erste passende
    Element, etwa ("#spiel .zelle", "click"). Liefert einen Lauf."""
    antwort = _lauf({"modul": modul, "funktion": funktion, "argumente": list(argumente), "dom": True,
                     "ereignisse": [list(e) for e in ereignisse]})
    return Lauf(antwort.get("wert"), antwort.get("dom", {}), antwort.get("aufrufe", {}), antwort.get("konsole", []))
