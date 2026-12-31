"""Der Aufbau im Diagramm für Bash, JavaScript, PHP, PowerShell und Dart/Flutter (Skizze H, Welle S76c, Kit-BL-538).

Den Aufbau des Programms zeichnete das Diagramm (diagramm.py, Kit-BL-536) nur für Python, mit ast. In `Feld M`, dem
ersten Projekt in JavaScript, stand nach Kaskade 1 unter Aufbau nur: „Kein Python-Code im Produktivcode; den Aufbau
zeigt das Diagramm bisher nur für Python“. Der Owner am 2026-12-23: „… vor allen Dingen ausrüsten für alle
unterstützten Sprachen und Frameworks.“

Hier je Sprache dasselbe Bild wie für Python, aus dem Text, nie ausgeführt: je Datei des Produktivcodes und des
weiteren Codes eine Gruppe, darin ihre Funktionen und Klassen, die Aufrufe zwischen ihnen, wo das Programm startet und
wo es nach außen geht. Ohne Syntaxbaum gelten einfache Regeln; was sich nur zur Laufzeit zeigt, sieht es nicht.

- Bash: die Funktionen und der Startblock aus bashteile; ein Aufruf ist ein Wort an der Stelle eines Befehls, das eine
  Funktion des Projekts nennt (aus jedem Skript, source verbindet sie zur Laufzeit). Nach außen: sqlite3 und andere
  Datenbanken, curl und wget (REST-Dienst), echo, printf und read (Terminal), Umleitungen und Befehle wie cp und
  mkdir (Dateien), jeder andere Befehl (Programme).
- JavaScript: Funktionen, Klassen und Zuweisungen einer Funktion aus jsteile, die imports mit Namen, Alias und
  Namensraum; Code oberster Ebene ist der Start. Die Seite (index.html) lädt ihre Module und ihren Stil; wer das DOM
  anfasst, geht zur Seite. Nach außen: fetch und Verwandte (REST-Dienst), localStorage und Verwandte (Speicher im
  Browser).
- PHP (Welle S84a, Kit-BL-582): Funktionen und Klassen aus phpteile; ein Aufruf ist ein Name vor ( , der eine
  Funktion des Projekts nennt (in PHP sind Funktionen global, require_once verbindet sie). Eine Seite ist ein Start und
  geht zum Browser. Nach außen: PDO und seine Abfragen (MariaDB), curl (REST-Dienst), Dateifunktionen (Dateien).
- PowerShell (Welle S110, Kit-BL-387): Funktionen und Klassen aus pwshteile; ein Aufruf ist der Name einer Funktion
  des Projekts (. "$PSScriptRoot/…" verbindet sie zur Laufzeit), groß und klein gleich. Ein Programm ist ein Start.
  Nach außen: Read-Host, Write-Host und Write-Output (Terminal), Get-Content, Set-Content und Verwandte (Dateien),
  Invoke-RestMethod und Invoke-WebRequest (REST-Dienst), Start-Process (Programme).
- Dart und Flutter: Klassen, Mixins und Funktionen oberster Ebene, main ist der Start. Nach außen: print, stdin und
  stdout (Terminal), File und Directory (Dateien), Process (Programme), HttpClient und das Paket http (REST-Dienst),
  HttpServer (Browser über HTTP), sqflite und sqlite3 (Datenbank), SharedPreferences (Speicher auf dem Gerät);
  runApp und jedes Widget zeichnen den Bildschirm.

aufbau(wurzel) liefert wie diagramm._aufbau_python (knoten, gruppen, kanten, fehler); die Quellen nach außen kommen
als Kennung q__<art> in den Kanten, ihre Knoten legt diagramm an (QUELLEN).
"""
import os
import re
from html.parser import HTMLParser
from pathlib import Path

import bashteile
import dartteile
import jsteile
import kitpfade
import phpteile
import pwshteile

# Ordner, die nie Code des Programms sind (Pakete, Bau, Caches).
FREMD = frozenset({"node_modules", "team", ".git", ".dart_tool", "build", "__pycache__", ".venv", "venv"})


def kennung(*teile):
    """Wie diagramm.kennung (hier ohne den Import, diagramm importiert dieses Modul)."""
    roh = "__".join(teile).translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue",
                                                    "ß": "ss"}))
    return re.sub(r"[^A-Za-z0-9_]", "_", roh)


def _ist_test(name):
    return (name.startswith("test_") or name.endswith(("_test.py", "_test.dart", "_test.sh", ".test.js", ".spec.js",
                                                        "_test.js")) or name in ("jsbruecke.py", "jsbruecke.mjs",
                                                                                 "browserblick.py", "browserblick.mjs",
                                                                                 "phpbruecke.py", "phpbruecke.php",
                                                                                 *pwshteile.BRUECKE,
                                                                                 *dartteile.BRUECKE))


def dateien(wurzel, endungen, extra=()):
    """Die Dateien mit diesen Endungen unter dem Produktivcode, dem weiteren Code und extra, ohne Tests und fremde
    Ordner: [(Pfad relativ zur Wurzel mit /, Modul)], das Modul der Pfad ab dem Produktivcode, sonst ab der Wurzel.
    Ein Verweis in extra zählt nicht (Welle S92, Kit-BL-396): In einem Flutter-Projekt zeigt lib auf src, sonst stünde
    jede Datei zweimal im Bild."""
    wurzel = Path(wurzel)
    basis = wurzel / kitpfade.produktivcode()
    test = wurzel / kitpfade.testordner()
    kandidaten = []
    for eintrag in (kitpfade.produktivcode(), *kitpfade.weiterer_code(),
                    *(e for e in extra if not (wurzel / e).is_symlink())):
        pfad = wurzel / eintrag
        if pfad.is_dir():
            kandidaten += sorted(p for p in pfad.rglob("*") if p.is_file() and p.name.endswith(endungen))
        elif pfad.is_file() and pfad.name.endswith(endungen):
            kandidaten.append(pfad)
    gefunden, gesehen = [], set()
    for pfad in kandidaten:
        teile = pfad.relative_to(wurzel).parts
        if (pfad in gesehen or _ist_test(pfad.name) or FREMD.intersection(teile)
                or any(t.startswith(".") for t in teile[:-1]) or pfad.is_relative_to(test)):
            continue
        gesehen.add(pfad)
        modul = (pfad.relative_to(basis) if pfad.is_relative_to(basis) else pfad.relative_to(wurzel)).as_posix()
        gefunden.append((pfad.relative_to(wurzel).as_posix(), modul))
    return gefunden


def _lesen(wurzel, pfad):
    return (Path(wurzel) / pfad).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")


# --- Bash -----------------------------------------------------------------------------------------------------------

_HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
SCHLUESSEL = frozenset({"if", "then", "else", "elif", "fi", "while", "until", "do", "done", "for", "in", "case", "esac",
                        "select", "function", "time", "coproc"})
# nach diesen Wörtern kommt wieder ein Befehl
DANACH_BEFEHL = frozenset({"if", "then", "else", "elif", "while", "until", "do", "time", "!"})
EINGEBAUT = frozenset({"local", "return", "export", "declare", "typeset", "readonly", "set", "unset", "shift", "exit",
                       "source", "test", "true", "false", "cd", "pushd", "popd", "eval", "exec", "trap", "wait",
                       "let", "getopts", "type", "command", "hash", "alias", "unalias", "builtin", "caller", "shopt",
                       "mapfile", "readarray", "break", "continue", "umask", "ulimit", "kill", "jobs", "bg", "fg",
                       "disown", "suspend", "logout", "enable", "help", "times", "dirs", "complete", "compgen"})
BASH_QUELLEN = {"sqlite3": "db", "mysql": "db", "psql": "db", "mariadb": "db", "redis-cli": "db",
                "curl": "rest", "wget": "rest", "http": "rest",
                "echo": "terminal", "printf": "terminal", "read": "terminal", "dialog": "terminal",
                "whiptail": "terminal", "clear": "terminal", "tput": "terminal",
                "cp": "dateien", "mv": "dateien", "rm": "dateien", "mkdir": "dateien", "rmdir": "dateien",
                "touch": "dateien", "tee": "dateien", "ln": "dateien", "chmod": "dateien", "install": "dateien"}
_UMLEITUNG = re.compile(r"(?<![<>&\w$])(?:[0-9]?>>?|<(?![<(]))(?!&|\(|[ \t]*/dev/(?:null|stderr|stdout|tty)\b)")
_BASH_WORT = re.compile(r"\$\{[^}\n]*\}|\$[A-Za-z_]\w*|\$[0-9@?#*!$-]|[A-Za-z_][\w:.-]*|\$\(|&&|\|\||;;|"
                        r"\[\[|\]\]|\(\(|\)\)|[\[\]]|[;&|(){}`\n!]")
# wie ein Befehl, aber eingebaut: der Test [ … ], [[ … ]] und die Rechnung (( … ))
TESTS = frozenset({"[", "[[", "(("})


def bash_maske(text):
    """Der Text eines Skripts mit Leerzeichen statt Kommentaren, Zeichenketten in '…', dem Text in "…" (ein $( … )
    darin bleibt) und den Zeilen eines heredoc; die Zeilenenden bleiben."""
    raus, i, n = list(text), 0, len(text)
    zustand, tiefe = [], 0  # zustand: Stapel aus '"' (in "…") und '$' (in $( … ) in "…")
    heredocs = []
    while i < n:
        c = text[i]
        oben = zustand[-1] if zustand else None
        if oben == '"':
            if c == "\\" and i + 1 < n:
                raus[i] = " "
                if text[i + 1] != "\n":
                    raus[i + 1] = " "
                i += 2
                continue
            if c == '"':
                zustand.pop()
            elif text.startswith("$(", i):
                zustand.append("$")
                i += 2
                continue
            elif c != "\n":
                raus[i] = " "
            i += 1
            continue
        if c == "\\" and i + 1 < n:
            i += 2
            continue
        if c == "'":
            ende = text.find("'", i + 1)
            ende = n - 1 if ende < 0 else ende
            for k in range(i + 1, ende):
                if text[k] != "\n":
                    raus[k] = " "
            i = ende + 1
            continue
        if c == '"':
            zustand.append('"')
            i += 1
            continue
        if oben == "$":
            if c == "(":
                tiefe += 1
            elif c == ")":
                if tiefe:
                    tiefe -= 1
                else:
                    zustand.pop()
        if c == "#" and (i == 0 or text[i - 1] in " \t\n;&|("):
            ende = text.find("\n", i)
            ende = n if ende < 0 else ende
            for k in range(i, ende):
                raus[k] = " "
            i = ende
            continue
        m = _HEREDOC.match(text, i) if c == "<" else None
        if m:
            heredocs.append((m.group(2), text[i + 2:i + 3] == "-"))
            i = m.end()
            continue
        if c == "\n" and heredocs:
            i += 1
            while heredocs and i < n:
                ende = text.find("\n", i)
                ende = n if ende < 0 else ende
                zeile = text[i:ende]
                fertig = (zeile.lstrip("\t") if heredocs[0][1] else zeile) == heredocs[0][0]
                if not fertig:
                    for k in range(i, ende):
                        raus[k] = " "
                else:
                    heredocs.pop(0)
                i = ende + 1
            continue
        i += 1
    return "".join(raus)


def bash_befehle(maske):
    """Die Wörter an der Stelle eines Befehls, in ihrer Folge (ohne Schlüsselwörter und Zuweisungen davor)."""
    befehle, erwartet, vorher = [], True, ""
    for m in _BASH_WORT.finditer(maske):
        wort = m.group(0)
        if wort.startswith("$") and wort != "$(" or wort in ("]]", "]", "))"):
            if wort.startswith("$") and erwartet:
                erwartet, vorher = False, wort  # ein Befehl aus einer Variablen, etwa "$APT" install
            continue
        if wort in TESTS:
            if erwartet:
                erwartet, vorher = False, wort
            continue
        if wort in ("$(", "&&", "||", ";;", ";", "&", "|", "(", "{", "`", "\n", "}"):
            erwartet, vorher = wort != "}", wort
            continue
        if wort == ")":
            erwartet, vorher = True, wort
            continue
        if wort == "!":
            continue
        if maske[m.end():m.end() + 1] == "=" or maske[m.end():m.end() + 2] == "+=":
            continue  # NAME=… vor dem Befehl
        if not erwartet:
            continue
        if wort in SCHLUESSEL:
            erwartet = wort in DANACH_BEFEHL
            vorher = wort
            continue
        rest = maske[m.end():]
        if vorher not in ("$(", "(", "`") and re.match(r"[ \t]*\)", rest) and not re.match(r"[ \t]*\)[ \t]*\{", rest):
            erwartet = True  # ein Muster im case: wort)
            continue
        befehle.append(wort)
        erwartet, vorher = False, wort
    return befehle


def aufbau_bash(wurzel):
    """Der Aufbau der Skripte in Bash (siehe oben): (knoten, gruppen, kanten als Menge, fehler)."""
    gelesen, fehler = [], []
    for pfad, modul in dateien(wurzel, (".sh", ".bash")):
        try:
            gelesen.append((pfad, modul, bashteile.teile(_lesen(wurzel, pfad))))
        except (bashteile.TeilFalsch, OSError):
            fehler.append(pfad)
    funktionen = {}  # Name -> [Modul]
    for _, modul, teile in gelesen:
        for t in teile:
            if t.art == "funktion":
                funktionen.setdefault(t.name, []).append(modul)
    knoten, gruppen, kanten = {}, {}, set()
    for pfad, modul, teile in gelesen:
        gruppen[kennung("m", modul)] = pfad
        for t in teile:
            if t.art == "funktion":
                von = kennung("f", modul, t.name)
                knoten[von] = (t.name, '["{}"]', kennung("m", modul))
            elif t.art == "start":
                von = kennung("s", modul)
                knoten[von] = (f"Start: {pfad}", '(["{}"])', None)
            else:
                continue
            maske = bash_maske("\n".join(t.zeilen))
            for wort in bash_befehle(maske):
                if wort in funktionen:
                    ziel = modul if modul in funktionen[wort] else funktionen[wort][0]
                    nach = kennung("f", ziel, wort)
                elif wort in BASH_QUELLEN:
                    nach = kennung("q", BASH_QUELLEN[wort])
                elif wort in EINGEBAUT or wort in SCHLUESSEL or wort == ".":
                    continue
                else:
                    nach = kennung("q", "programme")
                if nach != von:
                    kanten.add((von, nach))
            if _UMLEITUNG.search(maske):
                kanten.add((von, kennung("q", "dateien")))
    return knoten, gruppen, kanten, fehler


# --- JavaScript -----------------------------------------------------------------------------------------------------

_IMPORT_VON = re.compile(r"""\bimport\s+(?P<was>[^'"]*?)\s*from\s*(?P<q>["'])(?P<von>[^"']+)(?P=q)""", re.S)
_EINE_FUNKTION = re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+[A-Za-z_$][\w$]*\s*=\s*(?:async\s+)?"
                            r"(?:function\b|\([^()]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>)")
_RUF = re.compile(r"(?<![\w$.])(?:new\s+)?([A-Za-z_$][\w$]*)\s*\(")
_NEU = re.compile(r"(?<![\w$.])new\s+([A-Za-z_$][\w$]*)")
_RUF_RAUM = re.compile(r"(?<![\w$.])([A-Za-z_$][\w$]*)\s*\.\s*([A-Za-z_$][\w$]*)\s*\(")
_DOM = re.compile(r"(?<![\w$.])(?:document|window)\b|\.\s*(?:addEventListener|removeEventListener|appendChild|append|"
                  r"prepend|replaceChildren|replaceWith|querySelector|querySelectorAll|getElementById|"
                  r"getElementsByClassName|createElement|createTextNode|setAttribute|removeAttribute|dispatchEvent|"
                  r"classList|textContent|innerText|innerHTML|dataset)\b")
JS_QUELLEN = ((re.compile(r"(?<![\w$.])fetch\s*\(|\bnew\s+(?:XMLHttpRequest|WebSocket|EventSource)\b"), "rest"),
              (re.compile(r"(?<![\w$.])(?:localStorage|sessionStorage|indexedDB)\b"), "speicher"))


class _SeitenLeser(HTMLParser):
    """Die Module (script mit src) und Stile (link rel=stylesheet) einer Seite, in ihrer Folge."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.module, self.stile = [], []

    def handle_starttag(self, tag, attrs):
        werte = {k.lower(): (v or "") for k, v in attrs}
        if tag == "script" and werte.get("src"):
            self.module.append(werte["src"])
        elif tag == "link" and "stylesheet" in werte.get("rel", "").lower().split() and werte.get("href"):
            self.stile.append(werte["href"])


def _relativ(von_pfad, ziel):
    """Der Pfad eines Ziels (./x.js, ../y.css, x.js) ab der Datei von_pfad, relativ zur Wurzel mit /; None für ein
    Paket oder eine Adresse."""
    if re.match(r"^[a-z][a-z0-9+.-]*:", ziel) or ziel.startswith("//"):
        return None
    ziel = ziel.split("?", 1)[0].split("#", 1)[0]
    if not ziel.startswith((".", "/")) and "/" not in ziel and not ziel.endswith((".js", ".mjs", ".css")):
        return None  # ein Paket, etwa import x from "lodash"
    basis = "" if ziel.startswith("/") else os.path.dirname(von_pfad)
    return os.path.normpath(os.path.join(basis, ziel.lstrip("/"))).replace(os.sep, "/")


def _js_importe(text, pfad):
    """Aus den imports eines Moduls: {Name: (Pfad, Export)} und {Namensraum: Pfad}, die Pfade ab der Wurzel."""
    namen, raeume = {}, {}
    for m in _IMPORT_VON.finditer(text):
        von = _relativ(pfad, m.group("von"))
        if von is None:
            continue
        was = m.group("was").strip()
        raum = re.search(r"\*\s*as\s+([A-Za-z_$][\w$]*)", was)
        if raum:
            raeume[raum.group(1)] = von
        klammer = re.search(r"\{([^}]*)\}", was)
        for eintrag in (klammer.group(1).split(",") if klammer else []):
            teile = eintrag.split()
            if len(teile) == 3 and teile[1] == "as":
                namen[teile[2]] = (von, teile[0])
            elif len(teile) == 1:
                namen[teile[0]] = (von, teile[0])
        standard = re.match(r"([A-Za-z_$][\w$]*)\s*(?:,|$)", was)
        if standard:
            namen[standard.group(1)] = (von, "default")
    return namen, raeume


def aufbau_js(wurzel):
    """Der Aufbau in JavaScript mit Seite und Stil (siehe oben): (knoten, gruppen, kanten als Menge, fehler)."""
    wurzel = Path(wurzel)
    gelesen, fehler = [], []
    for pfad, modul in dateien(wurzel, (".js", ".mjs")):
        try:
            text = _lesen(wurzel, pfad)
            gelesen.append((pfad, modul, text, jsteile.teile(text), jsteile._lex(text)[0]))
        except (jsteile.TeilFalsch, OSError, RecursionError):
            fehler.append(pfad)
    seiten, stile = [], []
    for pfad, modul in dateien(wurzel, (".html", ".htm")):
        leser = _SeitenLeser()
        try:
            leser.feed(_lesen(wurzel, pfad))
        except OSError:
            fehler.append(pfad)
            continue
        seiten.append((pfad, modul, leser))
    stile = dateien(wurzel, (".css",))
    module_von = {pfad: modul for pfad, modul, *_ in gelesen}
    stuecke_je = {}  # Pfad -> [(Teil, sein Text in der Maske)]
    for pfad, _, _, teile, maske in gelesen:
        zeilen_maske, zeile, paare = maske.split("\n"), 0, []
        for t in teile:
            paare.append((t, "\n".join(zeilen_maske[zeile:zeile + len(t.zeilen)])))
            zeile += len(t.zeilen)
        stuecke_je[pfad] = paare
    namen_je = {}  # Pfad -> {Name: Kennung}
    exporte_standard = {}  # Pfad -> Kennung des export default
    for pfad, modul, *_ in gelesen:
        eigene = {}
        for t, stueck in stuecke_je[pfad]:
            if t.art in ("funktion", "klasse") or (t.art == "zuweisung" and _EINE_FUNKTION.match(stueck)):
                eigene[t.name] = kennung("f", modul, t.name)
                if re.match(r"\s*export\s+default\b", stueck):
                    exporte_standard[pfad] = eigene[t.name]
        namen_je[pfad] = eigene
    seite_kennung = kennung("p", seiten[0][1]) if len(seiten) == 1 else None
    knoten, gruppen, kanten = {}, {}, set()
    for pfad, modul, text, _, _ in gelesen:
        gruppen[kennung("m", modul)] = pfad
        namen, raeume = _js_importe(text, pfad)
        eigene = namen_je[pfad]

        def ziel(name, eigene=eigene, namen=namen):
            if name in eigene:
                return eigene[name]
            if name in namen:
                von, export = namen[name]
                if export == "default":
                    return exporte_standard.get(von)
                return namen_je.get(von, {}).get(export)
            return None

        start = kennung("s", modul)
        for t, stueck in stuecke_je[pfad]:
            if t.name in eigene and t.art in ("funktion", "klasse", "zuweisung"):
                von = eigene[t.name]
                art = " (Klasse)" if t.art == "klasse" else ""
                knoten[von] = (t.name + art, '["{}"]', kennung("m", modul))
            elif t.art in ("anweisung", "zuweisung") and stueck.strip():
                von = start
            else:
                continue
            treffer = set()
            for m in _RUF.finditer(stueck):
                treffer.add(ziel(m.group(1)))
            for m in _NEU.finditer(stueck):
                treffer.add(ziel(m.group(1)))
            for m in _RUF_RAUM.finditer(stueck):
                if m.group(1) in raeume:
                    treffer.add(namen_je.get(raeume[m.group(1)], {}).get(m.group(2)))
            if _DOM.search(stueck):
                treffer.add(seite_kennung or kennung("q", "dom"))
            for muster, quelle in JS_QUELLEN:
                if muster.search(stueck):
                    treffer.add(kennung("q", quelle))
            treffer.discard(None)
            treffer.discard(von)
            if von == start and not treffer:
                continue
            if von == start:
                knoten[start] = (f"Start: {pfad}", '(["{}"])', None)
            kanten.update((von, nach) for nach in treffer)
    stil_kennung = {pfad: kennung("c", modul) for pfad, modul in stile}
    for pfad, modul in stile:
        knoten[kennung("c", modul)] = (f"Stil: {pfad}", '[["{}"]]', None)
    for pfad, modul, leser in seiten:
        p = kennung("p", modul)
        knoten[p] = (f"Seite: {pfad}", '[/"{}"/]', None)
        for src in leser.module:
            ziel_pfad = _relativ(pfad, src)
            if ziel_pfad in module_von:
                s = kennung("s", module_von[ziel_pfad])
                knoten.setdefault(s, (f"Start: {ziel_pfad}", '(["{}"])', None))
                kanten.add((p, s))
        for href in leser.stile:
            ziel_pfad = _relativ(pfad, href)
            if ziel_pfad in stil_kennung:
                kanten.add((p, stil_kennung[ziel_pfad]))
    return knoten, gruppen, kanten, fehler


# --- Dart und Flutter -----------------------------------------------------------------------------------------------

_DART_IMPORT = re.compile(r"""^\s*import\s+(['"])(?P<von>[^'"]+)\1(?:\s+(?:deferred\s+)?as\s+(?P<als>\w+))?""")
_DART_KLASSE = re.compile(r"^\s*(?:@\w+(?:\([^)]*\))?\s*)*(?:(?:abstract|sealed|base|final|interface)\s+)*"
                          r"(class|mixin)\s+([A-Za-z_]\w*)")
_DART_FUNKTION = re.compile(r"^\s*(?:@\w+(?:\([^)]*\))?\s*)*(?:external\s+)?(?:[A-Za-z_][\w<>?,\[\] ]*?\s+)?"
                            r"([A-Za-z_]\w*)\s*(?:<[^<>()]*>)?\s*\(")
_DART_RUF = re.compile(r"(?<![\w.$])([A-Za-z_]\w*)\s*(?:<[^<>()]*>)?\s*\(")
DART_KEIN_NAME = frozenset({"if", "for", "while", "switch", "catch", "return", "assert", "new", "const", "await",
                            "super", "this", "throw", "void", "import", "export", "part", "library", "typedef"})
_WIDGET = re.compile(r"\bextends\s+(?:StatelessWidget|StatefulWidget|State\s*<|ConsumerWidget|HookWidget)")
DART_QUELLEN = ((re.compile(r"(?<![\w.$])print\s*\(|(?<![\w.$])(?:stdin|stdout|stderr)\s*\."), "terminal"),
                (re.compile(r"(?<![\w.$])(?:File|Directory|Link)\s*\(|\.\s*(?:readAsString|readAsStringSync|"
                            r"writeAsString|writeAsStringSync|readAsLines|readAsBytes|writeAsBytes|openWrite)\s*\(|"
                            r"(?<![\w.$])(?:getApplicationDocumentsDirectory|getTemporaryDirectory|"
                            r"getApplicationSupportDirectory)\s*\("), "dateien"),
                (re.compile(r"(?<![\w.$])Process\s*\.\s*(?:run|runSync|start)\s*\("), "programme"),
                (re.compile(r"(?<![\w.$])HttpClient\s*\("), "rest"),
                (re.compile(r"(?<![\w.$])HttpServer\s*\."), "http"),
                (re.compile(r"(?<![\w.$])(?:openDatabase|databaseFactory\w*)\s*\(|(?<![\w.$])sqlite3\s*\."), "db"),
                (re.compile(r"(?<![\w.$])SharedPreferences(?:Async|WithCache)?\b"), "geraet"),
                (re.compile(r"(?<![\w.$])runApp\s*\("), "bildschirm"))


def c_maske(text):
    """Der Text mit Leerzeichen statt Kommentaren (//, /* */, auch verschachtelt) und Zeichenketten ('…', "…",
    '''…''', \"\"\"…\"\"\", roh mit r davor), samt dem, was in ${…} steht; die Zeilenenden bleiben."""
    raus, i, n = list(text), 0, len(text)

    def leeren(von, bis):
        for k in range(von, min(bis, n)):
            if text[k] != "\n":
                raus[k] = " "

    while i < n:
        if text.startswith("//", i):
            ende = text.find("\n", i)
            ende = n if ende < 0 else ende
            leeren(i, ende)
            i = ende
        elif text.startswith("/*", i):
            tiefe, k = 1, i + 2
            while k < n and tiefe:
                if text.startswith("/*", k):
                    tiefe, k = tiefe + 1, k + 2
                elif text.startswith("*/", k):
                    tiefe, k = tiefe - 1, k + 2
                else:
                    k += 1
            leeren(i, k)
            i = k
        elif text[i] in "'\"":
            roh = i > 0 and text[i - 1] == "r" and (i < 2 or not (text[i - 2].isalnum() or text[i - 2] == "_"))
            drei = text[i:i + 3] if text[i:i + 3] in ("'''", '"""') else ""
            zeichen = drei or text[i]
            k = i + len(zeichen)
            while k < n and not text.startswith(zeichen, k):
                if text[k] == "\\" and not roh:
                    k += 2
                    continue
                if text[k] == "\n" and not drei:
                    break
                k += 1
            ende = min(n, k + len(zeichen))
            leeren(i + len(zeichen), k)
            i = ende
        else:
            i += 1
    return "".join(raus)


def _dart_stuecke(maske):
    """Die Stücke oberster Ebene als (Anfang, Ende): bis zu einem ; oder bis zur } auf Tiefe 0; ValueError, wenn eine
    Klammer nicht schließt."""
    stuecke, tiefe, anfang = [], 0, 0
    for i, c in enumerate(maske):
        if c in "{([":
            tiefe += 1
        elif c in "})]":
            tiefe -= 1
            if tiefe < 0:
                raise ValueError("eine Klammer schließt nichts")
            if tiefe == 0 and c == "}":
                rest = maske[i + 1:i + 40].lstrip()
                if not rest.startswith((";", ")", ",", ".")):
                    stuecke.append((anfang, i + 1))
                    anfang = i + 1
        elif c == ";" and tiefe == 0:
            stuecke.append((anfang, i + 1))
            anfang = i + 1
    if tiefe:
        raise ValueError("eine Klammer schließt nicht")
    if maske[anfang:].strip():
        stuecke.append((anfang, len(maske)))
    return stuecke


def aufbau_dart(wurzel):
    """Der Aufbau in Dart und Flutter (siehe oben): (knoten, gruppen, kanten als Menge, fehler)."""
    gelesen, fehler = [], []
    for pfad, modul in dateien(wurzel, (".dart",), extra=("lib", "bin")):
        try:
            text = _lesen(wurzel, pfad)
            maske = c_maske(text)
            gelesen.append((pfad, modul, text, maske, _dart_stuecke(maske)))
        except (OSError, ValueError):
            fehler.append(pfad)
    namen = {}  # Name -> [Kennung]
    erklaert = []  # (pfad, modul, art, name, anfang, ende)
    for pfad, modul, _, maske, stuecke in gelesen:
        for anfang, ende in stuecke:
            stueck = maske[anfang:ende]
            k = _DART_KLASSE.match(stueck)
            if k:
                erklaert.append((pfad, modul, k.group(1), k.group(2), anfang, ende))
                namen.setdefault(k.group(2), []).append(kennung("f", modul, k.group(2)))
                continue
            kopf = stueck.split("{", 1)[0].split("=>", 1)[0]
            f = _DART_FUNKTION.match(kopf)
            if f and f.group(1) not in DART_KEIN_NAME and ("{" in stueck or "=>" in stueck):
                erklaert.append((pfad, modul, "funktion", f.group(1), anfang, ende))
                if f.group(1) != "main":
                    namen.setdefault(f.group(1), []).append(kennung("f", modul, f.group(1)))
    knoten, gruppen, kanten = {}, {}, set()
    for pfad, modul, *_ in gelesen:
        gruppen[kennung("m", modul)] = pfad
    masken = {pfad: maske for pfad, _, _, maske, _ in gelesen}
    texte = {pfad: text for pfad, _, text, _, _ in gelesen}
    for pfad, modul, art, name, anfang, ende in erklaert:
        if art == "funktion" and name == "main":
            von = kennung("s", modul)
            knoten[von] = (f"Start: {pfad}", '(["{}"])', None)
        else:
            von = kennung("f", modul, name)
            knoten[von] = (name + (" (Klasse)" if art == "class" else " (Mixin)" if art == "mixin" else ""), '["{}"]',
                           kennung("m", modul))
        stueck = masken[pfad][anfang:ende]
        eigen = kennung("f", modul, name)
        for m in _DART_RUF.finditer(stueck):
            ziele = namen.get(m.group(1), [])
            nach = next((z for z in ziele if z.startswith(kennung("f", modul) + "__")), ziele[0] if ziele else None)
            if nach and nach not in (von, eigen):
                kanten.add((von, nach))
        for muster, quelle in DART_QUELLEN:
            if muster.search(stueck):
                kanten.add((von, kennung("q", quelle)))
        if art == "class" and _WIDGET.search(stueck.split("{", 1)[0]):
            kanten.add((von, kennung("q", "bildschirm")))
        for zeile in texte[pfad].split("\n"):
            imp = _DART_IMPORT.match(zeile)
            if imp and imp.group("als") and imp.group("von").startswith("package:http/"):
                if re.search(rf"(?<![\w.$]){imp.group('als')}\s*\.\s*(?:get|post|put|patch|delete|head|read|Client)"
                             r"\s*\(", stueck):
                    kanten.add((von, kennung("q", "rest")))
    return knoten, gruppen, kanten, fehler


# --- PHP (Welle S84a, Kit-BL-582) ------------------------------------------------------------------------------------

PHP_QUELLEN = ((re.compile(r"\bnew\s+\\?PDO\s*\(|->\s*(?:prepare|query|exec|beginTransaction)\s*\("), "mariadb"),
               (re.compile(r"(?<![\w$>:\\])curl_(?:init|exec)\s*\("), "rest"),
               (re.compile(r"(?<![\w$>:\\])(?:fopen|file_put_contents|file_get_contents|unlink|mkdir|rename)\s*\("),
                "dateien"))
_PHP_RUF = re.compile(r"(?<![\w$>:\\])(?:new\s+)?([A-Za-z_]\w*)\s*\(")


def aufbau_php(wurzel):
    """Der Aufbau in PHP (siehe oben): (knoten, gruppen, kanten als Menge, fehler)."""
    wurzel = Path(wurzel)
    gelesen, fehler = [], []
    for pfad, modul in dateien(wurzel, (".php",)):
        try:
            text = _lesen(wurzel, pfad)
            gelesen.append((pfad, modul, text, phpteile.teile(text), phpteile.maske(text)))
        except (phpteile.TeilFalsch, OSError):
            fehler.append(pfad)
    alle = {}  # Name klein (Funktionen in PHP kennen keine Groß- und Kleinschreibung) -> Kennung
    for _, modul, _, teile, _ in gelesen:
        for t in teile:
            if t.art in ("funktion", "klasse"):
                alle[t.name.lower()] = kennung("f", modul, t.name)
    knoten, gruppen, kanten = {}, {}, set()
    for pfad, modul, _, teile, maske in gelesen:
        gruppen[kennung("m", modul)] = pfad
        seite = any(t.art in ("html", "anweisung") for t in teile)
        start, zeilen_maske, zeile = kennung("s", modul), maske.split("\n"), 0
        for t in teile:
            stueck = "\n".join(zeilen_maske[zeile:zeile + len(t.zeilen)])
            zeile += len(t.zeilen)
            if t.art in ("funktion", "klasse"):
                von = alle[t.name.lower()]
                knoten[von] = (t.name + (" (Klasse)" if t.art == "klasse" else ""), '["{}"]', kennung("m", modul))
            elif t.art in ("anweisung", "html") and stueck.strip():
                von = start
            else:
                continue
            treffer = {alle.get(m.group(1).lower()) for m in _PHP_RUF.finditer(stueck)}
            treffer |= {kennung("q", quelle) for muster, quelle in PHP_QUELLEN if muster.search(stueck)}
            treffer.discard(None)
            treffer.discard(von)
            if von == start:
                knoten[start] = (f"Seite: {pfad}" if seite else f"Start: {pfad}", '(["{}"])', None)
                if seite:
                    treffer.add(kennung("q", "http"))
            kanten.update((von, nach) for nach in treffer)
    return knoten, gruppen, kanten, fehler


# --- PowerShell (Welle S110, Kit-BL-387) -----------------------------------------------------------------------------

PWSH_QUELLEN = (
    (re.compile(r"(?<![\w$.-])(?:Read-Host|Write-Host|Write-Output|Out-Host)(?![\w-])|\[(?:System\.)?Console\]::", re.I),
     "terminal"),
    (re.compile(r"(?<![\w$.-])(?:(?:Get|Set|Add|Clear)-Content|Out-File|Test-Path|(?:Import|Export)-(?:Csv|Clixml)|"
                r"(?:New|Copy|Move|Remove|Rename)-Item|Get-ChildItem)(?![\w-])|"
                r"\[(?:System\.)?IO\.(?:File|Directory|StreamWriter|StreamReader)\]::", re.I), "dateien"),
    (re.compile(r"(?<![\w$.-])Invoke-(?:RestMethod|WebRequest)(?![\w-])", re.I), "rest"),
    (re.compile(r"(?<![\w$.-])Start-Process(?![\w-])", re.I), "programme"))
_PWSH_RUF = re.compile(r"(?<![\w$.-])(?:\[\s*)?([A-Za-zÄÖÜäöüß_][\wÄÖÜäöüß]*(?:-[\wÄÖÜäöüß]+)*)")


def aufbau_pwsh(wurzel):
    """Der Aufbau in PowerShell (siehe oben): (knoten, gruppen, kanten als Menge, fehler)."""
    wurzel = Path(wurzel)
    gelesen, fehler = [], []
    for pfad, modul in dateien(wurzel, (".ps1",)):
        try:
            text = _lesen(wurzel, pfad)
            gelesen.append((pfad, modul, pwshteile.teile(text), pwshteile.maske(text)))
        except (pwshteile.TeilFalsch, OSError):
            fehler.append(pfad)
    alle = {t.name.lower(): kennung("f", modul, t.name) for _, modul, teile, _ in gelesen for t in teile
            if t.art in ("funktion", "klasse")}
    knoten, gruppen, kanten = {}, {}, set()
    for pfad, modul, teile, maske in gelesen:
        gruppen[kennung("m", modul)] = pfad
        zeilen_maske, zeile = maske.split("\n"), 0
        for t in teile:
            stueck = "\n".join(zeilen_maske[zeile:zeile + len(t.zeilen)])
            zeile += len(t.zeilen)
            if t.art in ("funktion", "klasse"):
                von = alle[t.name.lower()]
                knoten[von] = (t.name + (" (Klasse)" if t.art == "klasse" else ""), '["{}"]', kennung("m", modul))
            elif t.art in ("start", "anweisung") and stueck.strip():
                von = kennung("s", modul)
                knoten[von] = (f"Start: {pfad}", '(["{}"])', None)
            else:
                continue
            treffer = {alle.get(m.group(1).lower()) for m in _PWSH_RUF.finditer(stueck)}
            treffer |= {kennung("q", quelle) for muster, quelle in PWSH_QUELLEN if muster.search(stueck)}
            kanten.update((von, nach) for nach in treffer - {None, von})
    return knoten, gruppen, kanten, fehler


# --- alle Sprachen --------------------------------------------------------------------------------------------------

def aufbau(wurzel):
    """Der Aufbau aus Bash, JavaScript (mit Seite und Stil), PHP (Welle S84a), PowerShell (Welle S110) und Dart/Flutter
    zusammen: (knoten, gruppen, kanten als Menge, fehler)."""
    knoten, gruppen, kanten, fehler = {}, {}, set(), []
    for teil in (aufbau_bash, aufbau_js, aufbau_php, aufbau_pwsh, aufbau_dart):
        k, g, e, f = teil(wurzel)
        knoten.update(k)
        gruppen.update(g)
        kanten |= e
        fehler += f
    return knoten, gruppen, kanten, fehler
