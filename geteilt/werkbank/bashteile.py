"""Die Teile eines Bash-Skripts (Skizze H, Welle S8b1, BL-385): was in Python die Namen oberster Ebene sind.

`plan` setzt die Vorlagen einer Kaskade in einer Wegwerf-Kopie ein und fährt die Abnahmetests dagegen
(selbstpruefung.gruen). In Python geht das über den Syntaxbaum; ein Bash-Skript hat keinen, also gelten Regeln, die
ein Modell einhalten kann und die die Vorgaben an das Modell nennen:

- Eine Funktion beginnt in Spalte 0 mit `name() {`, mit `name()` und `{` allein in der nächsten Zeile oder mit
  `function name`, und sie endet mit `}` allein in Spalte 0; eine Funktion in einer Zeile endet in ihr. Kommentare
  direkt über ihr (ohne Leerzeile, nicht hinter dem Kopf) gehören zu ihr.
- Eine Zuweisung oberster Ebene (`NAME=…`, auch mit export, readonly oder declare davor) vor der letzten Funktion
  gilt wie eine Konstante in Python; eine Liste `NAME=(` reicht bis zur Zeile, die mit `)` beginnt.
- Der Startblock ist alles oberster Ebene nach der letzten Funktion; der Schnitt nennt ihn START. In `Feld J` ist es
  das case des Einstiegs. Ohne Funktion ist es alles nach dem Kopf. Er bleibt am Ende (Welle S18, Kit-BL-429): Eine
  neue Funktion kommt vor seinen Wächter, und darf eine Stufe ihn ändern, zählt ein Block im Wächter vor der
  letzten Funktion zu ihm.
- Der Kopf (Shebang, Kommentare, Leerzeilen, set) und was sonst zwischen den Teilen steht, bleiben, wie sie sind.
"""
import ast
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

START = "start"
# Welle S10a (BL-400): Der Startblock läuft nur, wenn das Skript ausgeführt wird. Geladen (source) definiert es nur
# seine Funktionen — so prüft ein Test einen Baustein für sich, und eine spätere Stufe bricht seinen Test nicht.
WAECHTER = 'if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then'
_FUNKTION = re.compile(r"^(?:function[ \t]+([A-Za-z_][\w:.-]*)(?:[ \t]*\([ \t]*\))?|([A-Za-z_][\w:.-]*)[ \t]*\([ \t]*\))"
                       r"[ \t]*(\{.*)?$")
_ZUWEISUNG = re.compile(r"^(?:(?:export|readonly|declare(?:[ \t]+-[A-Za-z]+)*)[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)=")
_ENDE = re.compile(r"^\}[ \t]*(?:#.*)?$")
_KOPF = re.compile(r"^(?:#.*|[ \t]*|set(?:[ \t].*)?)$")
_HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
_KETTE = re.compile(r"\"((?:[^\"\\\n]|\\.)*)\"|'([^'\n]*)'")


class TeilFalsch(Exception):
    """Ein Skript oder ein Code lässt sich nicht in seine Teile zerlegen oder einsetzen; der Text nennt den Grund."""


@dataclass
class Teil:
    """Ein Abschnitt des Skripts in seiner Folge: art kopf (bleibt), leer, funktion, zuweisung oder start; name bei
    funktion, zuweisung und start; zeilen ohne Zeilenende."""
    art: str
    name: str | None = None
    zeilen: list = field(default_factory=list)


def _funktion(zeilen, i):
    """(Name, Ende ausschließlich), wenn in Zeile i eine Funktion beginnt; sonst None. TeilFalsch, wenn sie nicht
    endet."""
    m = _FUNKTION.match(zeilen[i])
    if not m:
        return None
    name, rest = m.group(1) or m.group(2), (m.group(3) or "").strip()
    if rest.startswith("{") and len(rest) > 1 and rest.endswith("}"):
        return name, i + 1
    j = i + 1
    if not rest:
        if j >= len(zeilen) or zeilen[j].strip() != "{":
            raise TeilFalsch(f"Zeile {i + 1}: Funktion {name} ohne {{")
        j += 1
    while j < len(zeilen) and not _ENDE.match(zeilen[j]):
        j += 1
    if j >= len(zeilen):
        raise TeilFalsch(f"Zeile {i + 1}: Funktion {name} ohne }} allein in Spalte 0")
    return name, j + 1


def _zuweisung(zeilen, i):
    """(Name, Ende ausschließlich), wenn in Zeile i eine Zuweisung beginnt; eine Liste NAME=( bis zur Zeile mit )."""
    m = _ZUWEISUNG.match(zeilen[i])
    if not m:
        return None
    rest = zeilen[i][m.end():]
    if rest.startswith("(") and ")" not in rest:
        j = i + 1
        while j < len(zeilen) and not zeilen[j].startswith(")"):
            j += 1
        return m.group(1), min(j + 1, len(zeilen))
    return m.group(1), i + 1


def _zeilen(text):
    zeilen = text.replace("\r\n", "\n").split("\n")
    return zeilen[:-1] if zeilen and zeilen[-1] == "" else zeilen


def _zerlege(zeilen, code=False):
    """Die Teile in ihrer Folge. code=True (eine Vorlage): kein Kopf — eine Zeile oberster Ebene vor der letzten
    Funktion, die keine Leerzeile, kein Kommentar und keine Zuweisung ist, ist TeilFalsch."""
    funktionen, i = [], 0
    while i < len(zeilen):
        f = _funktion(zeilen, i)
        if f:
            funktionen.append((i, f[1]))
            i = f[1]
        else:
            i += 1
    if not funktionen:
        k = 0
        while not code and k < len(zeilen) and _KOPF.match(zeilen[k]):
            k += 1
        teile = [Teil("kopf", None, zeilen[:k])] if k else []
        rest = zeilen[k:]
        if code:
            # Welle S18 (Kit-BL-429): In einer Vorlage ohne Funktion sind die Zuweisungen vorn Zuweisungen, wie vor
            # einer Funktion; der Startblock beginnt erst mit der ersten anderen Zeile. Sonst ersetzte eine Vorlage,
            # die nur eine Zuweisung bringt, den ganzen Startblock der Datei.
            i, offen = 0, []
            while i < len(rest):
                if not rest[i].strip() or rest[i].startswith("#"):
                    offen.append(rest[i])
                    i += 1
                    continue
                zuweisung = _zuweisung(rest, i)
                if zuweisung is None:
                    break
                vor = []
                while offen and offen[-1].startswith("#"):
                    vor.insert(0, offen.pop())
                if offen:
                    teile.append(Teil("kopf", None, offen))
                    offen = []
                teile.append(Teil("zuweisung", zuweisung[0], vor + rest[i:zuweisung[1]]))
                i = zuweisung[1]
            if i == len(rest):
                if offen:
                    teile.append(Teil("kopf", None, offen))
                return teile
            rest = offen + rest[i:]
        leer = 0
        while leer < len(rest) and not rest[leer].strip():
            leer += 1
        if leer:
            teile.append(Teil("leer", None, rest[:leer]))
        if rest[leer:]:
            teile.append(Teil("start", START, rest[leer:]))
        return teile
    letzte = funktionen[-1][1]
    teile, i, offen = [], 0, []
    starts = {a: e for a, e in funktionen}
    while i < letzte:
        z = zeilen[i]
        if i in starts or _zuweisung(zeilen, i):
            art = "funktion" if i in starts else "zuweisung"
            name, ende = (_funktion(zeilen, i) if i in starts else _zuweisung(zeilen, i))
            # Kommentare direkt darüber gehören dazu — nicht, wenn sie am Kopf hängen
            vor = []
            while offen and offen[-1].startswith("#") and not offen[-1].startswith("#!"):
                vor.insert(0, offen.pop())
            if vor and offen and offen[-1].strip():
                offen += vor
                vor = []
            if offen:
                teile.append(Teil("kopf", None, offen))
                offen = []
            teile.append(Teil(art, name, vor + zeilen[i:ende]))
            i = ende
            continue
        if code and z.strip() and not z.startswith("#"):
            raise TeilFalsch(f"Zeile {i + 1} des Codes: vor der letzten Funktion nur Funktionen und Zuweisungen")
        offen.append(z)
        i += 1
    if offen:
        teile.append(Teil("kopf", None, offen))
    rest = zeilen[letzte:]
    leer = 0
    while leer < len(rest) and not rest[leer].strip():
        leer += 1
    if leer:
        teile.append(Teil("leer", None, rest[:leer]))
    if any(z.strip() and not z.startswith("#") for z in rest[leer:]):
        teile.append(Teil("start", START, rest[leer:]))
    elif rest[leer:]:
        teile.append(Teil("kopf", None, rest[leer:]))
    return teile


def teile(text):
    """Die Teile des Skripts in ihrer Folge (siehe oben); TeilFalsch, wenn eine Funktion nicht endet."""
    return _zerlege(_zeilen(text))


def namen(text):
    """Die Namen der Funktionen und Zuweisungen in ihrer Folge, dazu START, wenn es einen Startblock gibt."""
    return [t.name for t in teile(text) if t.name]


def code_namen(code):
    """Die Namen der Teile eines Codes in ihrer Folge, jeder einmal: als Teile einer Stufe aendern (vor der letzten
    Funktion nur Funktionen und Zuweisungen); passt er so nicht, als ganzes Skript (eine Stufe neu); sonst leer."""
    for zerlege in (lambda: _zerlege(_zeilen(code), code=True), lambda: _zerlege(_zeilen(code))):
        try:
            return list(dict.fromkeys(t.name for t in zerlege() if t.name))
        except TeilFalsch:
            continue
    return []


def _vor_wache(start):
    """Welle S18 (Kit-BL-429): Den Startblock einer Datei ohne Funktion an seiner Zeile WAECHTER teilen: davor die
    Zuweisungen (als kopf), ab ihr der Startblock. Steht vor dem Wächter anderes als Zuweisungen, Kommentare und
    Leerzeilen, oder gibt es keinen: [start], wie bisher."""
    zeilen, i = start.zeilen, 0
    wache = next((k for k, z in enumerate(zeilen) if z.rstrip() == WAECHTER), None)
    if not wache:
        return [start]
    while i < wache:
        if not zeilen[i].strip() or zeilen[i].startswith("#"):
            i += 1
            continue
        zuweisung = _zuweisung(zeilen, i)
        if zuweisung is None:
            return [start]
        i = zuweisung[1]
    if i != wache:
        return [start]
    return [Teil("kopf", None, zeilen[:wache]), Teil("start", START, zeilen[wache:])]


def einsetzen(text, code, neu):
    """Die Datei nach der Vorlage einer Stufe, Zeilenenden LF; bei neu der Code allein. Sonst ersetzt jeder Teil des
    Codes den gleichnamigen der Datei an seiner Stelle; eine neue Funktion kommt hinter die letzte Funktion der Datei
    (ohne Funktion vor den Startblock), eine neue Zuweisung vor die erste Funktion (ohne Funktion vor den
    Startblock); ein Startblock im Code ersetzt den der Datei (ohne ihn ans Ende). Seit Welle S18 (Kit-BL-429)
    heißt „vor den Startblock“ ohne Funktion: hinter die Zuweisungen oben, vor die Zeile WAECHTER. TeilFalsch, wenn
    Datei oder Code sich nicht zerlegen lassen."""
    code = code.replace("\r\n", "\n").strip("\n") + "\n"
    if neu:
        return code
    datei = _zerlege(_zeilen(text))
    neue = [t for t in _zerlege(_zeilen(code), code=True) if t.art in ("funktion", "zuweisung", "start")]
    vorhanden = {(t.art if t.art != "start" else "start", t.name): t for t in datei if t.name}
    neu_funktionen, neu_zuweisungen, start = [], [], None
    for t in neue:
        alt = vorhanden.get((t.art, t.name))
        if t.art == "start":
            start = t
        elif alt is not None:
            alt.zeilen = t.zeilen
        elif t.art == "funktion":
            neu_funktionen.append(t)
        else:
            neu_zuweisungen.append(t)
    if start is not None:
        alt = vorhanden.get(("start", START))
        if alt is not None:
            alt.zeilen = start.zeilen
        else:
            datei += [Teil("leer", None, [""]), start]
    funktionen = [k for k, t in enumerate(datei) if t.art == "funktion"]
    start_bei = next((k for k, t in enumerate(datei) if t.art == "start"), len(datei))
    if not funktionen and start_bei < len(datei) and (neu_funktionen or neu_zuweisungen):
        # Welle S18 (Kit-BL-429): Ohne Funktion beginnt der Startblock schon mit den Zuweisungen oben; was neu
        # dazukommt, gehört hinter sie, vor den Wächter — so wie bau es verlangt (hinter_dem_startblock).
        datei[start_bei:start_bei + 1] = _vor_wache(datei[start_bei])
        start_bei = next((k for k, t in enumerate(datei) if t.art == "start"), len(datei))

    def mit_abstand(liste):
        aus = []
        for t in liste:
            aus += [Teil("leer", None, [""]), t]
        return aus

    if neu_funktionen:
        bei = funktionen[-1] + 1 if funktionen else start_bei
        datei[bei:bei] = mit_abstand(neu_funktionen)
        funktionen = [k for k, t in enumerate(datei) if t.art == "funktion"]
        start_bei = next((k for k, t in enumerate(datei) if t.art == "start"), len(datei))
    if neu_zuweisungen:
        bei = funktionen[0] if funktionen else start_bei
        datei[bei:bei] = [t for z in neu_zuweisungen for t in (z, Teil("leer", None, [""]))]
    zeilen = [z for t in datei for z in t.zeilen]
    # Leerzeilen an den Nähten nicht doppeln
    aus = []
    for z in zeilen:
        if not z.strip() and aus and not aus[-1].strip():
            continue
        aus.append(z)
    return "\n".join(aus).strip("\n") + "\n"


def _wachen(alle):
    """Je Teil die Nummern (ab 0, im Teil) seiner Zeilen, die in einem Block im Wächter oberster Ebene stehen: von der
    Zeile WAECHTER bis zum fi in Spalte 0. Nur in den Teilen kopf und start, nie in einer Funktion."""
    wachen = []
    for t in alle:
        nummern, i = set(), 0
        while t.art in ("kopf", "start") and i < len(t.zeilen):
            if t.zeilen[i].rstrip() == WAECHTER:
                j = i + 1
                while j < len(t.zeilen) and t.zeilen[j].rstrip() != "fi":
                    j += 1
                if j < len(t.zeilen):
                    nummern.update(range(i, j + 1))
                    i = j + 1
                    continue
            i += 1
        wachen.append(nummern)
    return wachen


def _code(zeilen):
    """Die Zeilen ohne Kommentare und Leerzeilen, rechts ohne Leerraum."""
    return [z.rstrip() for z in zeilen if z.strip() and not z.lstrip().startswith("#")]


def _startzeilen(text):
    """Die Zeilen des Startblocks (rechts ohne Leerraum): der Teil START und jeder Block im Wächter; leer, wenn sich der
    Text nicht zerlegen lässt."""
    try:
        alle = _zerlege(_zeilen(text))
    except TeilFalsch:
        return set()
    zeilen = set()
    for t, nummern in zip(alle, _wachen(alle)):
        zeilen.update(z.rstrip() for k, z in enumerate(t.zeilen) if t.art == "start" or k in nummern)
    return zeilen


def _rest(text, namen, mitnehmen=frozenset()):
    """Die Zeilen ohne die Teile mit diesen Namen (START für den Startblock) und ohne Leerzeilen; None, wenn sich der
    Text nicht zerlegen lässt. Mit START in namen (Welle S18, Kit-BL-429) zählt auch ein Block im Wächter vor der
    letzten Funktion zum Startblock, und eine Zuweisung, deren Code ganz in mitnehmen steht, fehlt ebenso."""
    try:
        alle = _zerlege(_zeilen(text))
    except TeilFalsch:
        return None
    start = START in namen
    wachen = _wachen(alle) if start else [set()] * len(alle)
    rest = []
    for t, nummern in zip(alle, wachen):
        if (t.name and t.name in namen) or (start and t.art == "zuweisung" and _code(t.zeilen)
                                            and set(_code(t.zeilen)) <= mitnehmen):
            continue
        rest += [z for k, z in enumerate(t.zeilen) if z.strip() and k not in nummern]
    return rest


def ausserhalb(vorher, nachher, namen):
    """True, wenn sich zwischen vorher und nachher etwas außerhalb der Teile namen geändert hat, wie teile.ausserhalb in
    Python (Welle S8b2); ein neuer Teil mit einem der Namen zählt nicht, Leerzeilen zählen nicht. Lässt sich einer der
    Texte nicht zerlegen: False, das zeigen die Tests.

    Welle S18 (Kit-BL-429): Darf die Stufe den Startblock ändern (START in namen), zählt ein Block im Wächter auch dann
    zu ihm, wenn er vor der letzten Funktion steht — so darf er ans Ende wandern. Eine Zuweisung, deren Zeilen
    unverändert im Startblock von nachher stehen, zählt nicht als Änderung: Sie darf mit ihm wandern. Eine geänderte
    Zuweisung zählt weiter."""
    mitnehmen = frozenset(_startzeilen(nachher)) if START in namen else frozenset()
    alt, neu = _rest(vorher, namen, mitnehmen), _rest(nachher, namen, mitnehmen)
    return alt is not None and neu is not None and alt != neu


def _wache_und_funktionen(text):
    """(Nummer der Zeile WAECHTER oberster Ebene oder None, [(erste Zeile, Name) jeder Funktion]), Nummern ab 0 im
    Text; None, wenn sich der Text nicht zerlegen lässt."""
    try:
        alle = _zerlege(_zeilen(text))
    except TeilFalsch:
        return None
    wache, funktionen, nr = None, [], 0
    for t, nummern in zip(alle, _wachen(alle)):
        if t.art == "funktion":
            kopf = next((k for k, z in enumerate(t.zeilen) if _FUNKTION.match(z)), 0)
            funktionen.append((nr + kopf, t.name))
        elif wache is None and nummern:
            wache = nr + min(nummern)
        nr += len(t.zeilen)
    return wache, funktionen


def hinter_dem_startblock(vorher, nachher):
    """Welle S18 (Kit-BL-429): Der Name der ersten Funktion, die in nachher hinter der Zeile WAECHTER steht, wenn sie in
    vorher hinter der letzten Funktion stand (oder es noch keine gab); sonst None. Stand der Wächter schon vorher vor
    einer Funktion, oder gibt es keinen, ist nichts zu prüfen."""
    alt, neu = _wache_und_funktionen(vorher), _wache_und_funktionen(nachher)
    if alt is None or neu is None or alt[0] is None or neu[0] is None:
        return None
    if any(erste > alt[0] for erste, _ in alt[1]):
        return None
    return next((name for erste, name in neu[1] if erste > neu[0]), None)


def zeichenketten(code):
    """Die Zeichenketten eines Bash-Codes für den Abgleich mit dem Wortlaut: der Rumpf jedes Heredocs (seine Zeilen
    mit Zeilenende dazwischen) und jeder Text in "…" oder '…' außerhalb davon."""
    zeilen, ketten, i = _zeilen(code), [], 0
    while i < len(zeilen):
        m = _HEREDOC.search(zeilen[i])
        if m:
            ende = m.group(2)
            j = i + 1
            while j < len(zeilen) and zeilen[j].strip() != ende:
                j += 1
            ketten.append("\n".join(zeilen[i + 1:j]))
            vorne = zeilen[i][:m.start()]
            ketten += [a if a else b for a, b in _KETTE.findall(vorne) if a or b]
            i = j + 1
            continue
        ketten += [a if a else b for a, b in _KETTE.findall(zeilen[i]) if a or b]
        i += 1
    return ketten


# Welle S10a (BL-401): eine Variable, ungequotet als Befehl — am Zeilenanfang, nach ; & | ( { $( oder einem
# Schlüsselwort, auch hinter Zuweisungen wie LC_ALL=C.
_BEFEHL_AUS_VARIABLE = re.compile(
    r"(?:^|[;&|({]|\$\(|(?<![\w-])(?:then|do|else|elif|if|while|until)[ \t])[ \t]*"
    r"(?:[A-Za-z_][A-Za-z0-9_]*=\S*[ \t]+)*\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?(?=[ \t;)|&]|$)")


def befehle_in_variablen(code):
    """Die Stellen, an denen eine Variable ungequotet als Befehl steht (Welle S10a, BL-401), je „Zeile <n>: $<NAME>“
    in ihrer Folge; Kommentarzeilen und die Rümpfe der Heredocs zählen nicht. In so einer Variable steht ein Befehl
    samt Argumenten oder Umleitungen, und beim Aufruf wird die Umleitung zum Argument: In `Feld J` bekam apt so
    „2>/dev/null“ als Suchmuster und endete mit Exit 100."""
    zeilen, funde, i = _zeilen(code), [], 0
    while i < len(zeilen):
        m = _HEREDOC.search(zeilen[i])
        zeile = zeilen[i][:m.start()] if m else zeilen[i]
        if not zeile.lstrip().startswith("#"):
            funde += [f"Zeile {i + 1}: ${t.group(1)}" for t in _BEFEHL_AUS_VARIABLE.finditer(zeile)]
        if m:
            ende, j = m.group(2), i + 1
            while j < len(zeilen) and zeilen[j].strip() != ende:
                j += 1
            i = j + 1
            continue
        i += 1
    return funde


# Welle S13b (BL-411): ein Befehl aus einer Zeichenkette, auch gequotet — eval an der Stelle eines Befehls, oder bash -c
# und sh -c mit einer Variable als Befehl. Im vierten Plan in Bash in `Feld J` lief apt list --upgradable aus der
# Vorgabe einer Variable über eval "$APT_UPGRADABLE_CMD"; die Prüfung aus S10a sah nur eine ungequotete Variable.
_BEFEHL_AUS_KETTE = re.compile(
    r"(?:^|[;&|({]|\$\(|(?<![\w-])(?:then|do|else|elif|if|while|until)[ \t])[ \t]*"
    r"(?:[A-Za-z_][A-Za-z0-9_]*=\S*[ \t]+)*(?:(eval)(?=[ \t]|$)|(bash|sh)[ \t]+-c[ \t]+\"?\$)")


def befehle_aus_ketten(code):
    """Die Stellen, an denen eine Zeichenkette als Befehl läuft (Welle S13b, BL-411), je „Zeile <n>: eval“ oder
    „Zeile <n>: bash -c“ (sh -c) in ihrer Folge: eval an der Stelle eines Befehls, bash -c oder sh -c mit einer
    Variable als Befehl. Kommentarzeilen und die Rümpfe der Heredocs zählen nicht, ebenso bash -c mit festem Text in
    einfachen Anführungszeichen."""
    funde = []
    for i, zeile in _ausserhalb_heredoc(_zeilen(code)):
        m = _HEREDOC.search(zeile)
        zeile = zeile[:m.start()] if m else zeile
        if zeile.lstrip().startswith("#"):
            continue
        funde += [f"Zeile {i + 1}: {t.group(1) or t.group(2) + ' -c'}" for t in _BEFEHL_AUS_KETTE.finditer(zeile)]
    return funde


# Welle S105 (Kit-BL-714): Programme, die mit ihrem Exit ja oder nein sagen und dabei etwas ausgeben, mit den Angaben,
# bei denen sie es tun (None: immer). In der Sprachrunde fragte ein Plan so nach einem Dienst: "$PGREP" -x "$1" ||
# return 1. Die Nummern der Prozesse standen dann zwischen den Zeilen des Skripts; der Test merkte nichts, seine
# Attrappe war stumm.
REDSELIG = {"pgrep": None, "pidof": None, "which": None, "mountpoint": None, "ping": None, "getent": None, "id": None,
            "command": r"-[vV]", "type": None, "dpkg": r"(?:-s|--status)",
            "systemctl": r"(?:is-active|is-enabled|is-failed|is-system-running|status)"}
_TEXT = re.compile(r"'[^']*'|\"(?:[^\"\\]|\\.)*\"")
_NUR_VARIABLE = re.compile(r"\"\$\{?[A-Z_][A-Z0-9_]*\}?\"")
_FRAGE = re.compile(
    r"(?:^|[;{]|(?<![\w-])(?:then|do|else))[ \t]*(?P<wort>(?:if|elif|while|until)[ \t]+)?(?:![ \t]+)?"
    r"(?:[A-Za-z_][A-Za-z0-9_]*=\S*[ \t]+)*"
    r"(?P<ruf>\"?\$\{?(?P<var>[A-Z_][A-Z0-9_]*)\}?\"?|(?P<name>[a-z][a-z0-9-]*))(?=[ \t;]|$)"
    r"(?P<angaben>(?:[^;|&#]|(?<=>)&|&(?=>)|(?<![ \t])#)*)(?P<trenner>\|\|?|&&?|)")


def redet_dazwischen(code):
    """Die Stellen, an denen ein Programm aus REDSELIG nur nach seinem Exit gefragt wird und seine Ausgabe trotzdem auf
    stdout landet, je „Zeile <n>: <Befehl>“ in ihrer Folge: hinter if, elif, while oder until oder vor || und &&,
    ohne > und ohne -q. In $( … ) oder vor einer Pipe geht die Ausgabe nicht an den Menschen; Kommentare, Heredocs und
    Text in Anführungszeichen zählen nicht."""
    funde, davor = [], ""
    for i, zeile in _ausserhalb_heredoc(_zeilen(code)):
        m = _HEREDOC.search(zeile)
        zeile = zeile[:m.start()] if m else zeile
        if zeile.lstrip().startswith("#"):
            continue
        ohne_text = _TEXT.sub(lambda t: t.group() if _NUR_VARIABLE.fullmatch(t.group()) else "x" * len(t.group()), zeile)
        for t in () if davor.endswith(("$(", "\\")) else _FRAGE.finditer(ohne_text):
            name, angaben = (t.group("var") or "").lower() or t.group("name"), t.group("angaben")
            if name not in REDSELIG or t.group("trenner") in ("|", "&"):
                continue
            wann = REDSELIG[name]
            if ((t.group("wort") or t.group("trenner")) and (wann is None or re.search(rf"\s{wann}(?=\s|$)", angaben))
                    and not re.search(r"(?<![2-9])>|\s(?:-[a-z]*q|--quiet|--silent)(?=\s|$)", angaben)):
                funde.append(f"Zeile {i + 1}: {zeile[t.start('ruf'):t.end('angaben')].rstrip()}")
        davor = zeile.rstrip()
    return funde


# Welle S102 (BL-416): Was die Shell selbst füllt oder was jedes andere Programm liest. Eine Vorlage in `Feld J` legte
# BASH_VERSION="" als eigene Variable an: Das Skript lief, und wer BASH_VERSION las, bekam einen anderen Wert als den
# der Shell. PATH, IFS, LC_ALL, TZ, SECONDS und OPTIND setzt ein Skript dagegen mit gutem Grund; sie fehlen hier.
DER_SHELL = frozenset({"BASH", "BASHPID", "BASHOPTS", "SHELLOPTS", "FUNCNAME", "LINENO", "PIPESTATUS", "DIRSTACK",
                       "GROUPS", "RANDOM", "SRANDOM", "EPOCHSECONDS", "EPOCHREALTIME", "PPID", "UID", "EUID", "SHLVL",
                       "OSTYPE", "HOSTTYPE", "MACHTYPE", "HOSTNAME", "HOME", "USER", "LOGNAME", "SHELL", "PWD",
                       "OLDPWD"})
# Welle S102 (BL-417): set +e und set -e an der Stelle eines Befehls, nicht in einer Subshell ( … ): Dort endet es mit
# ihr
_ERREXIT = re.compile(r"(?:^|[;&|{]|\b(?:then|do|else))[ \t]*set[ \t]+"
                      r"(?:([+-])[A-Za-z]*e[A-Za-z]*|([+-])o[ \t]+errexit)(?=[ \t;)|&]|$)")


def ohne_abbruch(text):
    """Die Funktionen, die mit `set +e` den Abbruch bei Fehlern abschalten und nicht wieder einschalten (Welle S102,
    BL-417), in ihrer Folge: In Bash gilt `set` für die ganze Shell, das Skript läuft danach auch dort weiter, wo es
    abbrechen soll. Leer, wenn sich der Text nicht zerlegen lässt."""
    try:
        alle = _zerlege(_zeilen(text))
    except TeilFalsch:
        return []
    funde = []
    for t in alle:
        aus = False
        for _, zeile in _ausserhalb_heredoc(t.zeilen) if t.art == "funktion" else ():
            if not zeile.lstrip().startswith("#"):
                for m in _ERREXIT.finditer(zeile):
                    aus = (m.group(1) or m.group(2)) == "+"
        if aus:
            funde.append(t.name)
    return funde


def verboten(code, neu=True):
    """Was in einer Vorlage läuft und trotzdem falsch ist, je ein Satz für die Rückmeldung (Welle S102): in einem neuen
    Skript eine Funktion start (BL-414; ein älteres, etwa eines Dienstes, darf seine behalten), eine Zuweisung an einen
    Namen der Shell (BL-416), set +e ohne Rückweg in einer Funktion (BL-417)."""
    try:
        alle = _zerlege(_zeilen(code))
    except TeilFalsch:
        return []
    saetze = []
    if neu and any(t.art == "funktion" and t.name == START for t in alle):
        saetze.append(f"eine Funktion heißt {START}: So heißt im Schnitt der Startblock. Nenn sie nach dem, was sie "
                      "tut")
    for name in dict.fromkeys(t.name for t in alle if t.art == "zuweisung"):
        if name in DER_SHELL or name.startswith("BASH_"):
            saetze.append(f"der Code weist {name} zu: Diese Variable gehört der Shell. Nimm einen eigenen Namen, etwa "
                          f"MEIN_{name}")
    saetze += [f"die Funktion {name} schaltet mit set +e den Abbruch bei Fehlern für das ganze Skript ab, auch nach "
               "ihrem Ende. Fang den einen Fehler, mit dem du rechnest: if ! befehl; then … fi"
               for name in ohne_abbruch(code)]
    return saetze


# Welle S11b (BL-404): Eine Quelle, die ein Test ersetzen muss, steht in Spalte 0 als NAME="${UMGEBUNG:-Vorgabe}"
# (Karte „Umgebung und Attrappen“). In der Selbstprüfung zeigt die Vorgabe einer Datei ins Leere, und ein Test setzt
# nur Variablen, die ein Skript liest: Im zweiten Plan in Bash in `Feld J` setzten die Tests WERKZEUG_OS_RELEASE, das
# Skript las WERKZEUG_OS_RELEASE_FILE, und fünf Tests lasen die echte /etc/os-release.
LEERE = "nicht-die-echte-maschine"
_QUELLE = re.compile(r'^((?:(?:export|readonly|declare(?:[ \t]+-[A-Za-z]+)*)[ \t]+)?[A-Za-z_][A-Za-z0-9_]*="\$\{)'
                     r'([A-Za-z_][A-Za-z0-9_]*)(:?-)((?:\$\{[A-Za-z_][A-Za-z0-9_]*\}|[^}"])*)(\}"[ \t]*(?:#.*)?)$')
_HEIM = re.compile(r"^(?:~(?=/|$)|\$HOME(?![A-Za-z0-9_])|\$\{HOME\})")
# Die Variablen der Maschine und der Werkzeuge: Ein Test setzt sie, ohne dass ein Skript des Projekts sie liest.
SYSTEM = frozenset({"PATH", "HOME", "USER", "LOGNAME", "SHELL", "PWD", "OLDPWD", "TERM", "LANG", "LANGUAGE", "TZ",
                    "TMPDIR", "TMP", "TEMP", "IFS", "COLUMNS", "LINES", "NO_COLOR", "FORCE_COLOR", "CI", "PYTHONPATH",
                    "PYTHONIOENCODING", "PYTHONUTF8", "PYTHONDONTWRITEBYTECODE", "PYTHONHASHSEED", "SYSTEMROOT",
                    "COMSPEC", "PATHEXT", "APPDATA", "LOCALAPPDATA", "USERPROFILE", "PROGRAMDATA", "WINDIR"})
_SYSTEM_ANFANG = ("LC_", "XDG_", "GIT_", "PYTEST_")
_GROSS = re.compile(r"[A-Z][A-Z0-9_]*\Z")


def _ausserhalb_heredoc(zeilen):
    """(Nummer ab 0, Zeile) jeder Zeile außerhalb der Rümpfe der Heredocs, in ihrer Folge."""
    i = 0
    while i < len(zeilen):
        yield i, zeilen[i]
        m = _HEREDOC.search(zeilen[i])
        if m:
            ende, j = m.group(2), i + 1
            while j < len(zeilen) and zeilen[j].rstrip("\r").strip() != ende:
                j += 1
            i = j + 1
            continue
        i += 1


def quellen(text):
    """Die Quellen eines Skripts (Welle S11b, BL-404), je (Umgebungsvariable, Vorgabe) in ihrer Folge: jede Zeile in
    Spalte 0 der Form NAME="${UMGEBUNG:-Vorgabe}", auch mit export, readonly oder declare davor; nicht im Rumpf
    eines Heredocs."""
    funde = (_QUELLE.match(z.rstrip("\r")) for _, z in _ausserhalb_heredoc(_zeilen(text)))
    return [(m.group(2), m.group(4)) for m in funde if m]


def ins_leere(text, ort):
    """Der Text, in dem die Vorgabe jeder Datei-Quelle ins Leere zeigt (Welle S11b, BL-404): Ist die Vorgabe einer
    Quelle (quellen) ein Pfad — sie beginnt mit /, ~, $HOME oder ${HOME} —, wird sie zu <ort>/LEERE/<Pfad>, mit
    HOME für ~ und $HOME. Ein Test, der diese Quelle nicht über ihre Variable ersetzt, liest dann nichts statt der
    echten Maschine. Ein Programm wie apt bleibt: Ein Test ersetzt es über die Variable oder über PATH. Jede andere
    Zeile bleibt, wie sie ist, auch ihr Zeilenende."""
    leer = f"{Path(ort).as_posix().rstrip('/')}/{LEERE}"
    zeilen = text.split("\n")
    for i, zeile in _ausserhalb_heredoc(zeilen):
        roh = zeile.rstrip("\r")
        m = _QUELLE.match(roh)
        if not m:
            continue
        vorgabe = m.group(4)
        if vorgabe.startswith("/"):
            neu = leer + vorgabe
        elif _HEIM.match(vorgabe):
            neu = f"{leer}/HOME{_HEIM.sub('', vorgabe, count=1)}"
        else:
            continue
        zeilen[i] = m.group(1) + m.group(2) + m.group(3) + neu + m.group(5) + zeile[len(roh):]
    return "\n".join(zeilen)


# Welle S102 (BL-412, BL-415): die Programme, die den Zustand der Maschine lesen oder ändern. Ruft ein Test eines davon
# ohne Attrappe, prüft er diese Maschine statt des Skripts: In `Feld J` las ein Test aus dem echten apt sechs wartende
# Updates, ein anderer rief es und merkte es nicht, weil er nur den Exit-Code prüfte.
MASCHINE = ("apt", "apt-get", "apt-cache", "apt-mark", "aptitude", "dpkg", "dpkg-query", "snap", "flatpak", "dnf",
            "yum", "zypper", "pacman", "rpm", "systemctl", "service", "journalctl", "loginctl", "sudo", "su", "doas", "pkexec",
            "run0", "reboot", "shutdown", "poweroff", "halt", "mkfs", "fdisk", "parted", "mount", "umount", "crontab",
            "useradd", "userdel", "usermod", "passwd")


def wache_stellen(ordner):
    """Legt in den Ordner je Programm aus MASCHINE eine Attrappe, die ihren Namen in <ordner>/gerufen schreibt und mit
    127 endet, und liefert den Ordner als Text (Welle S102, BL-412). Vorn im PATH fängt sie jeden Aufruf, den der Test
    nicht selbst ersetzt: Seine Attrappe steht vor ihr."""
    ordner = Path(ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    spur = (ordner / "gerufen").as_posix()
    for name in MASCHINE:
        pfad = ordner / name
        pfad.write_text(f"#!/bin/sh\nprintf '%s\\n' '{name}' >> '{spur}'\n"
                        f"printf '%s\\n' '{name}: gesperrt, der Test ersetzt es nicht' >&2\nexit 127\n",
                        encoding="utf-8")
        pfad.chmod(0o755)
    return str(ordner)


def gerufen(ordner):
    """Die Programme aus MASCHINE, die an der Wache ankamen, je einmal in ihrer Folge."""
    spur = Path(ordner) / "gerufen"
    return list(dict.fromkeys(spur.read_text(encoding="utf-8").split())) if spur.is_file() else []


def _umgebungsname(name):
    return (isinstance(name, str) and _GROSS.match(name) is not None and name not in SYSTEM
            and not name.startswith(_SYSTEM_ANFANG))


def gesetzte_variablen(test):
    """Die Umgebungsvariablen, die ein Abnahmetest in pytest setzt (Welle S11b, BL-404), jede einmal in der Folge
    des Tests: Namen in Großbuchstaben als Schlüsselwort eines Aufrufs (dict(os.environ, NAME=...)), als Schlüssel
    eines dict, als Index einer Zuweisung (env["NAME"] = ...) und als erstes Argument von setenv oder putenv; ohne
    die der Maschine (SYSTEM, LC_ und andere). Ein Test, der kein Python ist, setzt keine."""
    try:
        baum = ast.parse(test)
    except SyntaxError:
        return []
    funde = []
    for k in ast.walk(baum):
        if isinstance(k, ast.Call):
            funde += [(w.value.lineno, w.value.col_offset, w.arg) for w in k.keywords if w.arg]
            if (isinstance(k.func, ast.Attribute) and k.func.attr in ("setenv", "putenv") and k.args
                    and isinstance(k.args[0], ast.Constant)):
                funde.append((k.args[0].lineno, k.args[0].col_offset, k.args[0].value))
        elif isinstance(k, ast.Dict):
            funde += [(s.lineno, s.col_offset, s.value) for s in k.keys if isinstance(s, ast.Constant)]
        elif isinstance(k, (ast.Assign, ast.AugAssign)):
            for z in (k.targets if isinstance(k, ast.Assign) else [k.target]):
                if isinstance(z, ast.Subscript) and isinstance(z.slice, ast.Constant):
                    funde.append((z.slice.lineno, z.slice.col_offset, z.slice.value))
    return list(dict.fromkeys(n for _, _, n in sorted(funde, key=lambda f: f[:2]) if _umgebungsname(n)))


def fremde_variablen(test, skripte):
    """Die Variablen aus gesetzte_variablen, die kein Skript liest (Welle S11b, BL-404): kein $NAME und kein ${NAME in
    einem der Texte skripte und auch nicht im Test selbst — dort liest sie eine Attrappe, die der Test schreibt. In
    der Folge des Tests."""
    def liest(name, text):
        return re.search(r"\$\{?" + re.escape(name) + r"(?![A-Za-z0-9_])", text) is not None
    return [n for n in gesetzte_variablen(test) if not liest(n, test) and not any(liest(n, s) for s in skripte)]


# Welle S12a (BL-408): Den Ablauf eines Skripts als Prozess prüft nur der Test der Stufe, die seinen Startblock anlegt
# oder ändert. Im dritten Plan in Bash in `Feld J` startete der Test einer Stufe, die nur eine Funktion hinzufügte, das
# ganze Skript und brach, als Stufe 4 den Ablauf verdrahtete.
_SHELLS = ("bash", "sh")
_OHNE_PROZESS = ("-c", "-n")


def _ist_prozess(knoten):
    """True für eine Liste oder ein Tupel, das mit "bash" oder "sh" beginnt und danach weder -c (eine Funktion über
    source) noch -n (die Syntax) noch eine Liste mit * trägt."""
    if not isinstance(knoten, (ast.List, ast.Tuple)) or len(knoten.elts) < 2:
        return False
    erst, zweit = knoten.elts[:2]
    return (isinstance(erst, ast.Constant) and erst.value in _SHELLS and not isinstance(zweit, ast.Starred)
            and not (isinstance(zweit, ast.Constant) and zweit.value in _OHNE_PROZESS))


def prozesse(test):
    """Die Stellen, an denen ein Abnahmetest in pytest ein Skript als Prozess startet (Welle S12a, BL-408), je „Zeile
    <n>“ in ihrer Folge: jede Liste nach _ist_prozess in einer Funktion oberster Ebene, die eine Testfunktion (test_…)
    ruft, selbst oder über andere Funktionen des Tests. Ein Helfer, den kein Test ruft, zählt nicht. Ein Test, der kein
    Python ist, startet keins."""
    try:
        baum = ast.parse(test)
    except SyntaxError:
        return []
    funktionen = {k.name: k for k in baum.body if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))}
    erreicht, offen = set(), [n for n in funktionen if n.startswith("test")]
    while offen:
        name = offen.pop()
        if name in erreicht:
            continue
        erreicht.add(name)
        offen += [k.func.id for k in ast.walk(funktionen[name]) if isinstance(k, ast.Call)
                  and isinstance(k.func, ast.Name) and k.func.id in funktionen and k.func.id not in erreicht]
    zeilen = {k.lineno for name in erreicht for k in ast.walk(funktionen[name]) if _ist_prozess(k)}
    return [f"Zeile {n}" for n in sorted(zeilen)]


def syntaxfehler(code):
    """Die Meldung von bash -n über den Code in einer Zeile; leer, wenn er besteht oder bash fehlt."""
    if not shutil.which("bash"):
        return ""
    with tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False, encoding="utf-8", newline="\n") as f:
        f.write(code)
        pfad = f.name
    try:
        r = subprocess.run(["bash", "-n", pfad], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=60)
    finally:
        os.unlink(pfad)
    if r.returncode == 0:
        return ""
    return "; ".join(z.strip().replace(pfad, "<code>") for z in (r.stderr or r.stdout).splitlines() if z.strip())
