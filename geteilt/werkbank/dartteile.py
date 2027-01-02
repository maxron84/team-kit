"""Die Teile einer Datei in Dart (Skizze H, Welle S92, Kit-BL-396): was in Python die Namen oberster Ebene sind.

`plan` setzt die Vorlagen einer Kaskade in einer Wegwerf-Kopie ein, `bau` die einer Stufe ins Projekt. In Python geht
das über den Syntaxbaum, in Bash über Regeln (bashteile), in JavaScript über einen kleinen Lexer (jsteile), in PHP über
den Tokenizer von PHP (phpteile). Für Dart zerlegt wieder ein kleiner Lexer die Datei in ihre Deklarationen oberster
Ebene. Er kennt Zeichenketten in allen Formen (einfach, dreifach, roh mit r, mit $name und ${…}, auch ineinander) und
Kommentare, auch geschachtelte, so dass Klammern darin nicht zählen. Die Regeln, die die Vorgaben an das Modell nennen:

- Ein Teil ist eine Deklaration oberster Ebene: eine Funktion (auch get und set), eine Klasse (class, enum, mixin,
  extension, extension type, typedef) oder ein Wert (const, final, var, late oder ein Typ davor) mit genau einem Namen.
  Sein Name ist der deklarierte; set x heißt x=, eine extension ohne Namen heißt „extension on <Typ>“.
- Eine Deklaration endet mit der Klammer, die ihren Rumpf schließt, sonst mit dem ersten ; auf oberster Ebene.
- Kommentare direkt über einem Teil (ohne Leerzeile dazwischen) und Annotationen (@…) gehören zu ihm.
- import, export, part und library stehen oben; ein import im Code einer Stufe kommt zu den anderen: erst dart:, dann
  package:, dann die eigenen Dateien, in jedem Block nach dem Alphabet. Lädt die Datei die Adresse schon, bleibt es
  bei einem import mit den Namen beider.
- Ein StatefulWidget und sein State sind zwei Teile, die zusammengehören: Ein neuer State steht direkt hinter seinem
  Widget, und wer das Widget ändern darf, darf auch seinen State ändern (ausserhalb).
- Jede Deklaration steht allein in ihren Zeilen.
"""
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

FRIST_S = 60
DEKLARATION = ("funktion", "klasse", "konstante")
_N = r"(?:[^\W\d]|\$)[\w$]*"  # ein Name; auch mit Umlaut, den dart selbst ablehnt (syntaxfehler sagt es)
_NAME = re.compile(_N)
_STUECK = re.compile(r"""//[^\n]*|/\*|(?:(?<![\w$])r)?(?:'''|\"\"\"|'|")|[(\[{)\]}]""")
_ENDE = {q: re.compile(rf"{re.escape(q)}|\\|\$(?=[A-Za-z_{{])" + ("" if len(q) == 3 else r"|\n"))
         for q in ("'", '"', "'''", '"""')}
_ESC = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v"}
_PAARE = {"(": ")", "[": "]", "{": "}"}


class TeilFalsch(Exception):
    """Eine Datei oder ein Code lässt sich nicht in seine Teile zerlegen oder einsetzen; der Text nennt den Grund."""


@dataclass
class Teil:
    """Ein Abschnitt der Datei in seiner Folge: art leer (Leerzeilen), kommentar (ohne Teil darunter), import (auch
    export, part, library), funktion, klasse, konstante oder anweisung (eine Deklaration mit mehreren Namen und was
    sonst dasteht); name bei funktion, klasse und konstante; zeilen ohne Zeilenende."""
    art: str
    name: str | None = None
    zeilen: list = field(default_factory=list)


# --- Der Lexer --------------------------------------------------------------------------------------------------------

def _koche(roh):
    """Der Wert einer Zeichenkette aus ihrem Text zwischen den Anführungszeichen: die Escapes von Dart aufgelöst."""
    def ein(m):
        hexa = m.group(1) or m.group(2) or m.group(3)
        if hexa:
            return chr(int(hexa, 16)) if int(hexa, 16) < 0x110000 else m.group()
        return _ESC.get(m.group(4), m.group(4))
    return re.sub(r"\\(?:u\{([0-9A-Fa-f]{1,6})\}|u([0-9A-Fa-f]{4})|x([0-9A-Fa-f]{2})|(.))", ein, roh, flags=re.S)


class _Lexer:
    """Geht den Text einmal durch: maske ist der Text mit Leerzeichen statt Kommentaren und Zeichenketten (Zeilenenden
    bleiben, damit Zeilen und Stellen gleich bleiben); der Code in ${…} und der Name hinter $ bleiben stehen. ohne ist
    der Text mit Leerzeichen nur statt Kommentaren. literale je Zeichenkette (Anfang, Ende, Stücke), die Stücke sind
    der Text zwischen den Werten."""

    def __init__(self, text):
        self.text = text
        self.maske = list(text)
        self.ohne = list(text)
        self.literale = []
        i = 0
        if text.startswith("#!"):  # die erste Zeile eines Skripts
            i = text.find("\n") if "\n" in text else len(text)
            self._leeren(0, i, kommentar=True)
        self._code(i, None)

    def _leeren(self, von, bis, kommentar=False):
        for k in range(von, bis):
            if self.maske[k] != "\n":
                self.maske[k] = " "
                if kommentar:
                    self.ohne[k] = " "

    def _zeile(self, i):
        return self.text.count("\n", 0, i) + 1

    def _kette(self, i, art):
        """Eine Zeichenkette ab i; liefert die Stelle dahinter."""
        text, roh, q = self.text, art[0] == "r", art.lstrip("r")
        stuecke, stueck, k = [], [], i + len(art)
        if len(q) == 3 and (m := re.compile(r"[ \t]*\n").match(text, k)):
            k = m.end()  # der Rest der ersten Zeile zählt nicht zum Text
        self._leeren(i, k)
        while True:
            m = _ENDE[q].search(text, k)
            if not m or m.group() == "\n":
                wo = "endet nicht" if len(q) == 3 else "endet nicht in ihrer Zeile"
                raise TeilFalsch(f"Zeile {self._zeile(i)}: eine Zeichenkette mit {q} {wo}")
            von = m.start()
            if m.group() == q:
                stueck.append(text[k:von])
                self._leeren(k, m.end())
                stuecke.append("".join(stueck))
                self.literale.append((i, m.end(), stuecke if roh else [_koche(s) for s in stuecke]))
                return m.end()
            if roh:
                stueck.append(text[k:von + 1])
                self._leeren(k, von + 1)
                k = von + 1
                continue
            if m.group() == "\\":
                stueck.append(text[k:von + 2])
                self._leeren(k, von + 2)
                k = von + 2
                continue
            # $name oder ${…}: der Wert bleibt in der Maske stehen
            stueck.append(text[k:von])
            stuecke.append("".join(stueck))
            stueck = []
            self._leeren(k, von + 1)
            if text[von + 1] == "{":
                self._leeren(von + 1, von + 2)
                ende = self._code(von + 2, von)
                self._leeren(ende, ende + 1)
                k = ende + 1
            else:
                k = re.compile(r"[A-Za-z_]\w*", re.ASCII).match(text, von + 1).end()

    def _kommentar(self, i):
        """Ein Kommentar /* ab i, in Dart auch geschachtelt; liefert die Stelle dahinter."""
        tief, k = 0, i
        while (m := re.compile(r"/\*|\*/").search(self.text, k)):
            tief, k = tief + (1 if m.group() == "/*" else -1), m.end()
            if not tief:
                return k
        raise TeilFalsch(f"Zeile {self._zeile(i)}: ein Kommentar /* endet nicht")

    def _code(self, i, wert):
        """Lext Code ab i. Mit wert (der Stelle des $ in einer Zeichenkette) endet er an der } auf Tiefe 0 und liefert
        ihre Stelle; sonst am Ende des Texts."""
        text, offen = self.text, []
        while (m := _STUECK.search(text, i)):
            art, von, i = m.group(), m.start(), m.end()
            if art.startswith("//"):
                self._leeren(von, i, kommentar=True)
            elif art == "/*":
                i = self._kommentar(von)
                self._leeren(von, i, kommentar=True)
            elif art[-1] in "'\"":
                i = self._kette(von, art)
            elif art in _PAARE:
                offen.append(_PAARE[art])
            elif art == "}" and wert is not None and not offen:
                return von
            elif not offen or offen.pop() != art:
                raise TeilFalsch(f"Zeile {self._zeile(von)}: {art} schließt nichts")
        if wert is not None:
            raise TeilFalsch(f"Zeile {self._zeile(wert)}: ein ${{ in einer Zeichenkette endet nicht")
        return len(text)


@lru_cache(maxsize=64)
def _lex(text):
    """(Maske, Zeichenketten, Text ohne Kommentare) eines Texts mit Zeilenenden LF, siehe _Lexer."""
    lexer = _Lexer(text)
    return "".join(lexer.maske), tuple(lexer.literale), "".join(lexer.ohne)


def _zu(maske, auf):
    """Die Stelle der Klammer, die die an auf schließt; TeilFalsch, wenn keine."""
    tief = 0
    for m in re.compile(r"[(\[{)\]}]").finditer(maske, auf):
        tief += 1 if m.group() in _PAARE else -1
        if not tief:
            return m.start()
    raise TeilFalsch(f"Zeile {maske.count(chr(10), 0, auf) + 1}: die Klammer {maske[auf]} schließt nie")


def _typen(maske, i):
    """Die Stelle hinter dem > zu dem < an i, wenn dazwischen nur Typen stehen (List<int>, Map<String, void
    Function(int)>); sonst -1: Dann ist < ein Vergleich."""
    tief = 0
    while i < len(maske):
        c = maske[i]
        if c == "<":
            tief += 1
        elif c == ">":
            tief -= 1
            if not tief:
                return i + 1
        elif c in _PAARE:
            i = _zu(maske, i)
        elif not (c.isalnum() or c in "_$ \t\n.,?@"):
            return -1
        i += 1
    return -1


# --- Deklarationen oberster Ebene -------------------------------------------------------------------------------------

def _anweisungen(maske):
    """Die Deklarationen oberster Ebene als (Anfang, Ende) in der Maske; TeilFalsch, wenn eine nicht endet."""
    n, i, raus, halt = len(maske), 0, [], re.compile(r"[(\[{;=]")
    while True:
        while i < n and (maske[i].isspace() or maske[i] in ";\ufeff"):
            i += 1
        if i >= n:
            return raus
        anfang, wert = i, False  # wert: Auf oberster Ebene kam schon ein = oder =>, eine { ist dann kein Rumpf
        while True:
            m = halt.search(maske, i)
            if not m:
                zeile = maske.count("\n", 0, anfang) + 1
                raise TeilFalsch(f"Zeile {zeile}: die Deklaration oberster Ebene endet nicht (; oder der Rumpf fehlt)")
            i = m.end()
            if m.group() == ";":
                break
            if m.group() == "=":
                wert = True
                continue
            i = _zu(maske, m.start()) + 1
            if m.group() == "{" and not wert:
                break
        raus.append((anfang, i))


_ANNOTATION = re.compile(rf"@\s*{_N}(?:\s*\.\s*{_N})*")
_KLASSE = re.compile(rf"(?:(?:abstract|base|final|interface|sealed|mixin|augment)\s+)*class\s+(?P<c>{_N})"
                     rf"|(?:base\s+)?mixin\s+(?P<m>{_N})|enum\s+(?P<e>{_N})"
                     rf"|extension\s+type\s+(?:const\s+)?(?P<t>{_N})"
                     rf"|extension\s+(?!on\s+[\w$(])(?P<x>{_N})(?=\s*(?:<|on\b))")
_OHNE_NAMEN = re.compile(r"extension\s*(?:<[^{]*?>)?\s*on\s+(?P<typ>[^{]+?)\s*\{")
_DIREKTIVE = re.compile(r"(?:import|export|part(?:\s+of)?)\s*['\"]|part\s+of\s+[\w$.]+\s*;|library\s*(?:[\w$.]+\s*)?;")
_DAVOR = frozenset({"external", "static", "late", "final", "const", "var", "covariant", "abstract", "augment"})
_STATE = re.compile(rf"\bextends\s+State\s*<\s*(?P<widget>{_N})\b")


def _hinter_annotationen(maske, i):
    """Die Stelle hinter den Annotationen (@override, @Deprecated(…)) und dem Leerraum ab i."""
    while True:
        while i < len(maske) and maske[i].isspace():
            i += 1
        m = _ANNOTATION.match(maske, i)
        if not m:
            return i
        i = m.end()
        if maske[i:i + 1] == "<" and _typen(maske, i) > 0:
            i = _typen(maske, i)
        if maske[i:i + 1] == "(":  # nur ohne Leerraum davor: sonst beginnt hier ein Record
            i = _zu(maske, i) + 1


def _mehrere(maske, i, ende):
    """Ob ab i, hinter dem Namen eines Werts, ein Komma auf oberster Ebene steht: int a = 1, b = 2;"""
    while i < ende:
        c = maske[i]
        if c in _PAARE:
            i = _zu(maske, i)
        elif c == "<" and _typen(maske, i) > 0:
            i = _typen(maske, i) - 1
        elif c == ",":
            return True
        i += 1
    return False


def _kopf(maske, i, ende):
    """(art, name) einer Funktion oder eines Werts nach dem Kopf ab i: Der Name ist das Wort vor der Klammer der
    Parameter oder vor = und ;. Ein Record und void Function(…) sind Typen davor."""
    name = None
    while i < ende:
        c = maske[i]
        m = _NAME.match(maske, i)
        if m:
            wort, i = m.group(), m.end()
            folgt = re.compile(rf"\s+({_N})\s*(?=[({{=;]|async\b|sync\b)").match(maske, i)
            if wort in ("get", "set") and folgt:
                return "funktion", folgt.group(1) + ("=" if wort == "set" else "")
            if wort not in _DAVOR:
                name = wort
        elif c == "<":
            i = _typen(maske, i)
            if i < 0:
                return "anweisung", None
        elif c == "(":
            if name not in (None, "Function"):
                return "funktion", name
            i, name = _zu(maske, i) + 1, None
        elif c in "=;":
            if name is None or _mehrere(maske, i, ende):
                return "anweisung", None
            return "konstante", name
        elif c.isspace() or c in ".?":
            i += 1
        else:
            break
    return "anweisung", None


def _art(maske, text, anfang, ende):
    """(art, name) einer Deklaration."""
    i = _hinter_annotationen(maske, anfang)
    if _DIREKTIVE.match(text, i):
        return "import", None
    m = _KLASSE.match(maske, i)
    if m:
        return "klasse", next(g for g in m.groups() if g)
    m = _OHNE_NAMEN.match(maske, i)
    if m:
        return "klasse", "extension on " + " ".join(m["typ"].split())
    if re.compile(r"typedef\s").match(maske, i):  # auch in der alten Form: typedef void Rueckruf(int a);
        return "klasse", _kopf(maske, i + len("typedef"), ende)[1]
    return _kopf(maske, i, ende)


def _zerlege(text):
    """Die Teile in ihrer Folge (siehe oben)."""
    text = text.replace("\r\n", "\n")
    maske = _lex(text)[0]
    zeilen, maske_zeilen = text.split("\n"), maske.split("\n")
    stuecke, zeile, stelle = [], 0, 0  # (erste Zeile, letzte Zeile, art, name)
    for anfang, ende in _anweisungen(maske):
        zeile += maske.count("\n", stelle, anfang)
        erste, letzte = zeile, zeile + maske.count("\n", anfang, ende - 1)
        zeile, stelle = letzte, ende - 1
        art, name = _art(maske, text, anfang, ende)
        if stuecke and erste <= stuecke[-1][1]:
            if stuecke[-1][2] == "import" and art == "import":
                stuecke[-1] = (stuecke[-1][0], max(stuecke[-1][1], letzte), "import", None)
                continue
            raise TeilFalsch(f"Zeile {erste + 1}: zwei Deklarationen oberster Ebene in einer Zeile; jede steht allein "
                             "in ihren Zeilen")
        stuecke.append((erste, letzte, art, name))
    raus, zeile = [], 0
    for erste, letzte, art, name in stuecke:
        # Kommentare direkt darüber gehören zum Teil
        oben = erste
        while oben > zeile and zeilen[oben - 1].strip() and not maske_zeilen[oben - 1].strip():
            oben -= 1
        _zwischen(raus, zeilen[zeile:oben], maske_zeilen[zeile:oben])
        raus.append(Teil(art, name, zeilen[oben:letzte + 1]))
        zeile = letzte + 1
    _zwischen(raus, zeilen[zeile:], maske_zeilen[zeile:])
    if raus and raus[-1].art == "leer" and raus[-1].zeilen == [""]:
        raus.pop()  # das Zeilenende am Schluss
    return raus


def _zwischen(raus, zeilen, maske_zeilen):
    """Was zwischen zwei Deklarationen steht: Leerzeilen als leer, Kommentare ohne Teil darunter als kommentar."""
    for z, m in zip(zeilen, maske_zeilen):
        art = "leer" if not z.strip() else ("kommentar" if not m.strip() else "anweisung")
        if raus and raus[-1].art == art and art != "anweisung" and raus[-1].name is None:
            raus[-1].zeilen.append(z)
        else:
            raus.append(Teil(art, None, [z]))


# --- Die Schnittstelle wie phpteile -----------------------------------------------------------------------------------

def teile(text):
    """Die Teile der Datei in ihrer Folge (siehe oben); TeilFalsch, wenn sie sich nicht zerlegen lässt."""
    return _zerlege(text)


def namen(text):
    """Die Namen der Funktionen, Klassen und Werte oberster Ebene in ihrer Folge."""
    return [t.name for t in teile(text) if t.name]


def code_namen(code):
    """Die Namen der Teile eines Codes in ihrer Folge, jeder einmal; leer, wenn er sich nicht zerlegen lässt."""
    try:
        return list(dict.fromkeys(t.name for t in teile(code) if t.name))
    except TeilFalsch:
        return []


def staaten(text):
    """Je StatefulWidget der Datei sein State: {Name des Widgets: Name der Klasse extends State<…>}; leer, wenn sie
    sich nicht zerlegen lässt."""
    raus = {}
    try:
        for t in teile(text):
            if t.art == "klasse" and (m := _STATE.search(_lex("\n".join(t.zeilen))[0])):
                raus[m["widget"]] = t.name
    except TeilFalsch:
        return {}
    return raus


def _text(teile_liste):
    return "\n".join(z for t in teile_liste for z in t.zeilen).rstrip("\n") + "\n"


# --- import -----------------------------------------------------------------------------------------------------------

_ADRESSE = re.compile(r"(?<![\w$])(?P<art>import|export|part)\s*(?:of\s*)?(?P<q>['\"])(?P<uri>[^'\"\n]*)(?P=q)"
                      r"(?P<rest>[^;]*);")
_REST = re.compile(rf"\s*(?:as\s+(?P<als>{_N}))?\s*(?:(?P<art>show|hide)\s+(?P<namen>[\w$,\s]+?))?\s*")


def _adressen(text):
    """Die import, export und part eines Texts als Treffer von _ADRESSE, ohne die in Kommentaren und Zeichenketten."""
    try:
        code = _lex(text)[0]
    except TeilFalsch:  # den Syntaxfehler zeigt der Aufrufer
        code = text
    return [m for m in _ADRESSE.finditer(text) if code[m.start()] == text[m.start()]]


def _rang(teil):
    """(Gruppe, Adresse) eines Teils import: 0 library, 1 dart:, 2 package:, 3 eigene Dateien, 4 export, 5 part."""
    m = next(iter(_adressen("\n".join(teil.zeilen))), None)
    if not m:
        return 0, ""
    if m["art"] != "import":
        return (4 if m["art"] == "export" else 5), m["uri"]
    return (1 if m["uri"].startswith("dart:") else 2 if m["uri"].startswith("package:") else 3), m["uri"]


def _auswahl(rest):
    """(Name hinter as, show oder hide, Namen dahinter) eines import; ohne beides hide ohne Namen. None, wenn sonst
    etwas dasteht, etwa ein if."""
    m = _REST.fullmatch(rest)
    return m and (m["als"], m["art"] or "hide", [n.strip() for n in (m["namen"] or "").split(",") if n.strip()])


def _vereint(alt, neu):
    """Der Teil, der alles lädt, was alt und neu laden, wenn beide dieselbe Adresse unter demselben Namen nennen; None,
    wenn beide stehen bleiben."""
    text, code = "\n".join(alt.zeilen), "\n".join(neu.zeilen)
    alte, neue = _adressen(text), _adressen(code)
    if len(alte) != 1 or len(neue) != 1:
        return None
    a, n = alte[0], neue[0]
    if (a["art"], a["uri"]) != (n["art"], n["uri"]):
        return None
    if a["rest"].split() == n["rest"].split():
        return alt
    eins, zwei = _auswahl(a["rest"]), _auswahl(n["rest"])
    if not eins or not zwei or eins[0] != zwei[0]:
        return None
    (als, art, da), (_, art_neu, dazu) = eins, zwei
    if art == art_neu == "show":
        liste = [*da, *(x for x in dazu if x not in da)]
    elif art == "show":  # neu lädt alles außer dazu, und davon bringt alt einen Teil
        art, liste = "hide", [x for x in dazu if x not in da]
    else:  # weg bleibt nur, was keiner von beiden lädt
        liste = [x for x in da if (x in dazu) == (art_neu == "hide")]
    if (art, liste) == eins[1:]:
        return alt
    kopf = f"{a['art']} '{a['uri']}'" + (f" as {als}" if als else "") + (f" {art} {', '.join(liste)}" if liste else "")
    return Teil("import", None, (text[:a.start()] + kopf + ";" + text[a.end():]).split("\n"))


def _import_dazu(datei, t):
    """Setzt den Teil import t in die Liste datei ein (siehe oben)."""
    for i, x in enumerate(datei):
        beide = _vereint(x, t) if x.art == "import" else None
        if beide is not None:
            datei[i] = beide
            return
    rang, leer = _rang(t), Teil("leer", None, [""])
    da = [(i, _rang(x)) for i, x in enumerate(datei) if x.art == "import"]
    gleiche = [(i, r) for i, r in da if r[0] == rang[0]]
    kleinere = [i for i, r in da if r[0] < rang[0]]
    if gleiche:
        stelle = next((i for i, r in gleiche if r[1] > rang[1]), gleiche[-1][0] + 1)
        neu = [t]
    elif kleinere:
        stelle, neu = kleinere[-1] + 1, [leer, t]
    elif da:
        stelle, neu = da[0][0], [t, leer]
    else:  # hinter den Kommentar, der oben allein steht
        stelle = next((i for i, x in enumerate(datei) if x.art not in ("kommentar", "leer")), len(datei))
        neu = [t, leer]
    if da and stelle == da[0][0]:  # ein Kommentar über dem ersten import gilt der Datei: Er bleibt oben
        erster = datei[stelle].zeilen
        code = _lex("\n".join(erster))[0].split("\n")
        k = next(k for k, z in enumerate(code) if z.strip())
        neu[0], datei[stelle] = Teil("import", None, erster[:k] + t.zeilen), Teil("import", None, erster[k:])
    datei[stelle:stelle] = neu


MATERIAL_ALT, MATERIAL = "package:flutter/material.dart", "package:material_ui/material_ui.dart"


def importe_richten(text):
    """Der Text mit dem Material-Paket von heute: Das Modell kennt aus seinem Training nur
    import 'package:flutter/material.dart';, und beide nebeneinander gehen nicht, denn ihre Klassen heißen gleich und
    sind doch verschiedene. Jeder solche import wird einer von MATERIAL ohne show und hide (sonst fehlte, was der andere
    brachte); as bleibt, denn der Code nennt den Namen davor. Steht der neue schon da, fällt der alte weg, und der neue
    verliert show und hide. Ein Text ohne den alten kommt unverändert zurück."""
    ganz = text.replace("\r\n", "\n")
    beide = [m for m in _adressen(ganz) if m["art"] == "import" and m["uri"] in (MATERIAL_ALT, MATERIAL)]
    if all(m["uri"] == MATERIAL for m in beide):
        return text

    def als(m):
        name = re.search(rf"\bas\s+({_N})", m["rest"])
        return f" as {name.group(1)}" if name else ""

    da, raus, k = set(), [], 0
    # Bleibt einer von MATERIAL, dann an seiner Stelle: Er steht schon dort, wo er hingehört
    neue = {als(m) for m in beide if m["uri"] == MATERIAL}
    for m in beide:
        raus.append(ganz[k:m.start()])
        k = m.end()
        if als(m) not in da and (m["uri"] == MATERIAL or als(m) not in neue):
            da.add(als(m))
            raus.append(f"import '{MATERIAL}'{als(m)};")
            continue
        davor = "".join(raus)
        zeile = davor[davor.rfind("\n") + 1:]
        rest = re.compile(r"[ \t]*(?:\n|\Z)").match(ganz, k)
        if zeile.strip() or not rest:  # die Zeile trägt noch etwas anderes
            continue
        raus, k = [davor[:len(davor) - len(zeile)]], rest.end()
        if (not raus[0] or raus[0].endswith("\n\n")) and ganz[k:k + 1] == "\n":
            k += 1  # der import stand allein in seinem Block: Eine der beiden Leerzeilen geht mit
    return "".join(raus) + ganz[k:]


# --- einsetzen und vergleichen ----------------------------------------------------------------------------------------

def einsetzen(text, code, neu):
    """Die Datei nach der Vorlage einer Stufe, Zeilenenden LF; bei neu der Code allein. Sonst ersetzt jeder Teil des
    Codes mit Namen den gleichnamigen der Datei an seiner Stelle (mit den Kommentaren darüber); ein neuer kommt dazu:
    ein Wert vor die erste Funktion oder Klasse, eine Funktion oder Klasse hinter die letzte, ein import zu den anderen
    (siehe oben). Ein State ersetzt den seines Widgets, auch wenn er jetzt anders heißt, und ein neuer steht direkt
    hinter seinem Widget; wird das Widget ein anderes als ein StatefulWidget, geht sein State mit. TeilFalsch, wenn
    Datei oder Code sich nicht zerlegen lassen oder der Code eine Deklaration mit mehreren Namen trägt."""
    code = code.replace("\r\n", "\n").strip("\n") + "\n"
    if neu:
        return code
    datei = teile(text)
    neue = [t for t in teile(code) if t.art not in ("leer", "kommentar")]
    fremd = [t for t in neue if t.art == "anweisung"]
    if fremd:
        raise TeilFalsch("jeder Wert oberster Ebene bekommt seine eigene Deklaration mit einem Namen, hier: "
                         + fremd[0].zeilen[0].strip()[:80])
    dort, hier = staaten(text), staaten(code)
    widget, namen_neu = {s: w for w, s in hier.items()}, {t.name for t in neue}
    for t in neue:
        if t.art == "import":
            _import_dazu(datei, t)
            continue
        stellen = {x.name: i for i, x in enumerate(datei) if x.name}
        alter = dort.get(widget.get(t.name))
        if t.name in stellen or alter in stellen and alter not in namen_neu:
            datei[stellen[t.name] if t.name in stellen else stellen[alter]] = t
            continue
        bloecke = [i for i, x in enumerate(datei) if x.art in ("funktion", "klasse")]
        if t.art == "konstante" and bloecke:
            datei[bloecke[0]:bloecke[0]] = [t, Teil("leer", None, [""])]
            continue
        if widget.get(t.name) in stellen:
            stelle = stellen[widget[t.name]] + 1
        else:
            alle = [i for i, x in enumerate(datei) if x.art in (*DEKLARATION, "import", "anweisung")]
            stelle = (bloecke or alle or [-1])[-1] + 1
        datei[stelle:stelle] = [Teil("leer", None, [""]), t] if stelle else [t]
    for t in neue:
        if dort.get(t.name) and dort[t.name] not in namen_neu and t.name not in hier \
                and not re.search(r"\bextends\s+StatefulWidget\b", _lex("\n".join(t.zeilen))[0]):
            i = next(i for i, x in enumerate(datei) if x.name == dort[t.name])
            del datei[i - 1 if i and datei[i - 1].art == "leer" else i:i + 1]
    return _text(datei)


def _bringt(teil, lies):
    """Welche Namen ein import mitbringt: hinter as und show, sonst die der Datei des Projekts (lies(uri) gibt ihren
    Text oder None). Leer, wo das Kit es nicht sieht: bei einem Paket, und wenn die Datei etwas ohne Namen mitbringt."""
    adressen = _adressen("\n".join(teil.zeilen))
    rest = _REST.fullmatch(adressen[0]["rest"]) if len(adressen) == 1 and adressen[0]["art"] == "import" else None
    if rest is None:
        return set()
    genannt = set(re.findall(_N, rest["namen"] or ""))
    if rest["als"] or rest["art"] == "show":
        return {rest["als"]} if rest["als"] else genannt
    text = None if ":" in adressen[0]["uri"] else lies(adressen[0]["uri"])
    try:
        if text is None or re.search(r"(?m)^\s*(?:extension|typedef|export|part)\b", _lex(text.replace("\r\n", "\n"))[0]):
            return set()
        return {n for n in namen(text) if not n.startswith("_")} - genannt
    except TeilFalsch:
        return set()


def ohne_tote_importe(vorher, nachher, lies):
    """Welle S134 (Kit-BL-829): nachher ohne jeden import, dessen Namen (_bringt) der Code vorher nutzte und jetzt nicht
    mehr, wie teile.ohne_tote_importe; dart analyze lehnte ihn sonst ab (unused_import)."""
    try:
        alt, neu = teile(vorher), teile(nachher)
        davor, danach = ({*re.findall(_N, _lex("\n".join(z for t in liste if t.art != "import" for z in t.zeilen))[2])}
                         for liste in (alt, neu))
    except TeilFalsch:
        return nachher
    bleiben = []
    for t in neu:
        if t.art == "import" and (bringt := _bringt(t, lies)) & davor and not bringt & danach:
            if not any(x.art == "import" for x in bleiben) and (oben := [z for z in t.zeilen if z.startswith("//")]):
                bleiben.append(Teil("kommentar", None, oben))  # der Kommentar über dem ersten import gilt der Datei
        elif t.art != "leer" or not bleiben or bleiben[-1].art != "leer":
            bleiben.append(t)
    return _text(bleiben) if sum(t.art == "import" for t in bleiben) < sum(t.art == "import" for t in neu) else nachher


def _rest(text, namen_, mitnehmen=frozenset()):
    """Die Zeilen der Datei ohne die Teile mit diesen Namen, ohne import und ohne Leerzeilen, wie jsteile._rest
    (mitnehmen gibt es nur in bashteile); None, wenn sie sich nicht zerlegen lässt."""
    try:
        alle = teile(text)
    except TeilFalsch:
        return None
    return [z for t in alle if not (t.name and t.name in namen_) and t.art != "import" for z in t.zeilen if z.strip()]


def mit_state(namen_, *texte):
    """namen_ und zu jedem StatefulWidget darin sein State aus einem der texte, zu jedem State sein Widget: Der Code
    eines Widgets steht fast ganz in seinem State, und eine Zeile funktion nennt oft nur das Widget."""
    raus = set(namen_)
    for text in texte:
        for widget, state in staaten(text).items():
            if {widget, state} & raus:
                raus |= {widget, state}
    return raus


def ausserhalb(vorher, nachher, namen_):
    """True, wenn sich zwischen vorher und nachher etwas außerhalb der Teile namen_ geändert hat, wie
    phpteile.ausserhalb: import und Leerzeilen zählen nicht, ein neuer Teil mit einem der Namen auch nicht; ein State
    gehört zu seinem Widget (mit_state). Lässt sich einer der Texte nicht zerlegen: False, das zeigen die Tests. Ist
    keiner der namen_ ein Teil der Datei, vorher wie nachher, sagt die Zeile funktion über sie nichts: False. Nennt ein
    Fund eine Seite und eine Funktion der Datei dahinter, dürfte Frank die Seite sonst nicht ändern (wie Kit-BL-635)."""
    namen_ = mit_state(namen_, vorher, nachher)
    try:
        if namen_.isdisjoint([*namen(vorher), *namen(nachher)]):
            return False
    except TeilFalsch:
        return False
    alt, neu = _rest(vorher, namen_), _rest(nachher, namen_)
    return alt is not None and neu is not None and alt != neu


# --- Was dem Projekt fehlt, und was Dart mitbringt --------------------------------------------------------------------

BRUECKE = ("flutterbruecke.py", "flutterbruecke_app.dart", "flutterbruecke_rufe.dart")


def flutter_ordner():
    """Der Ordner von Flutter wie in der Brücke: FLUTTER_ROOT, sonst der von flutter im PATH, sonst
    ~/development/flutter oder ~/flutter; None, wenn keiner da ist. KIT_FREMDES_FLUTTER nennt den Tests des Kits
    einen Ordner, der als nicht da gilt (Welle S99, Kit-BL-685)."""
    gefunden, fremd = shutil.which("flutter"), os.environ.get("KIT_FREMDES_FLUTTER")
    for ort in (os.environ.get("FLUTTER_ROOT"), gefunden and Path(gefunden).resolve().parent.parent,
                Path.home() / "development" / "flutter", Path.home() / "flutter"):
        if ort and str(ort) != fremd and (Path(ort) / "bin" / "cache" / "dart-sdk").is_dir():
            return Path(ort)
    return None


def dart():
    """Das Programm dart: das aus dem Ordner von Flutter (ohne das Skript davor, das auf andere Läufe von flutter
    wartet), sonst das im PATH; None, wenn es fehlt."""
    flutter = flutter_ordner()
    if flutter:
        pfad = flutter / "bin" / "cache" / "dart-sdk" / "bin" / ("dart.exe" if os.name == "nt" else "dart")
        if pfad.is_file():
            return str(pfad)
    return shutil.which("dart")


def vorbereitung(wurzel, testordner="tests"):
    """Was einem Projekt in Flutter fehlt, damit die Werkbank baut (Welle S92), als Satz; leer, wenn nichts fehlt:
    Flutter, die pubspec.yaml und die Brücke von pytest zu Flutter unter dem Testordner. pubspec.yaml und Brücke legt
    install --lokal an."""
    wurzel, fehlt = Path(wurzel), []
    if flutter_ordner() is None:
        fehlt.append("flutter (docs.flutter.dev, ohne root in einen eigenen Ordner)")
    if not (wurzel / "pubspec.yaml").is_file():
        fehlt.append("pubspec.yaml")
    fehlt += [f"{testordner}/{n}" for n in BRUECKE if not (wurzel / testordner / n).is_file()]
    if not fehlt:
        return ""
    return ("im Projekt in Flutter fehlt " + ", ".join(fehlt) + "; install --lokal oder --update legt pubspec.yaml und "
            "die Brücke an (Kit-BL-396)")


_QUELLEN = tuple(f"packages/flutter/lib/src/{o}" for o in (
    "animation", "foundation", "gestures", "painting", "physics", "rendering", "scheduler", "semantics", "services",
    "widgets")) + tuple(f"bin/cache/dart-sdk/lib/{o}" for o in (
        "async", "collection", "convert", "core", "developer", "io", "math", "typed_data")) + (
    "bin/cache/pkg/sky_engine/lib/ui",)
_VOR_KLAMMER = re.compile(r"(?<![\w$])([A-Za-z]\w*)(?=(?:<[^<>()\n]*>)?\()")
_KOMMENTARZEILE = re.compile(r"^[ \t]*//.*$", re.M)  # die Beispiele darin heißen MyApp und HomePage


@lru_cache(maxsize=1)
def eingebaute():
    """Die Namen, die Dart, Flutter und das Material-Paket vor einer Klammer kennen (Text, setState, showDialog,
    where …), als Menge; ohne Flutter leer. Gelesen aus den Quellen, die auf der Maschine liegen (rund 900 Dateien, eine
    halbe Sekunde, einmal je Lauf): Eine feste Liste im Kit wäre mit der nächsten Fassung von Flutter falsch, und plan
    hielte dann einen Namen von Flutter für einen vertippten des Projekts (selbstpruefung.namen_richten)."""
    flutter = flutter_ordner()
    if flutter is None:
        return frozenset()
    speicher = Path(os.environ.get("PUB_CACHE") or Path.home() / ".pub-cache") / "hosted" / "pub.dev"
    orte = [flutter / o for o in _QUELLEN]
    for paket in ("material_ui", "shared_preferences"):
        orte += [p / "lib" for p in sorted(speicher.glob(f"{paket}-[0-9]*"))[-1:]]
    raus = set()
    for ort in orte:
        for p in ort.rglob("*.dart"):
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
                raus.update(_VOR_KLAMMER.findall(_KOMMENTARZEILE.sub("", text)))
            except OSError:
                continue
    return frozenset(raus)


# --- Texte im Code ----------------------------------------------------------------------------------------------------

def _ketten_mit_ort(code):
    """Je Zeichenkette des Codes ihr Anfang und ihre Stücke zwischen den Werten, in ihrer Folge. Stehen zwei
    nebeneinander, sind sie für Dart eine ('Bitte einen ' 'Text eingeben.'), auch über Zeilen."""
    try:
        maske_, literale, _ = _lex(code.replace("\r\n", "\n"))
    except TeilFalsch:
        return []
    raus, ende, letzte = [], -1, None  # letzte: die Zeichenkette, die an ende endet; eine in ihrem ${…} steht für sich
    for von, bis, stuecke in sorted(literale):
        if von < ende:
            raus.append((von, list(stuecke)))
            continue
        if letzte is not None and not maske_[ende:von].strip():
            letzte[-1:] = [letzte[-1] + stuecke[0], *stuecke[1:]]
        else:
            letzte = list(stuecke)
            raus.append((von, letzte))
        ende = bis
    return raus


def _ketten(code):
    """Nur die Stücke aus _ketten_mit_ort."""
    return [stuecke for _, stuecke in _ketten_mit_ort(code)]


def zeichenketten(code):
    """Jede Zeichenkette des Codes, aus einer mit Werten darin ('… $x …') jedes Stück zwischen den Werten, in ihrer
    Folge; ein Code, der sich nicht lexen lässt, hat keine."""
    return [s for k in _ketten(code) for s in ([s for s in k if s] or k[:1])]


def muster(code):
    """Jede Zeichenkette des Codes als Muster wie selbstpruefung.muster: jeder Wert darin ($x, ${…}) als <>, Leerraum
    zu einem Leerzeichen. So steht „<> Einträge“ in '${liste.length} Einträge'."""
    return [" ".join("<>".join(k).split()) for k in _ketten(code)]


_WOFUER = re.compile(r"([A-Za-z_]\w*)(?:<[^<>()]*>)?\s*[:(]\s*(?:const\s+)?$")


def beschriftungen(code):
    """Was auf dem Bildschirm stehen kann: je Zeichenkette mit einem Buchstaben, in ihrer Folge und jede einmal, ihr
    Muster (muster) und der Name davor, der sagt, wofür sie da ist (labelText, tooltip, Text …), sonst "". Ein ValueKey
    steht als #name da, wie ihn die Brücke nennt; die Adressen der Importe fehlen."""
    raus, ketten = {}, _ketten_mit_ort(code)
    m = _lex(code.replace("\r\n", "\n"))[0] if ketten else ""
    for von, stuecke in ketten:
        text, davor = " ".join("<>".join(stuecke).split()), m[max(0, von - 80):von]
        if not re.search(r"[^\W\d_]", text) or re.search(r"\b(?:import|export|part(?:\s+of)?)\s*$", davor):
            continue
        name = _WOFUER.search(davor)
        wofuer = name.group(1) if name else ""
        raus.setdefault(*(("#" + text, "") if wofuer in ("Key", "ValueKey") else (text, wofuer)))
    return list(raus.items())


def maske(text):
    """Der Text mit Leerzeichen statt Kommentaren und Zeichenketten (Zeilenenden bleiben, der Code in ${…} und der
    Name hinter $ bleiben stehen), gleich lang; TeilFalsch, wenn er sich nicht lexen lässt. Für dartguete."""
    return _lex(text.replace("\r\n", "\n"))[0]


def maske_code(code):
    """Die Maske (maske) des Codes einer Vorlage, gleich lang wie code; None, wenn er sich nicht lexen lässt oder
    Zeilenenden CRLF hat."""
    try:
        m = maske(code)
    except TeilFalsch:
        return None
    return m if len(m) == len(code) else None


# --- Fehler, die verschwinden -----------------------------------------------------------------------------------------

# Mit diesen Arten rechnet niemand (Object steht für catch ohne on): Wer sie fängt und mit einem leeren Wert
# weitermacht, verschluckt den Fehler. Alle anderen (FormatException, ArgumentError, StateError …) sagen, dass eine
# Eingabe nicht passt, und ein leerer Wert ist dann eine Antwort.
UNERWARTET = {"Object", "dynamic", "Exception", "Error", "TypeError", "NoSuchMethodError", "AssertionError",
              "PlatformException", "MissingPluginException", "FileSystemException", "PathAccessException",
              "IOException", "SocketException", "HttpException", "ClientException", "TimeoutException",
              "OutOfMemoryError", "StackOverflowError"}
_LAEDT = re.compile(r"\bawait\b|\bjsonDecode\b|\bjson\s*\.\s*decode\b|\bSharedPreferences\w*\b|\breadAs\w+"
                    r"|\b(?:File|Directory)\s*\(|\brootBundle\b")
_FANG = re.compile(rf"\s*(?:(?P<on>on)\s+(?P<typ>[\w$.]+)(?:<[^{{}}]*?>)?\s*)?"
                   rf"(?P<catch>catch\s*\(\s*{_N}\s*(?:,\s*{_N}\s*)?\)\s*)?(?=\{{)")
_FUTURE = re.compile(r"(?:\.\s*(?:catchError|onError)\s*(?:<\s*(?P<typ>[\w$.]+)[^>]*>)?\s*\(|\bonError\s*:)"
                     r"\s*\([^()]*\)\s*(?:async\s*)?(?P<art>\{|=>)")
_LEER = (r"(?:const\s+)?(?:<[^;=]*?>\s*)?(?:\[\s*\]|\{\s*\})|(?P<q>['\"])(?P=q)"
         r"|(?:List|Map|Set)\b(?:<[^;=]*?>)?(?:\.empty\s*\([^()]*\)|\s*\(\s*\))")
_NICHTS = r"|(?P<nichts>null|false|0|0\.0|-1)"
_DRUCK = re.compile(r"(?:\w+\s*\.\s*)?(?:print|debugPrint|debugPrintStack|log)\s*\(.*\)|std(?:out|err)\s*\..*", re.S)
_ZIEL = rf"(?:return\b|(?:[\w$]+\s*\.\s*)*(?P<ziel>{_N})\s*=(?!=))\s*"
_SETSTATE = re.compile(r"setState\s*\(\s*\(\s*\)\s*(?P<art>=>|\{)")
# Ein Merker, der nur sagt, dass gerade nichts läuft (_laedt = false;), sagt nichts von einem Fehler
_LAEUFT = re.compile(r"laed|laeuft|load(?!ed)|busy|wart|wait|beschaeft|arbeitet|speichert|saving|progress", re.I)
_WIRFT = re.compile(r"[\s}]*(?:throw|rethrow)\b")


class _Block:
    """Fragt, ob ein Block den Fehler nur verschluckt. maske und ohne (der Text ohne Kommentare) sind gleich lang, alle
    Stellen gelten für beide."""

    def __init__(self, text):
        self.maske, _, self.ohne = _lex(text)
        self.grenze = (0, 0)  # der Block, um den es gerade geht

    def gelesen(self, name):
        """Ob der Code außerhalb des Blocks nach dem Wert dieses Namens fragt (notizen == null, if (!_ok)): Dann sagt
        er den Fehler dort."""
        von, bis = self.grenze
        n = rf"(?<![\w$]){re.escape(name)}(?![\w$])"
        frage = re.compile(rf"{n}\s*(?:==|!=|\?\?|\?(?![.\[])|&&|\|\||<|>|case\b)|!\s*{n}|\b(?:if|switch)\s*\(\s*{n}")
        return not _LAEUFT.search(name) and bool(frage.search(self.maske[:von]) or frage.search(self.maske[bis:]))

    def _weiter(self, i):
        while i < len(self.ohne) and self.ohne[i].isspace():
            i += 1
        return i

    def ende(self, i, bis, zeichen=";"):
        """Die Stelle des ersten der zeichen ab i außerhalb von Klammern, höchstens bis."""
        while i < bis and self.maske[i] not in zeichen:
            if self.maske[i] in _PAARE:
                i = _zu(self.maske, i)
            elif self.maske[i] == "<":  # <String, int>{}: Dieses Komma trennt nichts
                i = max(i, _typen(self.maske, i) - 1)
            i += 1
        return min(i, bis)

    def wert(self, von, bis, leer):
        """Ob dort nur ein leerer Wert steht (leer wie bei still) oder etwas auf die Konsole geht."""
        return bool(leer and re.fullmatch(leer, self.ohne[von:bis].strip(), re.S)
                    or _DRUCK.fullmatch(self.maske[von:bis].strip()))

    def block(self, von, bis, leer):
        """Ob ein Block mit dem Inhalt von bis bis den Fehler verschluckt (still)."""
        self.grenze = von, bis
        return self.still(von, bis, leer)

    def still(self, von, bis, leer):
        """Ob der Code von bis bis den Fehler verschluckt: Er ist leer, druckt nur oder liefert und setzt nur Werte nach
        dem Muster leer (None: nur leer und Drucken zählen). Ein Text, ein Merker (_kaputt = true;), throw oder ein
        Aufruf, der etwas zeigt, sagt den Fehler jemandem."""
        i = self._weiter(von)
        while i < bis:
            i = self._satz(i, bis, leer)
            if i is None:
                return False
            i = self._weiter(i)
        return True

    def _satz(self, i, bis, leer):
        """Die Stelle hinter der Anweisung ab i, wenn sie nichts sagt; sonst None."""
        if i >= bis:
            return None
        if self.maske[i] == "{":
            zu = _zu(self.maske, i)
            return zu + 1 if self.still(i + 1, zu, leer) else None
        wenn = re.compile(r"if\s*(?=\()").match(self.maske, i)
        if wenn:  # if (mounted) … else …: Es zählt, was darin steht
            i = self._satz(self._weiter(_zu(self.maske, wenn.end()) + 1), bis, leer)
            sonst = i is not None and re.compile(r"else\b").match(self.maske, self._weiter(i))
            return self._satz(self._weiter(sonst.end()), bis, leer) if sonst else i
        ende = self.ende(i, bis)
        satz, code = self.ohne[i:ende].strip(), self.maske[i:ende].strip()
        if not satz or _DRUCK.fullmatch(code):
            return ende + 1
        if leer is None:
            return None
        if code in ("return", "continue", "break") and code == satz or re.fullmatch(r"[\w$.]+\.clear\(\)", satz):
            return ende + 1
        setzt = _SETSTATE.match(self.maske, i)
        if setzt and setzt["art"] == "{":
            zu = _zu(self.maske, setzt.end() - 1)
            return ende + 1 if self.still(setzt.end(), zu, _LEER + _NICHTS) else None
        if setzt:
            i, ende_wert = self._weiter(setzt.end()), self.ende(setzt.end(), ende, ")")
            satz, leer = self.ohne[i:ende_wert].strip().rstrip(","), _LEER + _NICHTS
        setzt = re.fullmatch(rf"{_ZIEL}(?:{leer})", satz, re.S)
        if not setzt or setzt["ziel"] and setzt.groupdict().get("nichts") and self.gelesen(setzt["ziel"]):
            return None
        return ende + 1


def stille_faenge(code):
    """Jedes catch, das einen Fehler verschluckt: Liste (Zeile, Arten), Object steht für catch ohne on. Ein leerer Block
    und einer, der nur druckt, zählen immer, außer hinter dem try steht gleich throw. Bei einer Art, mit der niemand
    rechnet (UNERWARTET), zählt auch, wer danach mit einer leeren Liste weitermacht, und mit null oder false, wenn der
    Block try lädt oder wartet (_LAEDT) und der Code nicht danach fragt: Die App sähe aus, als wären die Daten weg.
    on FormatException mit einer Antwort darauf ist richtig. Ebenso .catchError, .onError und onError: an einem Future
    oder Stream. TeilFalsch, wenn der Code sich nicht lexen lässt."""
    text, raus = code.replace("\r\n", "\n"), []
    block = _Block(text)
    code = block.maske

    def dazu(stelle, art, still):
        if still:
            raus.append((text.count("\n", 0, stelle) + 1, [art]))

    for versuch in re.finditer(r"(?<![\w$.])try\s*(?=\{)", code):
        zu = _zu(code, versuch.end())
        leer = _LEER + (_NICHTS if _LAEDT.search(code, versuch.end(), zu) else "")
        faenge = []
        while (f := _FANG.match(code, zu + 1)) and (f["on"] or f["catch"]):
            auf, zu = f.end(), _zu(code, f.end())
            faenge.append((f.start("on") if f["on"] else f.start("catch"),
                           f["typ"].split(".")[-1] if f["typ"] else "Object", auf + 1, zu))
        schluss = re.compile(r"\s*finally\s*(?=\{)").match(code, zu + 1)
        wirft = _WIRFT.match(code, (_zu(code, schluss.end()) if schluss else zu) + 1)
        for stelle, art, von, bis in faenge:
            if not wirft or re.search(r"\b(?:return|continue|break)\b", code[von:bis]):
                dazu(stelle, art, block.block(von, bis, leer if art in UNERWARTET else None))
    for f in _FUTURE.finditer(code):
        art = f["typ"].split(".")[-1] if f["typ"] else "Object"
        leer = _LEER + _NICHTS if art in UNERWARTET else None
        if f["art"] == "{":
            still = block.block(f.end(), _zu(code, f.end() - 1), leer)
        else:
            still = block.wert(f.end(), block.ende(f.end(), len(code), ",);"), leer)
        dazu(f.start(), art, still)
    return sorted(raus)


# --- Der Syntaxfehler -------------------------------------------------------------------------------------------------

_STELLE = re.compile(r"^line (\d+), column \d+ of [^\n:]*: (.*)$", re.M)


def syntaxfehler(code):
    """Der Syntaxfehler eines Codes nach dart format (über stdin, ein paar Hundertstel Sekunden) in einer Zeile: Zeile
    <n>: <Fehler> (in: <die Zeile des Codes>); None, wenn er passt. Ohne dart der Satz, dass es fehlt."""
    programm = dart()
    if not programm:
        return "Dart fehlt: flutter ist nicht im PATH."
    code = code.replace("\r\n", "\n")
    try:
        lauf = subprocess.run([programm, "format"], input=code, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=FRIST_S, check=False,
                              env={**os.environ, "DART_SUPPRESS_ANALYTICS": "true"})
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"dart format nicht gelaufen: {e}"
    if lauf.returncode == 0:
        return None
    stellen = _STELLE.findall(lauf.stderr + "\n" + lauf.stdout)
    if not stellen:
        text = " ".join((lauf.stderr or lauf.stdout).split())
        return text[:300] or f"dart format: Code {lauf.returncode}"
    # Endet eine Zeichenkette nicht, nennt dart zuerst, was es dahinter vermisst
    nummer, meldung = next((s for s in stellen if "Unterminated" in s[1]), stellen[0])
    zeichen = re.match(r"Illegal character '(\d+)'", meldung)
    if zeichen and chr(int(zeichen[1])).isalpha():
        meldung = (f"das Zeichen {chr(int(zeichen[1]))} steht in einem Namen; Namen in Dart nur aus a bis z, A bis Z, "
                   "0 bis 9 und _")
    zeilen = code.split("\n")
    zeile = zeilen[int(nummer) - 1].strip() if 0 < int(nummer) <= len(zeilen) else ""
    return f"Zeile {nummer}: {meldung}" + (f" (in: {zeile[:100]})" if zeile else "")
