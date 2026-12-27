"""Die Teile einer Datei in PHP (Skizze H, Welle S84a, Kit-BL-582): was in Python die Namen oberster Ebene sind.

`plan` setzt die Vorlagen einer Kaskade in einer Wegwerf-Kopie ein, `bau` die einer Stufe ins Projekt. In Python geht
das über den Syntaxbaum, in Bash über Regeln (bashteile), in JavaScript über einen kleinen Lexer (jsteile). Für PHP
zerlegt der Tokenizer von PHP selbst die Datei (php/phpteile.php, PhpToken::tokenize); php muss also da sein, wie für
jeden Test des Projekts. Die Regeln, die die Vorgaben an das Modell nennen:

- Eine Datei unter src/logik/ oder src/daten/ trägt nur Deklarationen: oben <?php und declare(strict_types=1);, dann
  require_once (und use), dann const, function und class (auch interface, trait, enum, mit Attributen #[…] und abstract,
  final oder readonly davor). Ein Teil ist so eine Deklaration oberster Ebene; sein Name ist der deklarierte.
- Eine function oder class endet mit der Klammer, die ihren Rumpf schließt, const mit dem ersten ; auf oberster Ebene.
- Kommentare direkt über einem Teil (ohne Leerzeile dazwischen) gehören zu ihm.
- require_once und use stehen oben; eines im Code einer Stufe kommt hinter das letzte, wenn es es noch nicht gibt.
- Eine Seite (eine Datei mit HTML oder mit Anweisungen oberster Ebene, etwa src/index.php) ist ein Ganzes wie die
  Seite in JavaScript: Die Vorlage einer Stufe ersetzt sie ganz.
- Jede Deklaration steht allein in ihren Zeilen.
"""
import json
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

HELFER = Path(__file__).resolve().parent / "php" / "phpteile.php"
FRIST_S = 60
DEKLARATION = ("funktion", "klasse", "konstante")


class TeilFalsch(Exception):
    """Eine Datei oder ein Code lässt sich nicht in seine Teile zerlegen oder einsetzen; der Text nennt den Grund."""


@dataclass
class Teil:
    """Ein Abschnitt der Datei in seiner Folge: art leer (Leerzeilen), kommentar (ohne Teil darunter), kopf (<?php,
    declare, namespace), import (require, include, use), funktion, klasse, konstante, html (HTML außerhalb von PHP)
    oder anweisung (alles andere); name bei funktion, klasse und konstante; zeilen ohne Zeilenende."""
    art: str
    name: str | None = None
    zeilen: list = field(default_factory=list)


def _php():
    php = shutil.which("php")
    if not php:
        raise TeilFalsch("PHP fehlt: php ist nicht im PATH (Debian, als root: apt install php-cli)")
    return php


@lru_cache(maxsize=256)
def _lauf(text):
    """Was der Tokenizer von PHP zu text sagt (php/phpteile.php), als dict; TeilFalsch ohne php oder bei einem
    Abbruch."""
    try:
        lauf = subprocess.run([_php(), str(HELFER)], input=text, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=FRIST_S, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise TeilFalsch(f"der Tokenizer von PHP lief nicht: {e}") from None
    try:
        return json.loads(lauf.stdout)
    except ValueError:
        grund = " ".join((lauf.stderr or lauf.stdout or "").split())[:200]
        raise TeilFalsch(f"der Tokenizer von PHP scheiterte (Code {lauf.returncode}): {grund}") from None


def _zerlege(text):
    """Die Teile in ihrer Folge (siehe oben)."""
    text = text.replace("\r\n", "\n")
    daten = _lauf(text)
    if daten.get("fehler"):
        raise TeilFalsch(daten["fehler"])
    zeilen = text.split("\n")
    arten = daten.get("zeilen", "")
    stuecke = []  # (erste Zeile, letzte Zeile, art, name), Zeilen ab 0
    for a in daten.get("anweisungen", []):
        erste, letzte = a["von"] - 1, a["bis"] - 1
        if stuecke and erste <= stuecke[-1][1]:
            alt = stuecke[-1]
            if alt[2] == a["art"] and a["art"] in ("kopf", "import"):
                stuecke[-1] = (alt[0], max(alt[1], letzte), alt[2], None)
                continue
            if "html" in (alt[2], a["art"]) or "anweisung" in (alt[2], a["art"]):
                stuecke[-1] = (alt[0], max(alt[1], letzte), "anweisung", None)
                continue
            raise TeilFalsch(f"Zeile {erste + 1}: zwei Anweisungen oberster Ebene in einer Zeile; jede Deklaration "
                             "steht allein in ihren Zeilen")
        stuecke.append((erste, letzte, a["art"], a.get("name")))
    teile_, zeile = [], 0
    for erste, letzte, art, name in stuecke:
        oben = erste
        while oben > zeile and zeilen[oben - 1].strip() and arten[oben - 1:oben] == "k":
            oben -= 1
        _zwischen(teile_, zeilen[zeile:oben], arten[zeile:oben])
        teile_.append(Teil(art, name, zeilen[oben:letzte + 1]))
        zeile = letzte + 1
    _zwischen(teile_, zeilen[zeile:], arten[zeile:])
    if teile_ and teile_[-1].art == "leer" and teile_[-1].zeilen == [""]:
        teile_.pop()  # das Zeilenende am Schluss
    return teile_


def _zwischen(teile_, zeilen, arten):
    """Was zwischen zwei Anweisungen steht: Leerzeilen als leer, Kommentare ohne Teil darunter als kommentar."""
    for k, z in enumerate(zeilen):
        art = "leer" if not z.strip() else ("kommentar" if arten[k:k + 1] == "k" else "anweisung")
        if teile_ and teile_[-1].art == art and art != "anweisung" and teile_[-1].name is None:
            teile_[-1].zeilen.append(z)
        else:
            teile_.append(Teil(art, None, [z]))


# --- Die Schnittstelle wie jsteile ----------------------------------------------------------------------------------

def teile(text):
    """Die Teile der Datei in ihrer Folge (siehe oben); TeilFalsch, wenn sie sich nicht zerlegen lässt."""
    return _zerlege(text)


def namen(text):
    """Die Namen der Funktionen, Klassen und Konstanten oberster Ebene in ihrer Folge."""
    return [t.name for t in teile(text) if t.name]


def code_namen(code):
    """Die Namen der Teile eines Codes in ihrer Folge, jeder einmal; leer, wenn er sich nicht zerlegen lässt."""
    try:
        return list(dict.fromkeys(t.name for t in teile(_mit_kopf(code)) if t.name))
    except TeilFalsch:
        return []


def _mit_kopf(code):
    """Ein Code ohne <?php oben bekommt es: Der Tokenizer sähe sonst nur HTML."""
    return code if code.lstrip().startswith("<?") else "<?php\n" + code


def ist_seite(text):
    """Ob die Datei eine Seite ist: HTML außerhalb von PHP oder eine Anweisung oberster Ebene außer Kopf und import.
    Code ohne <?php oben (das Stück einer Vorlage) gilt als PHP. Eine Datei, die sich nicht zerlegen lässt, zählt als
    Seite (sie wird als Ganzes geschrieben)."""
    if not text.strip():
        return False
    if not text.lstrip().startswith("<?"):
        if re.match(r"\s*<(?![?])", text):
            return True  # HTML ganz oben
        text = "<?php\n" + text  # ein Stück Code einer Vorlage, ohne <?php oben
    try:
        return any(t.art in ("html", "anweisung") for t in teile(text))
    except TeilFalsch:
        return True


def _text(teile_liste):
    return "\n".join(z for t in teile_liste for z in t.zeilen).rstrip("\n") + "\n"


def _gleich(teil):
    return " ".join(" ".join(teil.zeilen).split())


def einsetzen(text, code, neu):
    """Die Datei nach der Vorlage einer Stufe, Zeilenenden LF; bei neu der Code allein, ebenso, wenn Datei oder Code
    eine Seite ist (eine Seite schreibt die Vorlage ganz). Sonst ersetzt jeder Teil des Codes mit Namen den
    gleichnamigen der Datei an seiner Stelle (mit den Kommentaren darüber); ein neuer kommt dazu: eine Konstante vor die
    erste Funktion oder Klasse, eine Funktion oder Klasse hinter die letzte, ein require_once oder use hinter das letzte.
    Kopf (<?php, declare) des Codes zählt nur, wenn die Datei keinen hat. TeilFalsch, wenn Datei oder Code sich nicht
    zerlegen lassen."""
    code = code.replace("\r\n", "\n").strip("\n") + "\n"
    if neu or ist_seite(code) or ist_seite(text):
        return code
    datei = teile(text)
    neue = [t for t in teile(_mit_kopf(code)) if t.art not in ("leer", "kommentar")]
    vorhanden = {t.name: i for i, t in enumerate(datei) if t.name}
    imports = {_gleich(t) for t in datei if t.art == "import"}
    koepfe = {_gleich(t) for t in datei if t.art == "kopf"}
    for t in neue:
        if t.art == "kopf":
            if _gleich(t) not in koepfe:
                letzter = max((i for i, x in enumerate(datei) if x.art == "kopf"), default=-1)
                datei[letzter + 1:letzter + 1] = [t]
                koepfe.add(_gleich(t))
            continue
        if t.art == "import":
            if _gleich(t) in imports:
                continue
            letzter = max((i for i, x in enumerate(datei) if x.art == "import"), default=None)
            if letzter is None:
                kopf = max((i for i, x in enumerate(datei) if x.art == "kopf"), default=-1)
                datei[kopf + 1:kopf + 1] = [Teil("leer", None, [""]), t]
            else:
                datei[letzter + 1:letzter + 1] = [t]
            imports.add(_gleich(t))
            vorhanden = {x.name: i for i, x in enumerate(datei) if x.name}
            continue
        if t.name in vorhanden:
            datei[vorhanden[t.name]] = t
            continue
        deklarationen = [i for i, x in enumerate(datei) if x.art in ("funktion", "klasse")]
        if t.art == "konstante" and deklarationen:
            stelle = deklarationen[0]
            datei[stelle:stelle] = [t, Teil("leer", None, [""])]
        else:
            alle = [i for i, x in enumerate(datei) if x.art in (*DEKLARATION, "import", "kopf")]
            stelle = (deklarationen or alle or [-1])[-1] + 1
            datei[stelle:stelle] = [Teil("leer", None, [""]), t]
        vorhanden = {x.name: i for i, x in enumerate(datei) if x.name}
    return _text(datei)


def _rest(text, namen_, mitnehmen=frozenset()):
    """Die Zeilen der Datei ohne die Teile mit diesen Namen, ohne Kopf und import und ohne Leerzeilen, wie
    jsteile._rest (mitnehmen gibt es nur in bashteile); None, wenn sie sich nicht zerlegen lässt."""
    try:
        alle = teile(text)
    except TeilFalsch:
        return None
    return [z for t in alle if not (t.name and t.name in namen_) and t.art not in ("import", "kopf")
            for z in t.zeilen if z.strip()]


def ausserhalb(vorher, nachher, namen_):
    """True, wenn sich zwischen vorher und nachher etwas außerhalb der Teile namen_ geändert hat, wie
    jsteile.ausserhalb: Kopf, import und Leerzeilen zählen nicht, ein neuer Teil mit einem der Namen auch nicht. Lässt
    sich einer der Texte nicht zerlegen: False, das zeigen die Tests. War die Datei schon eine Seite, ist sie ein Ganzes
    ohne Teile, und eine Zeile funktion sagt über sie nichts: False (Welle S90, Kit-BL-635). Nennt ein Fund eine Seite
    und eine Funktion der Datei dahinter, durfte Frank sonst die Seite nicht ändern, und einen Namen für ihren Code gibt
    es nicht."""
    if ist_seite(vorher):
        return False
    alt, neu = _rest(vorher, namen_), _rest(nachher, namen_)
    return alt is not None and neu is not None and alt != neu


BRUECKE = ("phpbruecke.py", "phpbruecke.php")


def vorbereitung(wurzel, testordner="tests"):
    """Was einem Projekt in PHP fehlt, damit die Werkbank baut (Welle S84a), als Satz; leer, wenn nichts fehlt: php im
    PATH und die Brücke von pytest zu PHP unter dem Testordner. Die Brücke legt install --lokal an."""
    wurzel, fehlt = Path(wurzel), []
    if not shutil.which("php"):
        fehlt.append("php (Debian, als root: apt install php-cli)")
    fehlt += [f"{testordner}/{n}" for n in BRUECKE if not (wurzel / testordner / n).is_file()]
    if not fehlt:
        return ""
    return "im Projekt in PHP fehlt " + ", ".join(fehlt) + "; install --lokal oder --update legt die Brücke an (Kit-BL-582)"


@lru_cache(maxsize=1)
def eingebaute():
    """Welle S87 (Kit-BL-612): die Namen der Funktionen, die PHP selbst mitbringt (get_defined_functions), als Menge;
    ohne php oder bei einem Abbruch leer."""
    php = shutil.which("php")
    if not php:
        return frozenset()
    try:
        lauf = subprocess.run([php, "-r", 'echo json_encode(get_defined_functions()["internal"]);'],
                              capture_output=True, text=True, timeout=FRIST_S, check=False)
        return frozenset(json.loads(lauf.stdout or "[]"))
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return frozenset()


_HTML_OBEN = re.compile(r"\s*<(?![?<])")


def _ketten(code):
    """Die Ketten des Codes aus php/phpteile.php; ein Code mit HTML ganz oben bleibt HTML (Welle S87, Kit-BL-605), wie
    in ist_seite, sonst bekommt er <?php (_mit_kopf)."""
    code = code.replace("\r\n", "\n")
    try:
        return _lauf(code if _HTML_OBEN.match(code) else _mit_kopf(code)).get("ketten", [])
    except TeilFalsch:
        return []


def maske_code(code):
    """Welle S87 (Kit-BL-612): die Maske (maske) des Codes einer Vorlage, gleich lang wie code; ohne <?php oben mit
    <?php davor gelesen wie in _ketten. Ohne php oder bei einem Abbruch None."""
    code = code.replace("\r\n", "\n")
    kopf = "" if code.lstrip().startswith("<?") or _HTML_OBEN.match(code) else "<?php\n"
    try:
        m = _lauf(kopf + code).get("maske", "")[len(kopf):]
    except TeilFalsch:
        return None
    return m if len(m) == len(code) else None


def maske(text):
    """Der Text mit Leerzeichen statt Kommentaren, Zeichenketten und HTML (Zeilenenden bleiben), wie die Maske von
    jsteile; TeilFalsch ohne php. Für phpguete."""
    return _lauf(text.replace("\r\n", "\n")).get("maske", "")


def zeichenketten(code):
    """Jede Zeichenkette des Codes, aus einer mit Werten darin ("… {$x} …", Heredoc) jedes Stück zwischen den Werten,
    in ihrer Folge; seit Welle S87 (Kit-BL-605) am Schluss jede Strecke HTML außerhalb von PHP, der Text einer Seite.
    Ohne php oder bei einem Abbruch keine."""
    return [s for k in _ketten(code) for s in k["stuecke"]]


def muster(code):
    """Jede Zeichenkette des Codes als Muster wie selbstpruefung.muster: jeder Wert darin als <>, Leerraum zu einem
    Leerzeichen. Seit Welle S87 (Kit-BL-605) am Schluss das HTML der Seite als ein Muster, jeder Block in PHP
    dazwischen als <>: So steht „<> Einträge“ in <p><?= $n ?> Einträge</p>."""
    return [" ".join(k["muster"].split()) for k in _ketten(code)]


# Welle S89 (Kit-BL-621): Diese Arten sagen, dass etwas nicht stimmt, womit niemand rechnet; EVENTUELL nur, wenn der
# Block try die Datenbank braucht (new DateTimeImmutable wirft bei einem falschen Datum eine Exception, und return false
# ist dann richtig).
UNERWARTET = {"PDOException", "Throwable", "Error"}
EVENTUELL = {"Exception", "RuntimeException"}


def stille_faenge(code):
    """Jedes catch, das einen unerwarteten Fehler verschluckt: Liste (Zeile, Arten). Still heißt, sein Block gibt den
    Fehler weder weiter noch sagt er ihn jemandem (php/phpteile.php, faenge), etwa catch (PDOException) mit nur
    $liste = []; darin. In `Feld N` zeigte eine Seite so eine leere Liste, wenn die Datenbank nicht erreichbar war.
    Ein Merker darin, den der Code danach liest ($db_fehler = true;), sagt ihn: So behob ihn Frank in der Probe."""
    faenge = _lauf(_mit_kopf(code).replace("\r\n", "\n")).get("faenge", [])
    return [(f["zeile"], f["arten"]) for f in faenge if not f["laut"]
            and (UNERWARTET & set(f["arten"]) or (f["datenbank"] and EVENTUELL & set(f["arten"])))]


def syntaxfehler(code):
    """Der Syntaxfehler eines Codes nach php -l (über stdin) in einer Zeile: Zeile <n>: <Fehler> (in: <die Zeile des
    Codes>); None, wenn er passt. Ohne php der Satz, dass es fehlt."""
    php = shutil.which("php")
    if not php:
        return "PHP fehlt: php ist nicht im PATH."
    code = code.replace("\r\n", "\n")
    try:
        lauf = subprocess.run([php, "-l", "-d", "display_errors=stderr"], input=code, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=FRIST_S, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"php -l nicht gelaufen: {e}"
    if lauf.returncode == 0:
        return None
    text = " ".join((lauf.stderr + " " + lauf.stdout).split())
    m = re.search(r"(?:PHP )?(Parse error|Fatal error):\s*(.*?) in Standard input code on line (\d+)", text)
    if not m:
        return text.replace("Errors parsing Standard input code", "").strip() or f"php -l: Code {lauf.returncode}"
    nummer = int(m.group(3))
    zeilen = code.split("\n")
    zeile = zeilen[nummer - 1].strip() if 0 < nummer <= len(zeilen) else ""
    return f"Zeile {nummer}: {m.group(1)}: {m.group(2)}" + (f" (in: {zeile[:100]})" if zeile else "")
