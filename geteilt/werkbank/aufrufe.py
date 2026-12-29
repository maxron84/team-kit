"""Was andere Dateien von einer Funktion erwarten, die es schon gibt (Skizze H, Welle S106, Kit-BL-732).

DER ANLASS (2026-12-29, zweite Kaskade einer Einkaufsliste in JavaScript mit dem echten Modell)
    Der Mensch wollte zu jeder Sache eine Menge. Der Auftrag gab hoereZu(form, feld, beiEingabe) ein Feld mehr mit, vor
    dem Rückruf. Eine Stufe ändert eine Datei: Bis zur Stufe von main.js ruft main.js die Funktion noch wie bisher, und
    nach jeder Stufe ist die Suite grün, sonst nimmt bau sie nicht ab. Das ging so nicht, und plan sah es nicht: Es
    verlangte vom alten Test einen Aufruf, der zu beiden Fassungen passt, und gab nach elf Minuten auf.

WAS GILT
    Ein neuer Wert steht hinter den alten und hat eine Vorgabe. Dann läuft jeder Aufruf weiter, den es schon gibt, und
    ein alter Test braucht oft gar keine Änderung. angleichen stellt es im Auftrag um, bevor das Modell ihn liest;
    unvertraeglich prüft es am Code einer Stufe. Für Flutter sagt dasselbe der Prüfer von Dart (Kit-BL-654). Eine
    Funktion in Bash hat keine Parameter in ihrem Kopf. In PowerShell (Welle S110, Kit-BL-387) stehen sie im Block
    param, ohne Mandatory darf ein Aufruf jeden weglassen, und groß und klein sind gleich; einen Aufruf mit einem
    Schalter, den es nicht mehr gibt, findet auch der Prüfer (PWSH04).
"""
import re
from pathlib import Path

import kitpfade
import pwshteile
import wege

SPRACHEN = ("python", "js", "php", "pwsh")
_NAME = {"php": re.compile(r"\$(\w+)"), "js": re.compile(r"^\.{0,3}\s*([A-Za-z_$][\w$]*)"),
         "python": re.compile(r"^\*{0,2}\s*([A-Za-z_]\w*)"), "pwsh": re.compile(r"\$(\w+)\s*(?:=|$)")}
_LEER = {"js": {"string": '""', "number": "0", "boolean": "false"},
         "python": {"str": '""', "int": "0", "float": "0.0", "bool": "False"},
         "php": {"string": "''", "int": "0", "float": "0.0", "bool": "false", "array": "[]"},
         "pwsh": {"string": "''", "int": "0", "long": "0", "decimal": "0", "double": "0", "bool": "$false"}}
_AUF, _ZU = "([{", ")]}"


def _klammer(text, i):
    """Der Text zwischen der Klammer ( an der Stelle i und ihrer schließenden, und deren Stelle; (None, i) ohne sie."""
    tiefe, zitat = 0, ""
    for j in range(i, len(text)):
        c = text[j]
        if zitat:
            zitat = "" if c == zitat and text[j - 1] != "\\" else zitat
        elif c in "\"'`":
            zitat = c
        elif c in _AUF:
            tiefe += 1
        elif c in _ZU:
            tiefe -= 1
            if not tiefe:
                return text[i + 1:j], j
    return None, i


def parameter(text):
    """Die Parameter aus dem Text zwischen den Klammern, an den Kommas oberster Ebene getrennt, Leerraum gekürzt."""
    raus, tiefe, zitat, stueck = [], 0, "", ""
    for c in text:
        if zitat:
            zitat = "" if c == zitat else zitat
        elif c in "\"'`":
            zitat = c
        elif c in _AUF + "<":
            tiefe += 1
        elif c in _ZU + ">":
            tiefe -= not stueck.endswith(("=", "-"))  # => und -> schließen nichts
        if c == "," and not tiefe and not zitat:
            raus.append(stueck)
            stueck = ""
        else:
            stueck += c
    return [" ".join(p.split()) for p in [*raus, stueck] if p.strip()]


def name_von(sprache, text):
    """Der Name eines Parameters, in PowerShell klein geschrieben; bei einem ohne (zerlegt, * oder /) sein ganzer Text."""
    m = _NAME[sprache.name].search(text)
    name = m.group(1) if m else text
    return name.lower() if sprache.name == "pwsh" else name


_PS_FUNKTION = re.compile(r"^[ \t]*(?:function|filter)[ \t]+(?:(?:script|global):)?([^\s({]+)\s*", re.I | re.M)
_PS_PARAM = re.compile(r"\{\s*(?:\[[\w.]+(?:\([^)]*\))?\]\s*)*param\s*(?=\()", re.I)


def _koepfe_pwsh(text):
    """koepfe in PowerShell: die Parameter aus param(…) oder aus function F(…), ohne die Kommentare dazwischen."""
    text, raus = text.replace("\r\n", "\n"), {}
    maske = pwshteile.maske_code(text)
    for m in _PS_FUNKTION.finditer(maske or ""):
        block = _PS_PARAM.match(maske, m.end())
        auf = m.end() if maske[m.end():m.end() + 1] == "(" else block.end() if block else None
        if auf is None:
            raus.setdefault(m.group(1), [])
            continue
        _, zu = _klammer(maske, auf)
        tiefe, ab, stellen_ = 0, auf + 1, []
        for i in range(auf + 1, zu):
            tiefe += (maske[i] in _AUF) - (maske[i] in _ZU)
            if maske[i] == "," and not tiefe:
                stellen_.append((ab, i))
                ab = i + 1
        ohne = lambda von, bis: " ".join(  # noqa: E731
            z[:len(k.rstrip())] if k.strip() else "" for z, k in zip(text[von:bis].split("\n"), maske[von:bis].split("\n")))
        params = [" ".join(ohne(von, bis).split()) for von, bis in [*stellen_, (ab, zu)]]
        raus.setdefault(m.group(1), [p for p in params if p])
    return raus


def koepfe(sprache, text):
    """Je Funktion oberster Ebene in text (wege.Sprache.funktion) ihre Parameter; ohne die, die keine Klammer hat."""
    if sprache.name == "pwsh":
        return _koepfe_pwsh(text)
    raus = {}
    for m in re.finditer(sprache.funktion, text, re.M):
        k = next(i for i, g in enumerate(m.groups(), 1) if g)
        auf = re.match(r"[ \t]*(?:=[ \t]*(?:async[ \t]*)?(?:function\*?[ \t]*\w*[ \t]*)?)?\(", text[m.end(k):])
        if auf and m.group(k) not in raus:
            innen, zu = _klammer(text, m.end(k) + auf.end() - 1)
            pfeil = "=" not in auf.group(0) or "function" in auf.group(0) or re.match(r"\)\s*=>", text[zu:zu + 40])
            if innen is not None and pfeil:
                raus[m.group(k)] = parameter(innen)
    return raus


_PFLICHT = re.compile(r"\bMandatory\b(?!\s*=\s*\$false)", re.I)


def _mit_vorgabe(p):
    """Ob ein Aufruf den Parameter p weglassen darf: Er hat eine Vorgabe oder sammelt den Rest (oder ist * oder /)."""
    if _PFLICHT.search(p):  # PowerShell: [Parameter(Mandatory = $true)]
        return False
    return bool(re.search(r"(?<![=!<>])=(?![=>])", p)) or p.startswith(("...", "*", "/")) or "...$" in p


def unvertraeglich(sprache, alt, neu):
    """Ob ein Aufruf nach den Parametern alt gegen neu nicht mehr geht: Ein alter Name steht an einer anderen Stelle, ein
    neuer Wert hat keine Vorgabe, oder in Python fehlt einer. Ein anderer Name an derselben Stelle zählt nicht."""
    a, n = ([name_von(sprache, p) for p in liste] for liste in (alt, neu))
    if any(name in n and n.index(name) != i for i, name in enumerate(a)):
        return True
    if sprache.name == "pwsh":  # Ein Aufruf nennt den Parameter beim Namen; ohne Mandatory darf er ihn weglassen
        vorher = {name_von(sprache, p) for p in alt if _PFLICHT.search(p)}
        return any(x not in n for x in a) or any(_PFLICHT.search(p) and name_von(sprache, p) not in vorher for p in neu)
    if len(n) < len(a) and sprache.name == "python":
        return True
    return any(not _mit_vorgabe(p) for p in neu[len(alt):]) or any(
        _mit_vorgabe(x) and not _mit_vorgabe(y) for x, y in zip(alt, neu))


def _vorgabe(sprache, p):
    """Der Parameter p mit einer Vorgabe nach seinem Typ, wenn er keine hat: menge: string wird menge: string = \"\"."""
    if _mit_vorgabe(p):
        return p
    leer = _LEER[sprache.name]
    if sprache.name == "pwsh":
        frei = re.sub(r"\[Parameter\(\s*Mandatory(?:\s*=\s*\$true)?\s*\)\]\s*", "", p, flags=re.I)
        typ = re.search(r"\[(\w+)\]\s*\$\w+$", frei)
        return f"{frei} = {leer[typ.group(1).lower()]}" if typ and typ.group(1).lower() in leer else frei
    if sprache.name == "php":
        typ = p.split("$")[0].strip(" &")
        return f"{p} = {leer[typ]}" if typ in leer else f"{'?' if typ and typ[0] != '?' and '|' not in typ else ''}{p} = null"
    typ = p.partition(":")[2].strip()
    if sprache.name == "python" and typ and typ not in leer:
        return f"{p}{'' if 'None' in typ else ' | None'} = None"
    return f"{p} = {leer.get(typ, 'None' if sprache.name == 'python' else 'null')}"


def umgestellt(sprache, alt, neu):
    """Die Parameter neu in der Folge, in der jeder alte Aufruf weitergeht: erst die alten, wie neu sie schreibt, dann
    die neuen mit einer Vorgabe. None, wenn neu einen alten nicht mehr nennt: Dann ist es kein Wert dazu."""
    name = lambda p: name_von(sprache, p)  # noqa: E731
    da = {name(p): p for p in neu}
    if any(name(p) not in da for p in alt):
        return None
    vorn = [da[name(p)] if _mit_vorgabe(da[name(p)]) or not _mit_vorgabe(p) else _vorgabe(sprache, da[name(p)])
            for p in alt]
    alte = {name(p) for p in alt}
    return vorn + [_vorgabe(sprache, p) for p in neu if name(p) not in alte]


def _quellen(wurzel, sprache):
    """Die Dateien des Produkts, die Code tragen, je Pfad relativ zur Wurzel ihr Text; in JavaScript auch die Seiten."""
    wurzel, raus = Path(wurzel), {}
    for p in sorted((wurzel / kitpfade.produktivcode()).rglob("*")):
        if p.is_file() and p.suffix in (sprache.endung, *(e for e in wege.GANZE.get(sprache.name, {}) if e == ".html")):
            raus[p.relative_to(wurzel).as_posix()] = p.read_text(encoding="utf-8", errors="replace")
    return raus


def angleichen(wurzel, sprache, text):
    """Der Auftrag, in dem jede Funktion, die es im Projekt schon gibt, neue Werte hinter den alten und mit einer Vorgabe
    trägt, und je Funktion (Name, alte Parameter, wie der Auftrag sie nannte, wie sie jetzt dastehen). Gibt es den Namen
    in mehreren Dateien mit verschiedenen Parametern, bleibt er, wie er ist."""
    if sprache.name not in SPRACHEN or sprache.name == "pwsh":  # dort steht kein F(…), und kein Wert ist Pflicht
        return text, []
    bekannt = {}
    for inhalt in _quellen(wurzel, sprache).values():
        for name, params in koepfe(sprache, inhalt).items():
            bekannt.setdefault(name, []).append(params)
    bekannt = {n: p[0] for n, p in bekannt.items() if p[0] and all(x == p[0] for x in p)}
    raus, was, ab = "", [], 0
    for m in re.finditer(r"(?<![\w$>])([A-Za-z_$][\w$]*)\(", text):
        alt = bekannt.get(m.group(1))
        if not alt or m.start() < ab:
            continue
        innen, zu = _klammer(text, m.end() - 1)
        neu = parameter(innen) if innen is not None and len(innen) < 600 and "`" not in innen else []
        if len(neu) <= len(alt) or not unvertraeglich(sprache, alt, neu):
            continue
        soll = umgestellt(sprache, alt, neu)
        if soll:
            raus += text[ab:m.end()] + ", ".join(soll)
            ab = zu
            if m.group(1) not in [w[0] for w in was]:
                was.append((m.group(1), alt, neu, soll))
    return raus + text[ab:], was


def annahme(was):
    """Was angleichen umstellte, als Annahme des Plans."""
    zeilen = "; ".join(f"{name}({', '.join(soll)})" for name, _, _, soll in was)
    return ("- Ein neuer Wert einer Funktion, die es schon gibt, steht hinter den alten und hat eine Vorgabe, damit jeder "
            f"Aufruf weiterläuft, den es schon gibt; im Auftrag stand es anders: {zeilen} (Kit-BL-732).\n")


def nutzer(wurzel, sprache, datei, name, stand=None):
    """Die Dateien des Produkts außer datei, die name rufen oder weitergeben; stand (Pfad: Text) geht dem Projekt vor."""
    return list(dict.fromkeys(d for d, _, _ in stellen(wurzel, sprache, datei, [name], stand)))


def stellen(wurzel, sprache, datei, namen, stand=None):
    """Die Zeilen anderer Dateien, die eine Funktion aus namen rufen oder weitergeben (Datei, Zeile, Text), ohne import,
    require und Kommentar; nur Namen, die es in datei schon gibt."""
    quellen = {**_quellen(wurzel, sprache), **(stand or {})}
    if sprache.name == "pwsh":
        return _stellen_pwsh(quellen, datei, namen)
    namen = [n for n in wege.funktionen(sprache, quellen.get(datei, "")) if n in namen]
    if not namen:
        return []
    muster = rf"(?:{'|'.join(map(re.escape, namen))})\b(?!\s*:)"
    frei, mit_punkt = (re.compile(vor + muster) for vor in (r"(?<![\w$>.])", r"(?<![\w$>])"))  # speicher.lade(pfad)
    ohne = re.compile(r"\s*(?:import|from|export\s*\{|require|include|use)\b|\s*(?://|#|\*|/\*)")
    raus = []
    for d, t in quellen.items():
        if d != datei and d.endswith(sprache.endung):
            ruft = mit_punkt if sprache.name == "python" or "import * as" in t else frei
            raus += [(d, nr, z.strip()) for nr, z in enumerate(t.split("\n"), 1) if ruft.search(z) and not ohne.match(z)]
    return raus


def _stellen_pwsh(quellen, datei, namen):
    """stellen in PowerShell: Ein Aufruf hat keine Klammer, groß und klein sind gleich, und Kommentare und Texte zählen
    nicht (pwshteile.maske_code)."""
    klein = {n.lower() for n in namen}
    da = [n for n in pwshteile.code_namen(quellen.get(datei, "")) if n.lower() in klein]
    if not da:
        return []
    ruft = re.compile(rf"(?<![\w$.-])(?:{'|'.join(map(re.escape, da))})(?![\w-])", re.I)
    raus = []
    for d, t in quellen.items():
        if d != datei and d.endswith(".ps1"):
            t = t.replace("\r\n", "\n")
            raus += [(d, nr, z.strip()) for nr, (z, k) in enumerate(
                zip(t.split("\n"), (pwshteile.maske_code(t) or "").split("\n")), 1) if ruft.search(k)]
    return raus


def erreicht(wurzel, sprache, datei):
    """Die Dateien des Produkts, die datei laden, auch über andere: Ihre Tests sieht bau nach der Stufe von datei auch
    (die ganze Suite, Kit-BL-697), der Plan darum ebenso. Geladen heißt: Der Text nennt den Dateinamen, in Python
    import oder from mit dem Namen des Moduls."""
    quellen, raus, offen = _quellen(wurzel, sprache), [], [datei]
    while offen:
        d = offen.pop()
        p = Path(d)
        muster = (rf"(?m)^\s*(?:from|import)\s[^\n#]*\b{re.escape(p.stem)}\b" if sprache.name == "python"
                  else rf"(?<![\w-]){re.escape(p.name)}\b")
        for pfad, text in quellen.items():
            if pfad != datei and pfad not in raus and re.search(muster, text):
                raus.append(pfad)
                offen.append(pfad)
    return raus
