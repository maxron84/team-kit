"""Die Teile einer Datei in PowerShell (Skizze H, Welle S110, Kit-BL-387): was in Python die Namen oberster Ebene sind.

`plan` setzt die Vorlagen einer Kaskade in einer Wegwerf-Kopie ein, `bau` die einer Stufe ins Projekt. Eine Datei in PHP
zerlegt PHP selbst; für PowerShell tut es ein kleiner Lexer in Python, wie für JavaScript (jsteile). So prüft auch eine
Maschine ohne pwsh diese Regeln, und ein Aufruf kostet keine halbe Sekunde. Ob er richtig schneidet, vergleicht ein Test
unter Windows mit dem Syntaxbaum von PowerShell selbst, an jeder Datei, die PowerShell mitbringt. Die Regeln, die die
Vorgaben an das Modell nennen:

- Eine Datei unter src/logik/, src/daten/ oder src/oberflaeche/ trägt nur Deklarationen: oben Set-StrictMode und
  $ErrorActionPreference, dann die Dateien, die sie lädt (. "$PSScriptRoot/…"), dann $NAME = …, function, class und
  enum. Ein Teil ist so eine Deklaration oberster Ebene; sein Name ist der deklarierte, bei einer Zuweisung ohne $.
- PowerShell unterscheidet groß und klein nicht, also auch die Namen der Teile nicht.
- Kommentare direkt über einem Teil (ohne Leerzeile dazwischen) gehören zu ihm.
- Eine Zeile, die lädt, steht oben; eine im Code einer Stufe kommt hinter die letzte, wenn es sie noch nicht gibt.
- Ein Programm (eine Datei mit param oder mit Anweisungen oberster Ebene, direkt unter src/) ist ein Ganzes wie eine
  Seite in PHP: Die Vorlage einer Stufe ersetzt es ganz. Was es tut, steht im Wächter (WAECHTER): Geladen legt es nur
  seine Funktionen an.
- Jede Deklaration steht allein in ihren Zeilen.
"""
import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

HELFER = Path(__file__).resolve().parent / "pwsh" / "pwshpruefer.ps1"
FRIST_S = 60
WAECHTER = "if ($MyInvocation.InvocationName -ne '.') {"
DEKLARATION = ("funktion", "klasse", "konstante")
BRUECKE = ("pwshbruecke.py", "pwshbruecke.ps1")
# PowerShell nimmt jedes dieser Zeichen als Anführungszeichen, auch die typografischen
EINFACH, DOPPELT = "'\u2018\u2019\u201a\u201b", "\"\u201c\u201d\u201e"
_ESC = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0", "a": "\a", "e": "\x1b"}
_VOR_KOMMENTAR = frozenset(" \t\r\n\f\v\ufeff(){}[];,|&=+*<>!'\"")
_ZU = {"(": ")", "[": "]", "{": "}"}
_VARIABLE = re.compile(r"\$(?:\{[^}\n]*\}|(?:\w+:(?=\w))?[\w?]+|[$^])")
_FUNKTION = re.compile(r"(?:function|filter)\s+(?:(?:script|global|local|private):)?([^\s({]+)", re.I)
_KLASSE = re.compile(r"(?:\[[^\n]*?\]\s*)*(?:class|enum)\s+([A-Za-z_]\w*)", re.I)
_ZUWEISUNG = re.compile(r"(?:\[[^\n=]*?\]\s*)*\$(?:\{([^}\n]+)\}|(?:(?:script|global|local|private):)?(\w+))\s*=(?!=)",
                        re.I)
_KOPF = re.compile(r"using\s|param\s*\(|(?:\[[\w.]+\([^\n]*\)\]\s*)+param\s*\(|Set-StrictMode\b|"
                   r"\$(?:ErrorActionPreference|ProgressPreference|InformationPreference|OutputEncoding|"
                   r"PSNativeCommandUseErrorActionPreference)\s*=|"
                   r"\[(?:System\.)?Console\]::(?:Output|Input)Encoding\s*=", re.I)
_IMPORT = re.compile(r"\.\s+\S|Import-Module\b", re.I)
_BLOCK = re.compile(r"(?:function|filter|class|enum|if|while|for|foreach|switch|do|try|trap|data)\b", re.I)
_ATTRIBUT = re.compile(r"(?:\[[\w.]+\([^\n]*\)\]\s*)+$")
# Womit eine Anweisung in der nächsten Zeile weitergeht: ein Operator am Ende dieser Zeile (hinter einem Befehl ist ein
# Zeichen wie * ein Argument, dort zählen nur | , && und ||) …
_OFFEN = re.compile(r"(?:[+*/%&!]|(?<![\w$-])-|(?<![\w$])-(?:[ci]?(?:eq|ne|gt|ge|lt|le|like|notlike|match|notmatch|"
                    r"contains|notcontains|in|notin|replace|split)|and|or|xor|not|join|f|is|isnot|as|band|bor|bxor|"
                    r"bnot|shl|shr))$", re.I)
# … oder das erste Wort der nächsten
_WEITER = re.compile(r"\||(?:else|elseif|catch|finally)\b", re.I)


class TeilFalsch(Exception):
    """Eine Datei oder ein Code lässt sich nicht in seine Teile zerlegen oder einsetzen; der Text nennt den Grund."""


@dataclass
class Teil:
    """Ein Abschnitt der Datei in seiner Folge: art leer (Leerzeilen), kommentar (ohne Teil darunter), kopf (using,
    param, Set-StrictMode, $ErrorActionPreference), import (. "$PSScriptRoot/…"), funktion, klasse (class und enum),
    konstante ($NAME = …), start (der Block im Wächter) oder anweisung (alles andere); name bei funktion, klasse und
    konstante; zeilen ohne Zeilenende."""
    art: str
    name: str | None = None
    zeilen: list = field(default_factory=list)


# --- Der Lexer ------------------------------------------------------------------------------------------------------

_FRAGE = re.compile(r"(?<![\w$-])Read-Host(?:\s+-\w+)*\s+\(?\s*$", re.I)  # davor: ihr Text beginnt hier


class _Lexer:
    """Geht den Text einmal durch: maske ist der Text mit Leerzeichen statt Kommentaren und dem Inhalt der Zeichenketten
    (Zeilenenden bleiben, damit Zeilen und Stellen gleich bleiben). Ihre Anführungszeichen bleiben, als ' oder ", und
    was in ihnen Code ist ($(…)), auch. literale je Zeichenkette ihre Stücke zwischen den Werten, in ihrer Folge."""

    def __init__(self, text):
        self.text = text
        self.maske = list(text)
        self.literale = []
        self.fragen = set()  # welche davon Read-Host fragt
        self.kommentare = set()  # die Zeilen (ab 0) der Kommentare <# … #>, auch die leeren darin
        self.umbrueche = set()  # die Stellen der Zeilenenden in Zeichenketten: Dort endet keine Anweisung
        self._code(0, "")

    def _zeile(self, i):
        return self.text.count("\n", 0, i) + 1

    def _leeren(self, von, bis, rand="", kommentar=False):
        """Leert die Maske von … bis; mit rand bleiben das erste und das letzte Zeichen als dieses Anführungszeichen."""
        for k in range(von, min(bis, len(self.maske))):
            if self.maske[k] != "\n":
                self.maske[k] = " "
            elif not kommentar:
                self.umbrueche.add(k)
        if rand:
            self.maske[von] = self.maske[bis - 1] = rand

    def _frage(self, i, platz):
        """Merkt sich die Zeichenkette ab i, wenn sie die Frage von Read-Host ist."""
        if _FRAGE.search(self.text, max(0, i - 80), i):
            self.fragen.add(platz)

    def _einfach(self, i):
        """'…' ab i, auch über mehrere Zeilen; '' darin ist ein '. Die Stelle dahinter."""
        text, j, stueck = self.text, i + 1, []
        while j < len(text):
            if text[j] in EINFACH:
                if text[j + 1:j + 2] and text[j + 1] in EINFACH:
                    stueck.append(text[j])
                    j += 2
                    continue
                self._leeren(i, j + 1, "'")
                self._frage(i, len(self.literale))
                self.literale.append(["".join(stueck)])
                return j + 1
            stueck.append(text[j])
            j += 1
        raise TeilFalsch(f"Zeile {self._zeile(i)}: eine Zeichenkette mit {text[i]} endet nicht")

    def _doppelt(self, i, anfang, here=False):
        """Eine Zeichenkette mit Werten darin ab i, deren Inhalt bei anfang beginnt; sie endet am ersten einzelnen
        Anführungszeichen, ein Here-String an "@ in Spalte 0. In ihrem $(…) kann wieder eine stehen. Die Stelle
        dahinter."""
        text, j, stuecke, stueck, leer_ab = self.text, anfang, [], [], i
        platz = len(self.literale)
        self.literale.append(None)  # die Folge: diese vor denen in ihrem $(…)
        while j < len(text):
            c = text[j]
            if here and c in DOPPELT and text[j + 1:j + 2] == "@" and text[j - 1] == "\n":
                if stueck and stueck[-1] == "\n":
                    stueck.pop()  # das Zeilenende vor "@ gehört nicht zum Inhalt
                break
            if c == "`":
                m = re.compile(r"u\{([0-9A-Fa-f]{1,6})\}").match(text, j + 1)
                if m:
                    stueck.append(chr(int(m.group(1), 16)))
                    j = m.end()
                    continue
                folgt = text[j + 1:j + 2]
                stueck.append("" if folgt == "\n" else _ESC.get(folgt, folgt))
                j += 2
                continue
            if not here and c in DOPPELT:
                if text[j + 1:j + 2] and text[j + 1] in DOPPELT:
                    stueck.append(c)
                    j += 2
                    continue
                break
            if c == "$" and text[j + 1:j + 2] == "(":
                stuecke.append("".join(stueck))
                stueck = []
                self._leeren(leer_ab, j)
                j = leer_ab = self._code(j + 2, ")") + 1
                continue
            m = _VARIABLE.match(text, j) if c == "$" else None
            if m:
                stuecke.append("".join(stueck))
                stueck = []
                j = m.end()
                continue
            stueck.append(c)
            j += 1
        else:
            raise TeilFalsch(f"Zeile {self._zeile(i)}: " + (
                f"ein Here-String @{text[i + 1]} endet nicht; {text[i + 1]}@ steht allein in Spalte 0" if here
                else f"eine Zeichenkette mit {text[i]} endet nicht"))
        stuecke.append("".join(stueck))
        self._frage(i, platz)
        self.literale[platz] = stuecke
        ende = j + (2 if here else 1)
        self._leeren(leer_ab, ende)
        self.maske[i] = self.maske[ende - 1] = '"'
        return ende

    def _here(self, i):
        """@'…'@ oder @"…"@ ab i: Der Inhalt beginnt in der nächsten Zeile, das Ende steht in Spalte 0. Die Stelle
        dahinter; None, wenn hier keiner beginnt."""
        text, q = self.text, self.text[i + 1:i + 2]
        klasse = EINFACH if q and q in EINFACH else DOPPELT if q and q in DOPPELT else ""
        m = re.compile(r"[ \t]*\n").match(text, i + 2) if klasse else None
        if not m:
            return None
        if klasse == DOPPELT:
            return self._doppelt(i, m.end(), here=True)
        ende = re.compile(f"\n[{EINFACH}]@").search(text, m.end() - 1)
        if not ende:
            raise TeilFalsch(f"Zeile {self._zeile(i)}: ein Here-String @{q} endet nicht; {q}@ steht allein in Spalte 0")
        self.literale.append([text[m.end():max(ende.start(), m.end())]])
        self._leeren(i, ende.end(), "'")
        return ende.end()

    def _code(self, i, bis):
        """Lext Code ab i. Mit bis (in einem $( einer Zeichenkette) endet er an dieser Klammer auf Tiefe 0 und liefert
        ihre Stelle; sonst am Ende des Texts."""
        text, offen = self.text, []
        while i < len(text):
            c = text[i]
            if c == "`":
                i += 2
                continue
            if c == "#" and (i == 0 or text[i - 1] in _VOR_KOMMENTAR):
                ende = text.find("\n", i)
                ende = len(text) if ende < 0 else ende
                self._leeren(i, ende, kommentar=True)
                i = ende
                continue
            if c == "<" and text[i + 1:i + 2] == "#":
                ende = text.find("#>", i + 2)
                if ende < 0:
                    raise TeilFalsch(f"Zeile {self._zeile(i)}: ein Kommentar <# endet nicht")
                self._leeren(i, ende + 2, kommentar=True)
                self.kommentare.update(range(self._zeile(i) - 1, self._zeile(ende)))
                i = ende + 2
                continue
            if c == "@":
                ende = self._here(i)
                if ende is not None:
                    i = ende
                    continue
            if c in EINFACH:
                i = self._einfach(i)
                continue
            if c in DOPPELT:
                i = self._doppelt(i, i + 1)
                continue
            if c == "$" and text[i + 1:i + 2] == "{":
                ende = text.find("}", i)
                if ende < 0:
                    raise TeilFalsch(f"Zeile {self._zeile(i)}: eine Variable ${{ endet nicht")
                i = ende + 1
                continue
            if c in _ZU:
                offen.append((c, i))
            elif c in ")]}":
                if c == bis and not offen:
                    return i
                if not offen or _ZU[offen[-1][0]] != c:
                    auf = f"{offen[-1][0]} aus Zeile {self._zeile(offen[-1][1])} ist noch offen" if offen else \
                        "es ist keine Klammer offen"
                    raise TeilFalsch(f"Zeile {self._zeile(i)}: {c} passt nicht, {auf}")
                offen.pop()
            i += 1
        if bis:
            raise TeilFalsch("ein $( in einer Zeichenkette endet nicht")
        if offen:
            raise TeilFalsch(f"Zeile {self._zeile(offen[-1][1])}: {offen[-1][0]} wird nie geschlossen")
        return i


def _norm(text):
    return text.replace("\r\n", "\n")


@lru_cache(maxsize=512)
def _lex(text):
    lexer = _Lexer(_norm(text))
    return ("".join(lexer.maske), lexer.literale, frozenset(lexer.kommentare), frozenset(lexer.umbrueche),
            frozenset(lexer.fragen))


# --- Anweisungen oberster Ebene -------------------------------------------------------------------------------------

def _geht_weiter(stueck):
    """Ob eine Anweisung nach dieser Zeile weitergeht, weil die Zeile mit einem Operator endet."""
    if stueck.endswith(("|", ",", "&&", "`", "=")):
        return True
    letztes = re.split(r"[|=;]|&&", stueck)[-1].strip()
    return not re.match(r"[A-Za-z_]", letztes) and bool(_OFFEN.search(stueck))


def _anweisungen(maske, umbrueche):
    """Die Anweisungen oberster Ebene als (Anfang, Ende) in der Maske, nach den Regeln von PowerShell für ihr Ende: das
    Zeilenende oder ein ;, außer eine Klammer oder Zeichenkette ist offen, die Zeile endet mit einem Operator oder `,
    oder die nächste beginnt mit |, else, catch … Eine Funktion oder Klasse endet mit der Klammer, die ihren Rumpf
    schließt. umbrueche sind die Zeilenenden in Zeichenketten."""
    n, i, raus = len(maske), 0, []
    while True:
        while i < n and maske[i] in " \t\r\n\f\v\ufeff;":
            i += 1
        if i >= n:
            return raus
        anfang, tiefe, rumpf = i, 0, False
        allein = bool(_FUNKTION.match(maske, i) or _KLASSE.match(maske, i))
        block = allein or bool(_BLOCK.match(maske, i))
        while i < n:
            c = maske[i]
            if c == "`":
                i += 2
                continue
            if c == "$" and maske[i + 1:i + 2] == "{":  # ${name}: Seine Klammern zählen nicht
                i = maske.find("}", i) + 1
                continue
            if c in "([{":
                tiefe += 1
            elif c in ")]}":
                tiefe -= 1
                if c == "}" and tiefe == 0:
                    rumpf = True
                    if allein:
                        i += 1
                        break
            elif tiefe == 0 and c == ";":
                i += 1
                break
            elif tiefe == 0 and c == "\n" and i not in umbrueche:
                stueck = maske[anfang:i].rstrip()
                folgt = maske[i:].lstrip()
                if not ((block and not rumpf) or _geht_weiter(stueck) or _ATTRIBUT.fullmatch(stueck)
                        or _WEITER.match(folgt)
                        or (re.match(r"do\b", stueck, re.I) and re.match(r"(?:while|until)\b", folgt, re.I))):
                    break
            i += 1
        raus.append((anfang, min(i, n)))


def _art(maske, text, anfang, ende):
    """(art, name) einer Anweisung nach ihrem Anfang."""
    stueck = maske[anfang:ende]
    for muster, art in ((_FUNKTION, "funktion"), (_KLASSE, "klasse")):
        m = muster.match(stueck)
        if m:
            return art, m.group(1)
    if _KOPF.match(stueck):
        return "kopf", None
    if _IMPORT.match(stueck):
        return "import", None
    m = _ZUWEISUNG.match(stueck)
    if m:
        return "konstante", m.group(1) or m.group(2)
    if re.sub(r"\s", "", text[anfang:ende]).lower().startswith(re.sub(r"\s", "", WAECHTER).lower()):
        return "start", None
    return "anweisung", None


def _zerlege(text):
    """Die Teile in ihrer Folge (siehe oben)."""
    text = _norm(text)
    maske, _, im_block, umbrueche, _ = _lex(text)
    zeilen = text.split("\n")
    kommentar = [not m.strip() and bool(z.strip() or k in im_block)
                 for k, (z, m) in enumerate(zip(zeilen, maske.split("\n")))]
    stuecke = []  # (erste Zeile, letzte Zeile, art, name), Zeilen ab 0
    for anfang, ende in _anweisungen(maske, umbrueche):
        erste = text.count("\n", 0, anfang)
        letzte = text.count("\n", 0, anfang + len(maske[anfang:ende].rstrip()))
        art, name = _art(maske, text, anfang, ende)
        if stuecke and erste <= stuecke[-1][1]:
            alt = stuecke[-1]
            if alt[2] == art and art in ("kopf", "import", "anweisung", "start"):
                stuecke[-1] = (alt[0], max(alt[1], letzte), art, None)
                continue
            if "anweisung" in (alt[2], art):
                stuecke[-1] = (alt[0], max(alt[1], letzte), "anweisung", None)
                continue
            raise TeilFalsch(f"Zeile {erste + 1}: zwei Anweisungen oberster Ebene in einer Zeile; jede Deklaration "
                             "steht allein in ihren Zeilen")
        stuecke.append((erste, letzte, art, name))
    teile_, zeile = [], 0
    for erste, letzte, art, name in stuecke:
        oben = erste
        while oben > zeile and kommentar[oben - 1]:
            oben -= 1
        # Ein Kommentar über dem Kopf sagt, was die Datei tut; er bleibt für sich
        if art in ("kopf", "import"):
            oben = erste
        _zwischen(teile_, zeilen[zeile:oben], kommentar[zeile:oben])
        teile_.append(Teil(art, name, zeilen[oben:letzte + 1]))
        zeile = letzte + 1
    _zwischen(teile_, zeilen[zeile:], kommentar[zeile:])
    if teile_ and teile_[-1].art == "leer" and teile_[-1].zeilen == [""]:
        teile_.pop()  # das Zeilenende am Schluss
    return teile_


def _zwischen(teile_, zeilen, kommentar):
    """Was zwischen zwei Anweisungen steht: Leerzeilen als leer, Kommentare ohne Teil darunter als kommentar."""
    for z, k in zip(zeilen, kommentar):
        art = "kommentar" if k else "leer"
        if teile_ and teile_[-1].art == art:
            teile_[-1].zeilen.append(z)
        else:
            teile_.append(Teil(art, None, [z]))


# --- Die Schnittstelle wie phpteile ---------------------------------------------------------------------------------

def teile(text):
    """Die Teile der Datei in ihrer Folge (siehe oben); TeilFalsch, wenn sie sich nicht zerlegen lässt."""
    return _zerlege(text)


def namen(text):
    """Die Namen der Funktionen, Klassen und Konstanten oberster Ebene in ihrer Folge."""
    return [t.name for t in teile(text) if t.name]


def code_namen(code):
    """Die Namen der Teile eines Codes in ihrer Folge, jeder einmal; leer, wenn er sich nicht zerlegen lässt."""
    try:
        return list({t.name.lower(): t.name for t in reversed(teile(code)) if t.name}.values())[::-1]
    except TeilFalsch:
        return []


def ist_programm(text):
    """Ob die Datei ein Programm ist, das eine Stufe ganz schreibt, wie eine Seite in PHP: Sie trägt param, den Wächter
    oder eine Anweisung oberster Ebene. Eine Datei, die sich nicht zerlegen lässt, zählt dazu."""
    if not text.strip():
        return False
    try:
        return any(t.art in ("start", "anweisung")
                   or (t.art == "kopf" and re.search(r"^\s*(?:\[.*\]\s*)*param\s*\(", "\n".join(t.zeilen), re.I | re.M))
                   for t in teile(text))
    except TeilFalsch:
        return True


def tut_nichts(text):
    """Ob ein Programm beim Start nichts tut: Weder der Wächter noch eine Anweisung oberster Ebene steht darin. Bei einer
    Datei, die sich nicht zerlegen lässt, falsch."""
    try:
        return not any(t.art in ("start", "anweisung") for t in teile(text))
    except TeilFalsch:
        return False


def _text(teile_liste):
    return "\n".join(z for t in teile_liste for z in t.zeilen).rstrip("\n") + "\n"


def _gleich(teil):
    """Woran zwei Zeilen des Kopfs oder zwei, die laden, dieselben sind: ohne Leerraum, klein, mit einer Art
    Anführungszeichen und Schrägstrich."""
    return re.sub(r"\s+", "", " ".join(teil.zeilen)).lower().replace("\\", "/").replace("'", '"')


def einsetzen(text, code, neu):
    """Die Datei nach der Vorlage einer Stufe, Zeilenenden LF; bei neu der Code allein, ebenso, wenn Datei oder Code
    ein Programm ist (das schreibt die Vorlage ganz). Sonst ersetzt jeder Teil des Codes mit Namen den gleichnamigen der
    Datei an seiner Stelle (mit den Kommentaren darüber); ein neuer kommt dazu: eine Konstante vor die erste Funktion
    oder Klasse, eine Funktion oder Klasse hinter die letzte, eine Zeile, die lädt, hinter die letzte. Eine Zeile des
    Kopfs zählt nur, wenn die Datei sie nicht hat. TeilFalsch, wenn Datei oder Code sich nicht zerlegen lassen."""
    code = _norm(code).strip("\n") + "\n"
    if neu:
        return code
    neue = teile(code)
    if ist_programm(code):
        return code
    datei = teile(text)  # lässt sie sich nicht zerlegen, ersetzt sie kein Stück: Der Rest ginge verloren
    if ist_programm(text):
        return code
    da = {(t.art, _gleich(t)) for t in datei if t.art in ("kopf", "import")}
    for t in [t for t in neue if t.art not in ("leer", "kommentar")]:
        if t.art in ("kopf", "import"):
            if (t.art, _gleich(t)) in da:
                continue
            da.add((t.art, _gleich(t)))
            gleiche = [i for i, x in enumerate(datei) if x.art == t.art]
            koepfe = [i for i, x in enumerate(datei) if x.art == "kopf"]
            if gleiche or not koepfe:
                stelle = gleiche[-1] + 1 if gleiche else 0
                datei[stelle:stelle] = [t] if gleiche else [t, Teil("leer", None, [""])]
            else:
                datei[koepfe[-1] + 1:koepfe[-1] + 1] = [Teil("leer", None, [""]), t]
            continue
        alt = next((i for i, x in enumerate(datei) if x.name and x.name.lower() == t.name.lower()), None)
        if alt is not None:
            datei[alt] = t
            continue
        deklarationen = [i for i, x in enumerate(datei) if x.art in ("funktion", "klasse")]
        if t.art == "konstante" and deklarationen:
            datei[deklarationen[0]:deklarationen[0]] = [t, Teil("leer", None, [""])]
        else:
            alle = [i for i, x in enumerate(datei) if x.art in (*DEKLARATION, "import", "kopf")]
            stelle = (deklarationen or alle or [-1])[-1] + 1
            datei[stelle:stelle] = [Teil("leer", None, [""]), t] if stelle else [t]
    return _text(datei)


def _rest(text, namen_, mitnehmen=frozenset()):
    """Die Zeilen der Datei ohne die Teile mit diesen Namen, ohne Kopf und die Zeilen, die laden, und ohne Leerzeilen,
    wie jsteile._rest (mitnehmen gibt es nur in bashteile); None, wenn sie sich nicht zerlegen lässt."""
    klein = {n.lstrip("$").lower() for n in namen_}
    try:
        alle = teile(text)
    except TeilFalsch:
        return None
    return [z for t in alle if not (t.name and t.name.lower() in klein) and t.art not in ("import", "kopf")
            for z in t.zeilen if z.strip()]


def ausserhalb(vorher, nachher, namen_):
    """True, wenn sich zwischen vorher und nachher etwas außerhalb der Teile namen_ geändert hat, wie
    phpteile.ausserhalb: Kopf, die Zeilen, die laden, und Leerzeilen zählen nicht, ein neuer Teil mit einem der Namen
    auch nicht. War die Datei schon ein Programm, ist sie ein Ganzes: False. Lässt sich einer der Texte nicht zerlegen,
    auch: Das zeigen die Tests."""
    if ist_programm(vorher):
        return False
    alt, neu = _rest(vorher, namen_), _rest(nachher, namen_)
    return alt is not None and neu is not None and alt != neu


def maske(text):
    """Der Text mit Leerzeichen statt Kommentaren und Zeichenketten (Zeilenenden bleiben); was in einer Zeichenkette
    Code ist ($(…)), bleibt. TeilFalsch, wenn eine Klammer oder Zeichenkette nicht endet."""
    return _lex(text)[0]


def maske_code(code):
    """Die Maske des Codes einer Vorlage, gleich lang wie code; None, wenn er sich nicht lesen lässt."""
    try:
        return maske(code)
    except TeilFalsch:
        return None


def _ketten(code, gezeigt=False):
    try:
        _, literale, _, _, fragen = _lex(code)
    except TeilFalsch:
        return []
    if not gezeigt:
        return literale
    return [[*k[:-1], k[-1] + ":"] if i in fragen and not k[-1].rstrip().endswith(":") else k
            for i, k in enumerate(literale)]


def zeichenketten(code, gezeigt=False):
    """Jede Zeichenkette des Codes, aus einer mit Werten darin ("… $x …") jedes Stück zwischen den Werten, in ihrer
    Folge; keine, wenn er sich nicht lesen lässt. Mit gezeigt so, wie der Mensch sie liest: Hinter eine Frage setzt
    Read-Host selbst einen Doppelpunkt, also steht „Name:“ aus einem Auftrag in Read-Host 'Name' (Welle S115)."""
    return [s for stuecke in _ketten(code, gezeigt) for s in stuecke if s]


_PLATZ = re.compile(r"\{\d+(?:,-?\d+)?(?::[^{}]*)?\}")


def muster(code):
    """Jede Zeichenkette des Codes als Muster wie selbstpruefung.muster, wie der Mensch sie liest: jeder Wert darin als
    <>, auch {0} für den Operator -f, Leerraum zu einem Leerzeichen."""
    return [" ".join(_PLATZ.sub("<>", "<>".join(stuecke)).split()) for stuecke in _ketten(code, gezeigt=True)]


_LADEN = re.compile(r"""\.\s+\(?\s*(?:Join-Path\s+(?:-Path\s+)?\$PSScriptRoot\s+(?:-ChildPath\s+)?|"""
                    r"""["']?\$PSScriptRoot[/\\])["']?([^"'()\n]+?\.ps1)["']?\s*\)?\s*(?:#.*)?$""", re.I | re.M)


def geladen(text):
    """Die Dateien, die der Text oben lädt (. "$PSScriptRoot/logik/x.ps1" oder . (Join-Path $PSScriptRoot '…')), als
    Pfade ab dem Ordner der Datei, mit / und in ihrer Folge."""
    try:
        zeilen = [z for t in teile(text) if t.art == "import" for z in t.zeilen]
    except TeilFalsch:
        zeilen = _norm(text).split("\n")
    return [m.group(1).replace("\\", "/").strip() for m in (_LADEN.match(z.strip()) for z in zeilen) if m]


# --- Was PowerShell selbst sagt -------------------------------------------------------------------------------------

def pwsh():
    """Der Pfad von pwsh; TeilFalsch, wenn es fehlt."""
    gefunden = shutil.which("pwsh")
    if not gefunden:
        raise TeilFalsch("PowerShell 7 fehlt: pwsh ist nicht im PATH")
    return gefunden


def umgebung(**mehr):
    """Die Umgebung für einen Lauf von pwsh: ohne Farben in der Ausgabe (NO_COLOR), ohne Meldung an den Hersteller und
    ohne die Suche nach einer neuen Fassung."""
    return {**os.environ, "NO_COLOR": "1", "POWERSHELL_TELEMETRY_OPTOUT": "1", "POWERSHELL_UPDATECHECK": "Off", **mehr}


def prozess(befehl, eingabe=None, frist=FRIST_S, dazu=None, **mehr):
    """Ein Lauf von pwsh mit Text in UTF-8, ohne Fenster unter Windows; dazu sind Umgebungsvariablen nur für ihn. OSError
    und TimeoutExpired gehen weiter."""
    lauf = subprocess.run(befehl, input=None if eingabe is None else eingabe.encode("utf-8"), capture_output=True,
                          timeout=frist, env=umgebung(**(dazu or {})), check=False,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), **mehr)
    return lauf.returncode, _norm(lauf.stdout.decode("utf-8", "replace")), _norm(lauf.stderr.decode("utf-8", "replace"))


@lru_cache(maxsize=256)
def _pruefer(auftrag):
    """Was pwsh/pwshpruefer.ps1 zu einem Auftrag (JSON als Text) sagt, als dict; TeilFalsch ohne pwsh oder bei einem
    Abbruch."""
    try:
        code, aus, fehler = prozess([pwsh(), "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(HELFER)], auftrag)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise TeilFalsch(f"der Prüfer in PowerShell lief nicht: {e}") from None
    try:
        return json.loads(aus)
    except ValueError:
        raise TeilFalsch(f"der Prüfer in PowerShell scheiterte (Code {code}): "
                         f"{' '.join((fehler or aus).split())[:300]}") from None


def pruefe(text, **mehr):
    """Der Bericht des Prüfers zu einem Text: syntax ([{zeile, meldung}]) und befunde; mehr geht mit in den Auftrag."""
    return _pruefer(json.dumps({"art": "pruefe", "text": _norm(text), **mehr}, ensure_ascii=False, sort_keys=True))


def fremdes(texte):
    """Was ein Programm aus diesen Dateien mehr anfasst als den Menschen am Terminal und seine eigenen Dateien: Befehle,
    Typen, Umgebungsvariablen und feste Pfade, dazu, was nur in einem echten Fenster geht; leer, wenn nichts (Welle S117,
    Kit-BL-752)."""
    return _pruefer(json.dumps({"art": "fremdes", "texte": [_norm(t) for t in texte]}, ensure_ascii=False))["fremdes"]


def syntaxfehler(code):
    """Der erste Syntaxfehler eines Codes nach dem Parser von PowerShell in einer Zeile: Zeile <n>: <Fehler> (in: <die
    Zeile des Codes>); None, wenn er passt. Ohne pwsh der Satz, dass es fehlt."""
    try:
        syntax = pruefe(code, nur="syntax")["syntax"]
    except TeilFalsch as e:
        return str(e)
    if not syntax:
        return None
    zeilen, nummer = _norm(code).split("\n"), syntax[0]["zeile"]
    zeile = zeilen[nummer - 1].strip() if 0 < nummer <= len(zeilen) else ""
    return f"Zeile {nummer}: {syntax[0]['meldung']}" + (f" (in: {zeile[:100]})" if zeile else "")


@lru_cache(maxsize=1)
def eingebaute():
    """Die Namen der Befehle, die PowerShell selbst mitbringt, klein geschrieben, als Menge; ohne pwsh leer."""
    try:
        return frozenset(n.lower() for n in _pruefer(json.dumps({"art": "befehle"}))["befehle"])
    except (TeilFalsch, KeyError):
        return frozenset()


def vorbereitung(wurzel, testordner="tests"):
    """Was einem Projekt in PowerShell fehlt, damit die Werkbank baut, als Satz; leer, wenn nichts fehlt: pwsh im PATH
    und die Brücke von pytest zu PowerShell unter dem Testordner. Die Brücke legt install -Lokal an."""
    wurzel, fehlt = Path(wurzel), []
    if not shutil.which("pwsh"):
        fehlt.append("PowerShell 7 (pwsh)")
    fehlt += [f"{testordner}/{n}" for n in BRUECKE if not (wurzel / testordner / n).is_file()]
    if not fehlt:
        return ""
    return ("im Projekt in PowerShell fehlt " + ", ".join(fehlt)
            + "; install -Lokal oder -Update legt die Brücke an (Kit-BL-387)")
