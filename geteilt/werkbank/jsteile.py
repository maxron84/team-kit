"""Die Teile eines ES-Moduls in JavaScript (Skizze H, Welle S75a, Kit-BL-395): was in Python die Namen oberster Ebene
sind.

`plan` setzt die Vorlagen einer Kaskade in einer Wegwerf-Kopie ein, `bau` die einer Stufe ins Projekt. In Python geht
das über den Syntaxbaum, in Bash über Regeln (bashteile). Für JavaScript zerlegt ein kleiner Lexer das Modul in seine
Anweisungen oberster Ebene. Er kennt Zeichenketten, Vorlagen mit ${…} (auch ineinander), Kommentare und reguläre
Ausdrücke (ein / nach einem Operator, einer öffnenden Klammer oder einem Wort wie return), so dass Klammern darin nicht
zählen. Die Regeln, die die Vorgaben an das Modell nennen:

- Ein Teil ist eine Deklaration oberster Ebene, auch mit export davor: function (auch async und function*), class,
  const, let oder var mit genau einem Namen. Sein Name ist der deklarierte; export default function ohne Namen heißt
  default.
- Eine function oder class endet mit der Klammer, die ihren Rumpf schließt, const, let und var mit dem ersten ; auf
  oberster Ebene. Fehlt das ;, endet die Anweisung vor der nächsten Zeile, die in Spalte 0 neu beginnt.
- Kommentare direkt über einem Teil (ohne Leerzeile dazwischen) gehören zu ihm.
- import steht oben; ein import im Code einer Stufe kommt hinter den letzten, wenn es ihn noch nicht gibt. Lädt er
  aus einem Modul, aus dem schon ein import lädt, und sind beide import { … } from, ersetzt er diesen an seiner
  Stelle, mit den Namen beider (Kit-BL-597).
- Alles andere oberster Ebene (Aufrufe, export { … }) bleibt, wie es ist, an seiner Stelle; der Code einer Stufe mit
  funktion: trägt nur Deklarationen und import. Ein Modul, das beim Laden selbst etwas tut (startet, etwa src/main.js),
  schreibt eine Stufe ganz, wie eine Seite (Welle S106, Kit-BL-725).
- Jede Deklaration steht allein in ihren Zeilen.
"""
import json
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

# Nach diesen Wörtern beginnt mit / ein regulärer Ausdruck, keine Division
_WORT_DAVOR = frozenset({"return", "typeof", "instanceof", "in", "of", "new", "delete", "void", "throw", "case", "do",
                         "else", "yield", "await", "export", "default", "extends"})
_DEKL = re.compile(r"(?:export\s+)?(?:default\s+)?(?:async\s+)?(function)\b\s*\*?\s*([A-Za-z_$][\w$]*)?\s*\(")
_KLASSE = re.compile(r"(?:export\s+)?(?:default\s+)?(class)\b\s*([A-Za-z_$][\w$]*)?")
_BINDUNG = re.compile(r"(?:export\s+)?(const|let|var)\s+([A-Za-z_$][\w$]*)\s*(?:=|;|$)")
_IMPORT = re.compile(r"import\s*(?![\s(.])|import\s+(?=[\w$*{\"'])")
_FORTSETZUNG = ")]}.,?:+-*/%&|^=<>!"
_ESC = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}


class TeilFalsch(Exception):
    """Ein Modul oder ein Code lässt sich nicht in seine Teile zerlegen oder einsetzen; der Text nennt den Grund."""


@dataclass
class Teil:
    """Ein Abschnitt des Moduls in seiner Folge: art leer (Leerzeilen), kommentar (ohne Teil darunter), import,
    funktion, klasse, zuweisung (const, let, var) oder anweisung (alles andere); name bei funktion, klasse und
    zuweisung; zeilen ohne Zeilenende."""
    art: str
    name: str | None = None
    zeilen: list = field(default_factory=list)


# --- Der Lexer ------------------------------------------------------------------------------------------------------

def _koche(roh):
    """Der Wert einer Zeichenkette aus ihrem Text zwischen den Anführungszeichen: die üblichen Escapes aufgelöst."""
    raus, i = [], 0
    while i < len(roh):
        c = roh[i]
        if c == "\\" and i + 1 < len(roh):
            n = roh[i + 1]
            if n == "\n":
                i += 2
                continue
            if n == "u" and roh[i + 2:i + 3] == "{":
                ende = roh.find("}", i + 3)
                if ende > 0:
                    raus.append(chr(int(roh[i + 3:ende] or "0", 16)))
                    i = ende + 1
                    continue
            if n == "u" and re.fullmatch(r"[0-9A-Fa-f]{4}", roh[i + 2:i + 6] or ""):
                raus.append(chr(int(roh[i + 2:i + 6], 16)))
                i += 6
                continue
            if n == "x" and re.fullmatch(r"[0-9A-Fa-f]{2}", roh[i + 2:i + 4] or ""):
                raus.append(chr(int(roh[i + 2:i + 4], 16)))
                i += 4
                continue
            raus.append(_ESC.get(n, n))
            i += 2
            continue
        raus.append(c)
        i += 1
    return "".join(raus)


class _Lexer:
    """Geht den Text einmal durch: maske ist der Text mit Leerzeichen statt Kommentaren, Zeichenketten, Vorlagen und
    regulären Ausdrücken (Zeilenenden bleiben, damit Zeilen und Stellen gleich bleiben); literale je Zeichenkette und
    Vorlage (art, Teile, Muster) in ihrer Folge."""

    def __init__(self, text):
        self.text = text
        self.maske = list(text)
        self.literale = []
        ende = self._code(0, False)
        if ende != len(text):
            raise TeilFalsch("eine } schließt nichts")

    def _leeren(self, von, bis):
        for k in range(von, bis):
            if self.maske[k] != "\n":
                self.maske[k] = " "

    def _kette(self, i):
        q, j = self.text[i], i + 1
        while j < len(self.text):
            c = self.text[j]
            if c == "\\":
                j += 2
                continue
            if c == q:
                wert = _koche(self.text[i + 1:j])
                self.literale.append(("kette", [wert], wert))
                return j + 1
            if c == "\n":
                break
            j += 1
        zeile = self.text.count("\n", 0, i) + 1
        raise TeilFalsch(f"Zeile {zeile}: eine Zeichenkette mit {q} endet nicht in ihrer Zeile")

    def _vorlage(self, i):
        j, stueck, stuecke, muster = i + 1, [], [], []
        while j < len(self.text):
            c = self.text[j]
            if c == "\\":
                stueck.append(self.text[j:j + 2])
                j += 2
                continue
            if c == "`":
                stuecke.append(_koche("".join(stueck)))
                muster.append(stuecke[-1])
                self.literale.append(("vorlage", [s for s in stuecke if s], "<>".join(muster)))
                return j + 1
            if c == "$" and self.text[j + 1:j + 2] == "{":
                stuecke.append(_koche("".join(stueck)))
                muster.append(stuecke[-1])
                stueck = []
                j = self._code(j + 2, True) + 1
                continue
            stueck.append(c)
            j += 1
        zeile = self.text.count("\n", 0, i) + 1
        raise TeilFalsch(f"Zeile {zeile}: eine Vorlage mit ` endet nicht")

    def _regex(self, i):
        j, klasse = i + 1, False
        while j < len(self.text):
            c = self.text[j]
            if c == "\\":
                j += 2
                continue
            if c == "\n":
                return None
            if c == "[":
                klasse = True
            elif c == "]":
                klasse = False
            elif c == "/" and not klasse:
                j += 1
                while j < len(self.text) and (self.text[j].isalnum() or self.text[j] == "_"):
                    j += 1
                return j
            j += 1
        return None

    def _code(self, i, bis_klammer):
        """Lext Code ab i. Mit bis_klammer (in einem ${ einer Vorlage) endet er an der } auf Tiefe 0 und liefert ihre
        Stelle; sonst am Ende des Texts."""
        text, tiefe, vorher, wort = self.text, 0, "op", ""
        while i < len(text):
            c = text[i]
            if c.isalnum() or c in "_$" or (ord(c) > 127 and c.isidentifier()):
                wort += c
                i += 1
                continue
            if wort:
                vorher = "op" if wort in _WORT_DAVOR else "wert"
                wort = ""
            if c in " \t\r\n\f\v\ufeff":
                i += 1
                continue
            nach = text[i + 1:i + 2]
            if c == "/" and nach == "/":
                ende = text.find("\n", i)
                ende = len(text) if ende < 0 else ende
                self._leeren(i, ende)
                i = ende
                continue
            if c == "/" and nach == "*":
                ende = text.find("*/", i + 2)
                if ende < 0:
                    raise TeilFalsch(f"Zeile {text.count(chr(10), 0, i) + 1}: ein Kommentar /* endet nicht")
                self._leeren(i, ende + 2)
                i = ende + 2
                continue
            if c in "'\"":
                ende = self._kette(i)
                self._leeren(i, ende)
                i, vorher = ende, "wert"
                continue
            if c == "`":
                ende = self._vorlage(i)
                self._leeren(i, ende)
                i, vorher = ende, "wert"
                continue
            if c == "/" and vorher != "wert":
                ende = self._regex(i)
                if ende is not None:
                    self._leeren(i, ende)
                    i, vorher = ende, "wert"
                    continue
            if c in "([{":
                tiefe += 1
            elif c in ")]}":
                if c == "}" and bis_klammer and tiefe == 0:
                    return i
                tiefe -= 1
                if tiefe < 0 and not bis_klammer:
                    raise TeilFalsch(f"Zeile {text.count(chr(10), 0, i) + 1}: {c} schließt nichts")
            vorher = "wert" if c in ")]}" else "op"
            i += 1
        if bis_klammer:
            raise TeilFalsch("ein ${ in einer Vorlage endet nicht")
        return i


def _lex(text):
    lexer = _Lexer(text)
    return "".join(lexer.maske), lexer.literale


# --- Anweisungen oberster Ebene -------------------------------------------------------------------------------------

def _anweisungen(maske):
    """Die Anweisungen oberster Ebene als (Anfang, Ende) in der Maske; TeilFalsch, wenn eine nicht endet."""
    n, i, raus = len(maske), 0, []
    while True:
        while i < n and maske[i] in " \t\r\n\f\v\ufeff;":
            i += 1
        if i >= n:
            return raus
        anfang, tiefe = i, 0
        block = bool(_DEKL.match(maske, i) or _KLASSE.match(maske, i))
        rumpf = False
        while i < n:
            c = maske[i]
            if c in "([{":
                if block and c == "{" and tiefe == 0:
                    rumpf = True
                tiefe += 1
            elif c in ")]}":
                tiefe -= 1
                if block and rumpf and tiefe == 0 and c == "}":
                    i += 1
                    rest = re.match(r"[ \t]*;", maske[i:])
                    i += rest.end() if rest else 0
                    break
            elif not block and tiefe == 0 and c == ";":
                i += 1
                break
            elif not block and tiefe == 0 and c == "\n":
                folge = re.match(r"\n(?:[ \t]*\n)*(\S)", maske[i:])
                if folge and folge.start(1) > 0 and maske[i + folge.start(1) - 1] == "\n" \
                        and folge.group(1) not in _FORTSETZUNG:
                    break
            i += 1
        else:
            if tiefe or (block and not rumpf):
                zeile = maske.count("\n", 0, anfang) + 1
                raise TeilFalsch(f"Zeile {zeile}: die Anweisung oberster Ebene endet nicht (eine Klammer bleibt offen)")
        raus.append((anfang, i))


def _art(maske, anfang, ende):
    """(art, name) einer Anweisung nach ihrem Anfang in der Maske."""
    stueck = maske[anfang:ende]
    for muster, art in ((_DEKL, "funktion"), (_KLASSE, "klasse")):
        m = muster.match(stueck)
        if m:
            return art, m.group(2) or "default"
    m = _BINDUNG.match(stueck)
    if m:
        tiefe = 0
        for c in stueck[m.end():]:
            if c in "([{":
                tiefe += 1
            elif c in ")]}":
                tiefe -= 1
            elif c == "," and tiefe == 0:
                return "anweisung", None  # mehrere Namen in einer Deklaration
        return "zuweisung", m.group(2)
    if _IMPORT.match(stueck):
        return "import", None
    return "anweisung", None


def _zeilen(text):
    return text.replace("\r\n", "\n").split("\n")


def _zerlege(text):
    """Die Teile in ihrer Folge (siehe oben)."""
    text = text.replace("\r\n", "\n")
    maske, _ = _lex(text)
    zeilen = text.split("\n")
    zeile_von = [0] * (len(text) + 1)
    k = 0
    for i, c in enumerate(text):
        zeile_von[i] = k
        if c == "\n":
            k += 1
    zeile_von[len(text)] = k
    stuecke = []  # (erste Zeile, letzte Zeile, art, name)
    for anfang, ende in _anweisungen(maske):
        erste, letzte = zeile_von[anfang], zeile_von[max(ende - 1, anfang)]
        art, name = _art(maske, anfang, ende)
        if stuecke and erste <= stuecke[-1][1]:
            alt = stuecke[-1]
            if alt[2] == "import" and art == "import":
                stuecke[-1] = (alt[0], max(alt[1], letzte), "import", None)
                continue
            raise TeilFalsch(f"Zeile {erste + 1}: zwei Anweisungen oberster Ebene in einer Zeile; jede Deklaration "
                             "steht allein in ihren Zeilen")
        stuecke.append((erste, letzte, art, name))
    maske_zeilen = maske.split("\n")
    teile, zeile = [], 0
    for erste, letzte, art, name in stuecke:
        # Kommentare direkt darüber gehören zum Teil
        oben = erste
        while oben > zeile and zeilen[oben - 1].strip() and not maske_zeilen[oben - 1].strip():
            oben -= 1
        _zwischen(teile, zeilen[zeile:oben], maske_zeilen[zeile:oben])
        teile.append(Teil(art, name, zeilen[oben:letzte + 1]))
        zeile = letzte + 1
    _zwischen(teile, zeilen[zeile:], maske_zeilen[zeile:])
    if teile and teile[-1].art == "leer" and teile[-1].zeilen == [""]:
        teile.pop()  # das Zeilenende am Schluss
    return teile


def _zwischen(teile, zeilen, maske_zeilen):
    """Was zwischen zwei Anweisungen steht: Leerzeilen als leer, Kommentare ohne Teil darunter als kommentar."""
    for z, m in zip(zeilen, maske_zeilen):
        art = "leer" if not z.strip() else ("kommentar" if not m.strip() else "anweisung")
        if teile and teile[-1].art == art and art != "anweisung" and teile[-1].name is None:
            teile[-1].zeilen.append(z)
        else:
            teile.append(Teil(art, None, [z]))


# --- Die Schnittstelle wie bashteile --------------------------------------------------------------------------------

def teile(text):
    """Die Teile des Moduls in ihrer Folge (siehe oben); TeilFalsch, wenn es sich nicht zerlegen lässt."""
    return _zerlege(text)


def namen(text):
    """Die Namen der Funktionen, Klassen und Zuweisungen oberster Ebene in ihrer Folge."""
    return [t.name for t in teile(text) if t.name]


def code_namen(code):
    """Die Namen der Teile eines Codes in ihrer Folge, jeder einmal; leer, wenn er sich nicht zerlegen lässt."""
    try:
        return list(dict.fromkeys(t.name for t in teile(code) if t.name))
    except TeilFalsch:
        return []


def _text(teile_liste):
    return "\n".join(z for t in teile_liste for z in t.zeilen).rstrip("\n") + "\n"


# Welle S82 (Kit-BL-597): Im Feld nahm die Vorlage von Stufe 3 einen Namen in einen bestehenden import auf
# (import { spielAnfang, schritt, legalZuege } from "../logik/gitter.js"). einsetzen hängte ihn als zweiten import an,
# und das Modul lud nicht mehr (SyntaxError: Identifier 'spielAnfang' has already been declared): Jeder Test der Stufe
# war gegen die Vorlagen rot, wie gut er auch war, und zwei Runden schrieben den Test neu statt die Vorlage.
_VON = re.compile(r"""\bfrom\s*(["'])([^"']+)\1""")
_NUR = re.compile(r"""\s*import\s*(["'])([^"']+)\1""")
_BENANNT = re.compile(r"""\s*import\s*\{([^}]*)\}\s*from\s*(["'])([^"']+)\2\s*;?\s*""", re.DOTALL)


def _kopf(teil):
    """(die Kommentarzeilen über einem import, seine eigenen Zeilen)."""
    i = next((k for k, z in enumerate(teil.zeilen) if z.lstrip().startswith("import")), 0)
    return teil.zeilen[:i], teil.zeilen[i:]


def _quelle(zeilen):
    """Das Modul, aus dem ein import lädt (der Text in Anführungszeichen); None, wenn keins dasteht."""
    text = "\n".join(zeilen)
    m = _VON.search(text) or _NUR.match(text)
    return m.group(2) if m else None


def _benannt(zeilen):
    """Der Treffer, wenn die Zeilen ein import { … } from "…" sind; sonst None."""
    return _BENANNT.fullmatch("\n".join(zeilen))


def _vereint(alt, neu):
    """Zwei import { … } from aus demselben Modul als einer, in einer Zeile: erst die Namen von alt, dann die neuen von
    neu, mit den Anführungszeichen von neu."""
    a, n = _benannt(alt), _benannt(neu)
    namen = [" ".join(x.split()) for x in a.group(1).split(",") if x.strip()]
    namen += [x for x in (" ".join(y.split()) for y in n.group(1).split(",") if y.strip()) if x not in namen]
    return [f"import {{ {', '.join(namen)} }} from {n.group(2)}{n.group(3)}{n.group(2)};"]


# Welle S106 (Kit-BL-725): In der zweiten Kaskade eines kleinen Spiels sollte src/main.js jedes gewonnene Spiel
# speichern. Was es verdrahtet, steht dort als Anweisung oberster Ebene (form.addEventListener("submit", …)), und keine
# Stufe konnte sie ändern: Eine Anweisung hat keinen Namen. Der Plan endete nach fünf Minuten mit Exit 6, jedes Mal.
START_ZEILEN = 250  # ein längeres Modul schreibt eine Stufe weiter nur in Teilen
_BLEIBT = re.compile(r"(?:export|const|let|var)\b|[\"']use strict[\"']")


def _erste(teil):
    """Die erste Zeile eines Teils, die kein Kommentar darüber ist (die Maske einer Kommentarzeile ist leer)."""
    zeilen = "\n".join(teil.zeilen)
    maske = _lex(zeilen)[0].split("\n")
    return next((z.strip() for z, m in zip(teil.zeilen, maske) if m.strip()), "")


def startet(text):
    """Ob das Modul beim Laden selbst etwas tut: Es trägt eine Anweisung oberster Ebene, die nichts bloß deklariert oder
    exportiert, etwa zeichnen(document, spiel); und ist höchstens START_ZEILEN lang. Eine Stufe schreibt es ganz."""
    if text.count("\n") >= START_ZEILEN:
        return False
    try:
        return any(t.art == "anweisung" and not _BLEIBT.match(_erste(t)) for t in teile(text))
    except TeilFalsch:
        return False


def unvollstaendig(text, code):
    """Was einem Code fehlt, der das Modul text ganz ersetzen soll (startet), als Satz; leer, wenn nichts auffällt. Er
    hat keine Anweisung mehr, die etwas startet, oder eine seiner Anweisungen beginnt mit einem Namen aus text, den er
    selbst nicht anlegt: Dann schrieb das Modell nur, was sich ändert."""
    try:
        alle, vorher = teile(code), set(namen(text))
        anweisungen = [_erste(t) for t in alle if t.art == "anweisung"]
    except TeilFalsch as e:
        return str(e)
    if all(_BLEIBT.match(z) for z in anweisungen):
        return "keine Anweisung oberster Ebene steht darin, die Seite täte beim Laden nichts"
    hat = {t.name for t in alle if t.name}
    hat |= {w for t in alle if t.art == "import" for w in re.findall(r"[A-Za-z_$][\w$]*", "\n".join(_kopf(t)[1]))}
    anfaenge = [re.match(r"(?:await\s+)?([A-Za-z_$][\w$]*)\s*[.(\[=]", z) for z in anweisungen]
    fehlt = [m.group(1) for m in anfaenge if m and m.group(1) in vorher - hat]
    return f"{', '.join(dict.fromkeys(fehlt))} steht nicht darin, wird aber benutzt" if fehlt else ""


def einsetzen(text, code, neu):
    """Das Modul nach der Vorlage einer Stufe, Zeilenenden LF; bei neu der Code allein. Sonst ersetzt jeder Teil des
    Codes mit Namen den gleichnamigen der Datei an seiner Stelle (mit den Kommentaren darüber); ein neuer kommt dazu:
    eine Zuweisung vor die erste Funktion oder Klasse, eine Funktion oder Klasse hinter die letzte (ohne sie ans Ende
    der Deklarationen, vor die Anweisungen danach), ein import hinter den letzten import; ein import { … } aus einem
    Modul, aus dem die Datei schon so lädt, ersetzt den alten an seiner Stelle, mit den Namen beider (Welle S82,
    Kit-BL-597).
    TeilFalsch, wenn Datei oder Code sich nicht zerlegen lassen oder der Code etwas anderes als Deklarationen und
    import trägt. Startet die Datei die Seite, ist so ein Code die ganze neue Datei (startet; Welle S106)."""
    code = code.replace("\r\n", "\n").strip("\n") + "\n"
    if neu:
        return code
    datei = teile(text)
    neue = [t for t in teile(code) if t.art not in ("leer", "kommentar")]
    fremd = [t for t in neue if t.art == "anweisung"]
    if fremd and startet(text):
        return code
    if fremd:
        raise TeilFalsch("der Code einer Stufe trägt nur Deklarationen und import, hier auch: "
                         + fremd[0].zeilen[0].strip()[:80])
    vorhanden = {t.name: i for i, t in enumerate(datei) if t.name}
    imports = {" ".join(" ".join(t.zeilen).split()) for t in datei if t.art == "import"}
    for t in neue:
        if t.art == "import":
            if " ".join(" ".join(t.zeilen).split()) in imports:
                continue
            # Welle S82 (Kit-BL-597): import { … } aus einem Modul, aus dem schon einer lädt, an dessen Stelle, mit
            # den Namen beider; jede andere Form kommt dazu wie bisher (zwei Formen nebeneinander sind gültig)
            quelle = _quelle(_kopf(t)[1]) if _benannt(_kopf(t)[1]) else None
            gleich = next((i for i, x in enumerate(datei) if x.art == "import" and quelle is not None
                           and _quelle(_kopf(x)[1]) == quelle and _benannt(_kopf(x)[1])), None)
            if gleich is not None:
                kopf, eigen = _kopf(datei[gleich])
                datei[gleich] = Teil("import", None, kopf + _vereint(eigen, _kopf(t)[1]))
                imports = {" ".join(" ".join(x.zeilen).split()) for x in datei if x.art == "import"}
                continue
            letzter = max((i for i, x in enumerate(datei) if x.art == "import"), default=None)
            stelle = 0 if letzter is None else letzter + 1
            datei[stelle:stelle] = [t] if letzter is not None else [t, Teil("leer", None, [""])]
            vorhanden = {x.name: i for i, x in enumerate(datei) if x.name}
            imports.add(" ".join(" ".join(t.zeilen).split()))
            continue
        if t.name in vorhanden:
            datei[vorhanden[t.name]] = t
            continue
        deklarationen = [i for i, x in enumerate(datei) if x.art in ("funktion", "klasse")]
        if t.art == "zuweisung" and deklarationen:
            stelle = deklarationen[0]
            datei[stelle:stelle] = [t, Teil("leer", None, [""])]
        else:
            alle = [i for i, x in enumerate(datei) if x.art in ("funktion", "klasse", "zuweisung", "import")]
            stelle = (deklarationen or alle or [-1])[-1] + 1
            datei[stelle:stelle] = [Teil("leer", None, [""]), t]
        vorhanden = {x.name: i for i, x in enumerate(datei) if x.name}
    return _text(datei)


def _rest(text, namen, mitnehmen=frozenset()):
    """Die Zeilen des Moduls ohne die Teile mit diesen Namen, ohne import und ohne Leerzeilen, wie bashteile._rest
    (mitnehmen gibt es nur dort); None, wenn es sich nicht zerlegen lässt."""
    try:
        alle = teile(text)
    except TeilFalsch:
        return None
    return [z for t in alle if not (t.name and t.name in namen) and t.art != "import" for z in t.zeilen if z.strip()]


def ausserhalb(vorher, nachher, namen):
    """True, wenn sich zwischen vorher und nachher etwas außerhalb der Teile namen geändert hat, wie teile.ausserhalb
    in Python: import und Leerzeilen zählen nicht, ein neuer Teil mit einem der Namen auch nicht. Lässt sich einer der
    Texte nicht zerlegen: False, das zeigen die Tests. Welle S91 (Kit-BL-643): Steht keiner der Namen in dieser Datei,
    vorher wie nachher, meint die Zeile funktion eine andere. Dann zählt nur, ob sich ein benannter Teil geändert hat:
    Für eine Anweisung oberster Ebene, etwa den Start der Seite, gibt es keinen Namen, und Frank dürfte sie sonst nie
    ändern, wenn ein Fund sie und eine Funktion dahinter nennt (wie eine Seite in PHP, Kit-BL-635)."""
    alt, neu = _rest(vorher, namen), _rest(nachher, namen)
    if alt is None or neu is None or alt == neu:
        return False
    benannt = [{t.name: [z for z in t.zeilen if z.strip()] for t in teile(text) if t.name}
               for text in (vorher, nachher)]
    return bool(set(namen) & (set(benannt[0]) | set(benannt[1]))) or benannt[0] != benannt[1]


PAKET = "package.json"
BRUECKE = ("jsbruecke.py", "jsbruecke.mjs")
BLICK = ("browserblick.py", "browserblick.mjs")  # Welle S122 (Kit-BL-777): der Blick in den echten Browser


def vorbereitung(wurzel, testordner="tests"):
    """Was einem Projekt in JavaScript fehlt, damit die Werkbank baut (Welle S75a), als Satz; leer, wenn nichts fehlt:
    die package.json mit "type": "module" (ohne sie prüft node --check ein Modul .js nicht verlässlich) und die Brücke
    von pytest zu Node unter dem Testordner. Beides legt install --lokal an."""
    wurzel, fehlt = Path(wurzel), []
    try:
        paket = json.loads((wurzel / PAKET).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        paket = None
    if not isinstance(paket, dict) or paket.get("type") != "module":
        fehlt.append(f'{PAKET} mit "type": "module"')
    fehlt += [f"{testordner}/{n}" for n in BRUECKE if not (wurzel / testordner / n).is_file()]
    if not fehlt:
        return ""
    return ("im Projekt in JavaScript fehlt " + ", ".join(fehlt) + "; install --lokal oder --update legt es an "
            "(Kit-BL-395)")


def zeichenketten(code):
    """Jede Zeichenkette des Codes, aus einer Vorlage jedes Stück zwischen den ${…}, in ihrer Folge; ein Code, der sich
    nicht lexen lässt, hat keine."""
    try:
        return [s for _, stuecke, _ in _lex(code.replace("\r\n", "\n"))[1] for s in stuecke]
    except TeilFalsch:
        return []


def muster(code):
    """Jede Zeichenkette des Codes als Muster wie selbstpruefung.muster: aus einer Vorlage jeder Wert in ${…} als <>,
    Leerraum zu einem Leerzeichen."""
    try:
        return [" ".join(m.split()) for _, _, m in _lex(code.replace("\r\n", "\n"))[1]]
    except TeilFalsch:
        return []


def syntaxfehler(code):
    """Der Syntaxfehler eines Codes als ES-Modul nach `node --input-type=module --check` (über stdin: Eine Datei .js
    prüft Node 20 ohne package.json mit "type": "module" nicht verlässlich) in einer Zeile: Zeile <n>: <Fehler> (in:
    <die Zeile des Codes>); None, wenn er passt. Ohne node der Satz, dass es fehlt."""
    node = shutil.which("node")
    if not node:
        return "Node.js fehlt: node ist nicht im PATH."
    try:
        lauf = subprocess.run([node, "--input-type=module", "--check"], input=code, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"node --check nicht gelaufen: {e}"
    if lauf.returncode == 0:
        return None
    text = lauf.stderr or lauf.stdout
    stelle = re.search(r"\[stdin\]:(\d+)", text)
    art = next((z.strip() for z in text.splitlines() if re.match(r"\s*\w*Error\b", z)), "")
    if not stelle or not art:
        zeilen = [z for z in text.splitlines() if z.strip() and not z.startswith(("    at ", "Node.js v"))]
        return " ".join(" ".join(zeilen).split()) or f"node --check: Code {lauf.returncode}"
    nummer = int(stelle.group(1))
    zeile = code.replace("\r\n", "\n").split("\n")[nummer - 1].strip() if nummer <= code.count("\n") + 1 else ""
    return f"Zeile {nummer}: {art}" + (f" (in: {zeile[:100]})" if zeile else "")
