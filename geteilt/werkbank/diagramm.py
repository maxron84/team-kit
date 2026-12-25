"""Das Diagramm des Programms (Skizze H, Welle S58, Kit-BL-536): ein Bild des Aufbaus, aus dem Code, ohne Modell.

Der Owner am 2026-12-20: „Ich habe mal eine Frage, ist es dem lokalen teamkit möglich nach jeder Kaskade ein Fluss-
oder ähnliches Diagramm anzulegen und immer weiter auszubauen und dieses dann nach Abschluss zu präsentieren?“ Auf
die Wahl A (die Werkbank erzeugt es aus dem Code), B (das Modell zeichnet den Ablauf) oder C (beides): „A es geht mir
genau darum, eher den technischen Teil, die Specs können in einem weiteren Diagramm gerne abgebildet werden, oder
beides kombiniert.“

Die Datei <Plan-Ordner>/diagramm.md trägt zwei Diagramme in Mermaid; VSCodium zeigt sie mit der Erweiterung Markdown
Preview Enhanced (Strg+K V), GitHub von selbst:
- Aufbau: je Modul des Produktivcodes und des weiteren Codes (Python) seine Funktionen und Klassen, wer wen aufruft,
  wo das Programm startet und wo es nach außen geht: Datenbank, REST-Dienst, Browser über HTTP, Dateien, Programme,
  Terminal. Gelesen mit ast, nie ausgeführt; was sich nur zur Laufzeit zeigt (ein Aufruf über eine Variable, eine
  Methode eines Objekts), sieht es nicht, außer an den Namen in METHODEN.
- Kaskaden: der Zweck aus AGENTS.md, je Kaskade mit Doc die Zeile Plan ihres Auftrags und die Dateien des
  Produktivcodes, die sie geändert hat (vom Commit ihres Plans bis zu dem der nächsten).
Grün ist, was seit dem committeten Diagramm dazukam (git show HEAD:…, so bleibt es über mehrere Aufrufe gleich); die
Liste darunter sagt es in Worten, für den Berater. Die Handabnahme schreibt die Datei (handabnahme.main), das Verb
werkbank.py diagramm auf Zuruf. Den Aufbau gab es erst nur für Python (Kit-BL-538); die Kaskaden für jede Sprache.

Welle S63 (Kit-BL-549): Der Owner nach Kaskade 3 im Feld: „das Diagramm könnte besser formatiert sein und am Ende
unten reißt der Text unerwartet ab mit ...“. Mermaid bricht eine Beschriftung von sich aus bei 200 Pixeln um; die
Kästen der Kaskaden wurden schmal und hoch, und ihr Text war nach 90 Zeichen mitten im Wort gekürzt („der Befe…“).
Jede Kaskade zeigte mit einer eigenen Kante auf dieselbe Datei; das gab eine Treppe. Die Liste „Neu seit dem letzten
Diagramm“ kürzte den gekürzten Text noch einmal. Seitdem: Die Kaskaden stehen in einer Linie, je Kasten fett der
Titel, darunter die ganze Zusage und kursiv die geänderten Dateien; Mermaid bricht erst bei BREITE Pixeln um
(Kopf des Blocks, config), und die Liste nennt jede Zusage ganz.

Welle S76c (Kit-BL-538): den Aufbau gibt es für jede Sprache des Kits, auch gemischt in einem Projekt: Python wie
bisher mit ast, Bash, JavaScript mit Seite und Stil, Dart und Flutter aus dem Text (aufbau_sprachen). Im ersten
Projekt in JavaScript (`Feld M`) stand unter Aufbau nur der Hinweis, er gelte bisher nur für Python. Der Owner am
2026-12-23: „… vor allen Dingen ausrüsten für alle unterstützten Sprachen und Frameworks.“ Dazu kamen Quellen nach
außen: die Seite im Browser (DOM), der Speicher im Browser, der Speicher auf dem Gerät und der Bildschirm in Flutter.
"""
import ast
import re
import subprocess
import sys
from pathlib import Path

import aufbau_sprachen
import handabnahme
import kitpfade

DATEI = "diagramm.md"
EXIT_OK = 0
EXIT_AUFRUF = 2
# Ab so vielen Funktionen zeigt der Aufbau nur die Module und ihre Verbindungen; sonst wird das Bild unlesbar.
HOECHSTENS_FUNKTIONEN = 60
TEXT_ZEICHEN = 90
# Welle S63 (Kit-BL-549): Mermaid bricht eine Beschriftung erst bei so vielen Pixeln um (sonst bei 200).
BREITE = 440
KOPF_BREIT = f"---\nconfig:\n  flowchart:\n    wrappingWidth: {BREITE}\n---"
# Zeichen, die in einer Beschriftung etwas bedeuten, als Code von Mermaid (#35; ist #); # zuerst.
_ZEICHEN = (("#", "#35;"), ("&", "#38;"), ('"', "#quot;"), ("<", "#lt;"), (">", "#gt;"))
# Die Quellen außerhalb des Programms: Schlüssel -> (Beschriftung, Form in Mermaid).
QUELLEN = {
    "db": ("sqlite-Datenbank", '[("{}")]'),
    "rest": ("REST-Dienst", '{{{{"{}"}}}}'),
    "http": ("Browser über HTTP", '[/"{}"/]'),
    "dateien": ("Dateien", '[["{}"]]'),
    "programme": ("Programme", '[["{}"]]'),
    "terminal": ("Terminal", '>"{}"]'),
    # Welle S76c (Kit-BL-538): für JavaScript im Browser und für Flutter
    "dom": ("Seite im Browser (DOM)", '[/"{}"/]'),
    "speicher": ("Speicher im Browser", '[("{}")]'),
    "geraet": ("Speicher auf dem Gerät", '[("{}")]'),
    "bildschirm": ("Bildschirm (Flutter)", '[/"{}"/]'),
    "mariadb": ("MariaDB-Datenbank", '[("{}")]'),  # Welle S84a (Kit-BL-582): PHP mit PDO
}
# Der volle Name eines Aufrufs (nach den imports des Moduls) -> die Quelle; PRAEFIXE gelten für ganze Pakete.
AUFRUFE = {
    "sqlite3.connect": "db",
    "urllib.request.urlopen": "rest", "http.client.HTTPConnection": "rest", "http.client.HTTPSConnection": "rest",
    "http.server.HTTPServer": "http", "http.server.ThreadingHTTPServer": "http",
    "subprocess.run": "programme", "subprocess.Popen": "programme", "subprocess.check_output": "programme",
    "subprocess.call": "programme", "os.system": "programme",
    "open": "dateien", "print": "terminal", "input": "terminal", "argparse.ArgumentParser": "terminal",
}
PRAEFIXE = {"requests.": "rest", "httpx.": "rest", "flask.": "http", "fastapi.": "http"}
# Methoden, deren Namen allein schon sagen, wohin es geht (der Typ des Objekts steht nicht im Code).
METHODEN = {"read_text": "dateien", "write_text": "dateien", "read_bytes": "dateien", "write_bytes": "dateien",
            "execute": "db", "executemany": "db", "executescript": "db", "serve_forever": "http"}
GRUEN = "fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px"
_UMLAUTE = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss"})


def kennung(*teile):
    """Eine Kennung für Mermaid aus den Teilen: nur Buchstaben, Ziffern und _, Umlaute umschrieben."""
    roh = "__".join(teile).translate(_UMLAUTE)
    return re.sub(r"[^A-Za-z0-9_]", "_", roh)


def text(wert, zeichen=TEXT_ZEICHEN):
    """Ein Text für eine Beschriftung in Anführungszeichen: eine Zeile, ohne " und `, höchstens zeichen lang."""
    wert = " ".join(str(wert).replace('"', "'").replace("`", "").split())
    return wert if len(wert) <= zeichen else wert[:zeichen - 1].rstrip() + "…"


def sicher(wert):
    """Ein Text für eine Beschriftung in Anführungszeichen, ganz (Welle S63, Kit-BL-549): eine Zeile, ohne `, und was
    in Mermaid oder HTML etwas bedeutet (# & " < >), als Code von Mermaid; so bleibt etwa --datenbank=<Pfad> stehen."""
    wert = " ".join(str(wert).replace("`", "").split())
    for zeichen, code in _ZEICHEN:
        wert = wert.replace(zeichen, code)
    return wert


def dateien(wurzel):
    """Die Python-Dateien des Produktivcodes und des weiteren Codes, ohne Tests und Caches: [(Pfad, Modul)], der Pfad
    relativ zur Wurzel mit /, das Modul wie die Tests es importieren (relativ zum Produktivcode, mit Punkten)."""
    wurzel = Path(wurzel)
    basis = wurzel / kitpfade.produktivcode()
    kandidaten = sorted(basis.rglob("*.py")) if basis.is_dir() else []
    for eintrag in kitpfade.weiterer_code():
        pfad = wurzel / eintrag
        if pfad.is_dir():
            kandidaten += sorted(pfad.rglob("*.py"))
        elif pfad.suffix == ".py" and pfad.is_file():
            kandidaten.append(pfad)
    gefunden, gesehen = [], set()
    for pfad in kandidaten:
        if ("__pycache__" in pfad.parts or pfad.name.startswith("test_") or pfad.name.endswith("_test.py")
                or pfad.name == "conftest.py" or pfad in gesehen or pfad.is_relative_to(wurzel / "team")):
            continue
        gesehen.add(pfad)
        teile = (pfad.relative_to(basis) if pfad.is_relative_to(basis) else Path(pfad.name)).with_suffix("").parts
        modul = ".".join(teile[:-1] if teile[-1] == "__init__" and len(teile) > 1 else teile)
        gefunden.append((pfad.relative_to(wurzel).as_posix(), modul))
    return gefunden


def _voll(ausdruck):
    """Der gepunktete Name eines Ausdrucks wie a.b.c; None für alles andere."""
    teile = []
    while isinstance(ausdruck, ast.Attribute):
        teile.append(ausdruck.attr)
        ausdruck = ausdruck.value
    if isinstance(ausdruck, ast.Name):
        return ".".join([ausdruck.id, *reversed(teile)])
    return None


def _imports(baum, modul, module):
    """Drei Tafeln aus den imports eines Moduls: Name -> Modul des Projekts, Name -> (Modul, Funktion) des Projekts,
    Name -> voller Name außerhalb."""
    projekt, funktionen, aussen = {}, {}, {}
    paket = modul.split(".")[:-1]
    for knoten in ast.walk(baum):
        if isinstance(knoten, ast.Import):
            for a in knoten.names:
                if a.name in module:
                    projekt[a.asname or a.name] = a.name
                elif a.asname:
                    aussen[a.asname] = a.name
                else:
                    aussen[a.name.split(".")[0]] = a.name.split(".")[0]
        elif isinstance(knoten, ast.ImportFrom):
            von = knoten.module or ""
            if knoten.level:
                von = ".".join(paket[:len(paket) - knoten.level + 1] + ([von] if von else []))
            for a in knoten.names:
                name = a.asname or a.name
                if f"{von}.{a.name}".strip(".") in module:
                    projekt[name] = f"{von}.{a.name}".strip(".")
                elif von in module:
                    funktionen[name] = (von, a.name)
                else:
                    aussen[name] = f"{von}.{a.name}" if von else a.name
    return projekt, funktionen, aussen


def _quelle(name, aussen):
    """Die Quelle eines Aufrufs mit dem gepunkteten Namen name, nach den imports aufgelöst; None ohne Quelle."""
    kopf, _, rest = name.partition(".")
    voll = (aussen[kopf] + ("." + rest if rest else "")) if kopf in aussen else name
    if voll in AUFRUFE and (kopf in aussen or voll in ("open", "print", "input")):
        return AUFRUFE[voll]
    for praefix, quelle in PRAEFIXE.items():
        if kopf in aussen and voll.startswith(praefix):
            return quelle
    if "." in name and kopf not in aussen:
        return METHODEN.get(name.rsplit(".", 1)[1])
    return None


def _startblock(knoten):
    return (isinstance(knoten, ast.If) and isinstance(knoten.test, ast.Compare) and len(knoten.test.comparators) == 1
            and {ast.unparse(knoten.test.left), ast.unparse(knoten.test.comparators[0])} == {"__name__",
                                                                                            "'__main__'"})


def aufbau(wurzel):
    """Der Aufbau als (knoten, gruppen, kanten, fehler): knoten {id: (Beschriftung, Form, Gruppe)}, gruppen {id:
    Beschriftung} je Datei, kanten [(von, nach)] sortiert und ohne Doppel, fehler [Pfad] der Dateien, die sich nicht
    lesen lassen. Funktionen und Klassen oberster Ebene sind Knoten; ein Aufruf in einer Methode zählt für ihre Klasse.
    Python liest ast (_aufbau_python), Bash, JavaScript mit Seite und Stil, Dart und Flutter aufbau_sprachen (Welle
    S76c, Kit-BL-538); ein Projekt darf mehrere tragen."""
    knoten, gruppen, kanten, fehler = _aufbau_python(wurzel)
    k, g, e, f = aufbau_sprachen.aufbau(wurzel)
    knoten.update(k)
    gruppen.update(g)
    kanten |= e
    fehler += f
    for _, nach in sorted(kanten):
        if nach.startswith("q__") and nach not in knoten:
            beschriftung, form = QUELLEN[nach[3:]]
            knoten[nach] = (beschriftung, form, None)
    funktionen = [k for k in knoten if k.startswith("f__")]
    if len(funktionen) > HOECHSTENS_FUNKTIONEN:
        return _nur_module(knoten, gruppen, kanten, fehler)
    return knoten, gruppen, sorted(kanten), fehler


def _aufbau_python(wurzel):
    """Der Aufbau des Codes in Python (Welle S58): (knoten, gruppen, kanten als Menge, fehler), die Quellen nur als
    Kennung in den Kanten."""
    wurzel = Path(wurzel)
    gelesen, fehler = [], []
    for pfad, modul in dateien(wurzel):
        try:
            gelesen.append((pfad, modul, ast.parse((wurzel / pfad).read_text(encoding="utf-8", errors="replace"))))
        except (SyntaxError, ValueError):
            fehler.append(pfad)
    namen = {modul: {k.name for k in baum.body if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef,
                                                                     ast.ClassDef))}
             for _, modul, baum in gelesen}
    knoten, gruppen, kanten = {}, {}, set()
    for pfad, modul, baum in gelesen:
        gruppen[kennung("m", modul)] = pfad
        projekt, funktionen, aussen = _imports(baum, modul, namen)

        def ziel(name, hier=modul, projekt=projekt, funktionen=funktionen, aussen=aussen):
            """Die Kennung, die ein Aufruf mit dem gepunkteten Namen name trifft; None ohne Ziel."""
            kopf, _, rest = name.partition(".")
            if not rest and kopf in namen[hier]:
                return kennung("f", hier, kopf)
            if not rest and kopf in funktionen and funktionen[kopf][1] in namen.get(funktionen[kopf][0], ()):
                return kennung("f", *funktionen[kopf])
            if kopf in projekt and rest.split(".")[0] in namen.get(projekt[kopf], ()):
                return kennung("f", projekt[kopf], rest.split(".")[0])
            quelle = _quelle(name, aussen)
            return kennung("q", quelle) if quelle else None

        for teil in baum.body:
            if isinstance(teil, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                von = kennung("f", modul, teil.name)
                art = " (Klasse)" if isinstance(teil, ast.ClassDef) else ""
                knoten[von] = (teil.name + art, '["{}"]', kennung("m", modul))
            elif _startblock(teil):
                von = kennung("s", modul)
                knoten[von] = (f"Start: {pfad}", '(["{}"])', None)
            else:
                continue
            for aufruf in (k for k in ast.walk(teil) if isinstance(k, ast.Call)):
                name = _voll(aufruf.func)
                nach = ziel(name) if name and not name.startswith(("self.", "cls.")) else None
                if (nach is None and name is None and isinstance(aufruf.func, ast.Attribute)
                        and aufruf.func.attr in METHODEN):  # an einem Ergebnis: Path(pfad).write_text(...)
                    nach = kennung("q", METHODEN[aufruf.func.attr])
                if nach and nach != von:
                    kanten.add((von, nach))
    return knoten, gruppen, kanten, fehler


def _nur_module(knoten, gruppen, kanten, fehler):
    """Der Aufbau ohne Funktionen: je Datei ein Knoten, die Kanten zwischen den Dateien und zu den Quellen."""
    zu = {k: wert[2] for k, wert in knoten.items() if k.startswith("f__")}
    neu = {g: (pfad, '["{}"]', None) for g, pfad in gruppen.items()}
    neu.update({k: wert for k, wert in knoten.items() if not k.startswith("f__")})
    kanten = {(zu.get(v, v), zu.get(n, n)) for v, n in kanten}
    return neu, {}, sorted((v, n) for v, n in kanten if v != n), fehler


def _zweck(wurzel):
    """Die Zeile Zweck der Tabelle in AGENTS.md, ganz (handabnahme.agents kürzt auf 200 Zeichen); "" ohne."""
    for z in handabnahme._lesen(Path(wurzel) / "AGENTS.md").split("\n"):
        m = re.fullmatch(r"\|\s*Zweck\s*\|\s*(.*?)\s*\|", z.strip())
        if m:
            return m.group(1)
    return ""


def zusagen(wurzel):
    """Die Kaskaden mit Doc in ihrer Folge (Welle S63, Kit-BL-549): je {"n", "titel", "zusage", "dateien"}, der Titel
    aus der Zeile Plan ihres Auftrags, die Zusage aus der Zeile Auftrag, beide ganz, und die Dateien des
    Produktivcodes, die sie geändert hat (vom Commit ihres Plans bis zu dem der nächsten), sortiert."""
    wurzel = Path(wurzel)
    zu = handabnahme.geschlossene(wurzel)
    folge = sorted(zu)
    ergebnis = []
    for i, k in enumerate(folge):
        plan = zu[k]
        kopf = handabnahme.kopf(handabnahme._lesen(wurzel / plan[:-3] / "auftrag.md")) if plan else {}
        eintrag = {"n": k, "titel": " ".join(str(kopf.get("Plan", f"Kaskade {k}")).split()),
                   "zusage": " ".join(str(kopf.get("Auftrag", "")).split()), "dateien": []}
        ergebnis.append(eintrag)
        von = handabnahme._angelegt(wurzel, plan) if plan else ""
        eintrag["commit"] = von  # Welle S65: der Commit ihres Plans, für die Folge der Frank-Fixes
        bis = (handabnahme._angelegt(wurzel, zu[folge[i + 1]]) if i + 1 < len(folge) and zu[folge[i + 1]]
               else "HEAD")
        if not von or not bis:
            continue
        geaendert = handabnahme._git(wurzel, "diff", "--name-only", von, bis, "--", kitpfade.produktivcode(),
                                     *kitpfade.weiterer_code())
        eintrag["dateien"] = sorted(z for z in geaendert.split("\n") if z and (wurzel / z).exists())
    return ergebnis


_ERLEDIGT = re.compile(r"erledigt \(Frank-Fix, ([0-9a-f]{7,40})\)")


def frank_fixes(wurzel):
    """Welle S65 (Kit-BL-553): die Frank-Fixes ohne Kaskade (werkbank.py frankfix, Welle S64), die erledigt sind: je
    Fund im Beutebuch mit einem Angreifer „… Frank-Fix)“ und dem Status erledigt (Frank-Fix, <commit>) ein dict mit
    hm, titel, commit, zeit (Sekunden seit 1970) und den Dateien des Produktivcodes, die der Commit änderte; nach der
    Zeit. Funde, die Frank in der Fix-Phase einer Kaskade behob, gehören zu ihrer Kaskade und zählen nicht."""
    wurzel = Path(wurzel)
    try:
        text = (wurzel / kitpfade.beutebuch()).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    except OSError:
        return []
    ergebnis = []
    for block in re.split(r"(?m)^(?=### HM-\d+ — )", text):
        kopf = re.match(r"### (HM-\d+) — (.+)", block)
        angreifer = re.search(r"^- \*\*Angreifer\*\*: (.+)$", block, re.M)
        status = re.search(r"^- \*\*Status\*\*: (.+)$", block, re.M)
        erledigt = _ERLEDIGT.match(status.group(1).strip()) if status else None
        if not (kopf and angreifer and "Frank-Fix)" in angreifer.group(1) and erledigt):
            continue
        commit = erledigt.group(1)
        zeit = handabnahme._git(wurzel, "log", "-1", "--format=%ct", commit).strip()
        dateien = handabnahme._git(wurzel, "show", "--name-only", "--format=", commit, "--",
                                   kitpfade.produktivcode(), *kitpfade.weiterer_code())
        ergebnis.append({"hm": kopf.group(1), "titel": " ".join(kopf.group(2).split()), "commit": commit,
                         "zeit": int(zeit) if zeit.isdigit() else 0,
                         "dateien": sorted(z for z in dateien.split("\n") if z and (wurzel / z).exists())})
    return sorted(ergebnis, key=lambda f: (f["zeit"], int(f["hm"][3:])))


def _vorher(wurzel, frueher, spaeter):
    """Ob der Commit frueher in der Geschichte vor spaeter liegt (git merge-base --is-ancestor); die Zeit eines Commits
    hat nur Sekunden, und zwei Commits derselben Sekunde stünden sonst in beliebiger Folge."""
    r = subprocess.run(["git", "-C", str(wurzel), "merge-base", "--is-ancestor", frueher, spaeter],
                       capture_output=True, text=True)
    return r.returncode == 0 and frueher != spaeter


def fx(hm):
    """Die Kennung eines Frank-Fixes im Diagramm: fx<n>."""
    return f"fx{hm.split('-')[1]}"


def kaskaden(wurzel, daten=None, fixes=None):
    """Die Kaskaden als (knoten, kanten): der Zweck aus AGENTS.md, dann je Kaskade mit Doc ein Kasten, fett der Titel
    (Zeile Plan ihres Auftrags), darunter ihre ganze Zusage (Zeile Auftrag) und kursiv die Dateien des Produktivcodes,
    die sie geändert hat; in ihrer Folge gestrichelt verbunden, in einer Linie (Welle S63, Kit-BL-549: vorher je Datei
    ein Knoten mit einer Kante von jeder Kaskade, das gab eine Treppe). daten sind die von zusagen, sonst liest es sie.
    Seit Welle S65 (Kit-BL-553) steht jeder Frank-Fix ohne Kaskade (fixes, sonst frank_fixes) als Kasten mit runden
    Ecken in der Linie, hinter der letzten Kaskade, deren Plan vor seinem Fix entstand. Die Beschriftungen sind fertig
    für Mermaid (sicher), mermaid kürzt sie nicht."""
    wurzel = Path(wurzel)
    knoten, kanten = {}, []
    zweck = _zweck(wurzel)
    if zweck:
        knoten["z"] = (f"<b>Zweck</b><br/>{sicher(zweck)}", '["{}"]', None)
    daten = zusagen(wurzel) if daten is None else daten
    fixes = list(frank_fixes(wurzel) if fixes is None else fixes)
    folge = []
    for eintrag in daten:  # ein Frank-Fix steht vor der ersten Kaskade, deren Plan nach seinem Fix committet wurde
        folge += [("fx", f) for f in fixes if f not in [x for _, x in folge] and eintrag.get("commit")
                  and _vorher(wurzel, f["commit"], eintrag["commit"])]
        folge.append(("k", eintrag))
    folge += [("fx", f) for f in fixes if f not in [x for _, x in folge]]
    vorige = "z" if zweck else None
    for art, eintrag in folge:
        if art == "k":
            k = f"k{eintrag['n']}"
            teile = [f"<b>{sicher(eintrag['titel'])}</b>"]
            if eintrag["zusage"]:
                teile.append(sicher(eintrag["zusage"]))
            form = '["{}"]'
        else:
            k = fx(eintrag["hm"])
            teile = [f"<b>Frank-Fix {eintrag['hm']}</b>", sicher(eintrag["titel"])]
            form = '("{}")'
        if eintrag["dateien"]:
            teile.append(f"<i>geändert: {', '.join(sicher(d) for d in eintrag['dateien'])}</i>")
        knoten[k] = ("<br/>".join(teile), form, None)
        if vorige:
            kanten.append((vorige, k, "-.->"))
        vorige = k
    return knoten, kanten


def mermaid(richtung, knoten, gruppen, kanten, neu_knoten=(), neu_kanten=(), kopf="", fertig=False):
    """Der Block in Mermaid: erst die Knoten ohne Gruppe, dann je Gruppe ein subgraph, dann die Kanten (je (von, nach)
    oder (von, nach, Pfeil)); was in neu_knoten und neu_kanten steht, ist grün. kopf steht vor flowchart (etwa
    KOPF_BREIT); mit fertig gelten die Beschriftungen der Knoten ohne Gruppe, wie sie sind (Welle S63, Kit-BL-549)."""
    zeilen = ["```mermaid", *([kopf] if kopf else []), f"flowchart {richtung}"]
    for k, (beschriftung, form, gruppe) in knoten.items():
        if gruppe is None:
            zeilen.append("    " + k + form.format(beschriftung if fertig else text(beschriftung, 160)))
    for g, beschriftung in gruppen.items():
        drin = [k for k, wert in knoten.items() if wert[2] == g]
        if drin:
            zeilen.append(f'    subgraph {g}["{text(beschriftung)}"]')
            zeilen += ["        " + k + knoten[k][1].format(text(knoten[k][0])) for k in drin]
            zeilen.append("    end")
    gruen = []
    for i, kante in enumerate(kanten):
        von, nach, pfeil = (*kante, "-->")[:3]
        zeilen.append(f"    {von} {pfeil} {nach}")
        if (von, nach) in neu_kanten:
            gruen.append(str(i))
    gruene_knoten = sorted(k for k in neu_knoten if k in knoten)  # class legte einen fremden Knoten neu an
    if gruene_knoten:
        zeilen.append(f"    classDef neu {GRUEN}")
        zeilen.append(f"    class {','.join(gruene_knoten)} neu")
    if gruen:
        zeilen.append(f"    linkStyle {','.join(gruen)} stroke:#2e7d32,stroke-width:3px")
    zeilen.append("```")
    return "\n".join(zeilen)


def bestand(inhalt):
    """Die Kennungen und Kanten eines früheren Diagramms (aus seinem Text): (Kennungen, {(von, nach)})."""
    kennungen, kanten = set(), set()
    for zeile in inhalt.split("\n"):
        kante = re.match(r"^ {4}(\w+) -\.?->? (\w+)$", zeile)
        if kante:
            kanten.add((kante.group(1), kante.group(2)))
            continue
        k = re.match(r'^ {4,8}(\w+)(?:\[|\(|\{\{|>)', zeile)
        if k and not zeile.lstrip().startswith(("subgraph ", "class ", "classDef ", "linkStyle ")):
            kennungen.add(k.group(1))
    return kennungen, kanten


def pfad():
    """Der Pfad der Datei, relativ zur Wurzel, mit /."""
    return f"{kitpfade.planordner()}/{DATEI}"


def schreiben(wurzel, n=None, zusatz="", gruen=True):
    """Schreibt <Plan-Ordner>/diagramm.md neu und gibt zurück, was es dem Berater sagt: {"pfad", "erstes", "neu"} mit
    neu einer Liste von Sätzen über das, was seit dem committeten Diagramm dazukam. Ist der Aufbau wie dort, bleibt die
    committete Fassung mit ihrem Grün, und dazu kommt "gleich": True (Welle S77e, Kit-BL-581). Mit gruen=False ist
    nichts grün: So schreibt ordnen das Diagramm, nachdem nur die Pfade sich änderten (Welle S79, Kit-BL-587)."""
    wurzel = Path(wurzel)
    vorher = handabnahme._git(wurzel, "show", f"HEAD:{pfad()}")
    alt_k, alt_e = bestand(vorher)
    erstes = not vorher
    knoten, gruppen, kanten, fehler = aufbau(wurzel)
    daten = zusagen(wurzel)
    fixes = frank_fixes(wurzel)  # Welle S65 (Kit-BL-553)
    k_knoten, k_kanten = kaskaden(wurzel, daten, fixes)
    neu_k = set() if erstes else {k for k in list(knoten) + list(k_knoten) if k not in alt_k}
    neu_e = set() if erstes else {(v, n_) for v, n_, *_ in [*kanten, *k_kanten] if (v, n_) not in alt_e}
    if not gruen:
        neu_k, neu_e = set(), set()
    # Welle S77e (Kit-BL-581): Ist der Aufbau wie im committeten Diagramm, bleibt es, wie es ist, mit seinem Grün. Im
    # Feld fuhr der Berater diagramm nach dem Commit der Handabnahme noch einmal; die Datei verlor ihr Grün und lag
    # danach offen im Baum.
    if not erstes and alt_k == set(knoten) | set(k_knoten) and alt_e == {(v, n_) for v, n_, *_ in [*kanten,
                                                                                                    *k_kanten]}:
        ziel = wurzel / pfad()
        genau = subprocess.run(["git", "-C", str(wurzel), "show", f"HEAD:{pfad()}"], capture_output=True,
                               check=False).stdout  # Bytes, wie committet (_git schneidet das Zeilenende ab)
        if genau and (not ziel.is_file() or ziel.read_bytes() != genau):
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_bytes(genau)
        return {"pfad": pfad(), "erstes": False, "neu": [], "gleich": True}
    alle = {**knoten, **k_knoten}
    # Welle S63 (Kit-BL-549): je Kaskade der ganze Satz, nie gekürzt; vorher endete er mitten im Wort („in eine…“).
    ganz = {f"k{e['n']}": e["titel"] + (f": {e['zusage']}" if e["zusage"] else "") for e in daten}
    ganz.update({fx(f["hm"]): f"Frank-Fix {f['hm']}: {f['titel']}" for f in fixes})
    saetze = []
    for k in sorted(neu_k):
        if k in ganz:
            saetze.append(ganz[k])
        elif k.startswith(("f__", "q__", "s__", "p__", "c__")) and k in alle:
            saetze.append(_satz_knoten(k, alle[k], gruppen))
    for v, n_ in sorted(neu_e):
        if v in alle and n_ in alle and not n_.startswith("d__") and not v.startswith(("z", "k", "fx")):
            saetze.append(f"{text(alle[v][0], 60)} → {text(alle[n_][0], 60)}")
    stand_satz = (f"nach Kaskade {n}" if n else "auf Zuruf") + (f" {zusatz}" if zusatz else "")
    teile = [f"# Diagramm des Programms\n\nStand: {stand_satz}. Geschrieben von `werkbank.py diagramm` aus dem Code, "
             "ohne Modell (Kit-BL-536). Grün ist, was seit dem letzten committeten Diagramm dazukam. Anzeigen in "
             "VSCodium: diese Datei öffnen, dann Strg+K V (Markdown Preview Enhanced).\n",
             f"## Aufbau\n\nDie Teile des Programms unter `{kitpfade.produktivcode()}/`, wer wen aufruft, wo es "
             "startet und wo es nach außen geht: Datenbank, REST-Dienst, Browser, Dateien, Programme, Terminal; in "
             "JavaScript die Seite mit ihren Modulen und ihrem Stil, in Flutter der Bildschirm.\n"]
    if knoten:
        teile.append(mermaid("LR", knoten, gruppen, kanten, neu_k, neu_e) + "\n")
    else:
        teile.append("Noch kein Code im Produktivcode, in keiner Sprache, die das Diagramm liest: Python, Bash, "
                     "JavaScript mit Seite und Stil, Dart und Flutter (Kit-BL-538).\n")
    if fehler:
        teile.append("Nicht lesbar (Syntaxfehler), darum ohne Teile: " + ", ".join(f"`{f}`" for f in fehler) + "\n")
    teile.append("## Kaskaden\n\nWas jede Kaskade zusagte (Zeile Plan und Auftrag) und welche Dateien des Programms "
                 "sie geändert hat." + (" Kästen mit runden Ecken sind Frank-Fixes ohne Kaskade." if fixes else "")
                 + "\n")
    teile.append((mermaid("TB", k_knoten, {}, k_kanten, neu_k, neu_e, kopf=KOPF_BREIT, fertig=True) if k_knoten else
                  "Noch keine Kaskade mit Doc.") + "\n")
    teile.append("## Neu seit dem letzten Diagramm\n\n" + (
        "Das erste Diagramm; alles darin ist neu.\n" if erstes else
        "Nichts grün: Die Teile sind dieselben, nur ihre Pfade änderten sich.\n" if not gruen else
        "".join(f"- {s}\n" for s in saetze) or "Nichts; der Aufbau ist wie beim letzten Diagramm.\n"))
    ziel = wurzel / pfad()
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text("\n".join(teile), encoding="utf-8")
    return {"pfad": pfad(), "erstes": erstes, "neu": saetze}


def _satz_knoten(k, wert, gruppen):
    beschriftung = text(wert[0], 80).replace("<br/>", ": ")
    if k.startswith("f__"):
        return f"{beschriftung} in {gruppen.get(wert[2], wert[2])}"
    if k.startswith("q__"):
        return f"nach außen: {beschriftung}"
    return beschriftung


def zusammenfassung(ergebnis):
    """Der Satz über das Diagramm, für den Berater."""
    if ergebnis.get("gleich"):  # Welle S77e (Kit-BL-581)
        return (f"Diagramm: {ergebnis['pfad']} — unverändert: Der Aufbau ist wie im committeten Diagramm, und sein "
                "Grün zeigt weiter, was damals dazukam; nichts zu committen (Kit-BL-581).")
    if ergebnis["erstes"]:
        neu = "das erste Diagramm"
    elif ergebnis["neu"]:
        neu = "neu seit dem letzten: " + "; ".join(ergebnis["neu"][:8]) + (
            f" und {len(ergebnis['neu']) - 8} weitere" if len(ergebnis["neu"]) > 8 else "")
    else:
        neu = "nichts Neues seit dem letzten"
    return f"Diagramm: {ergebnis['pfad']} — eben geschrieben, {neu} (Kit-BL-536)."


def main(werte=None, wurzel=None):
    """Das Verb werkbank.py diagramm [<N>]: schreibt <Plan-Ordner>/diagramm.md (Stand nach Kaskade N, ohne N die
    höchste Kaskade mit Doc) und sagt, was neu ist. Exit 0; Exit 2 bei mehr als einem Wert oder keiner Zahl."""
    wurzel = Path(wurzel or Path.cwd())
    werte = list(werte or [])
    if len(werte) > 1 or (werte and not werte[0].isdigit()):
        print("werkbank: diagramm: Aufruf: werkbank.py diagramm [<N>]", file=sys.stderr)
        return EXIT_AUFRUF
    zu = handabnahme.geschlossene(wurzel)
    n = int(werte[0]) if werte else (max(zu) if zu else None)
    erg = schreiben(wurzel, n)
    print(zusammenfassung(erg))
    print(f"Anzeigen: codium {pfad()}, dann Strg+K V." + ("" if erg.get("gleich") else
          f" Committen: git add {pfad()} && git commit -m \"docs(plan): Diagramm{f' nach Kaskade {n}' if n else ''}\""))
    return EXIT_OK
