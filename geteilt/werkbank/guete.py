"""Die Mindestqualität im Bau (Skizze H, Welle S9c, Kit-BL-397): shellcheck für Bash, ruff für Python.

Der Owner, wörtlich: „Mindestens eine gute bis sehr gute Programmierqualität gewährleisten können.“ Die Karten des
Wissens sagen dem Modell, wie das Projekt programmiert (Wellen S9a und S9b); diese Prüfung hält die Untergrenze. Nach
dem Anwenden einer Änderung und vor den Abnahmetests prüft bau jede geänderte Datei der Sprache mit dem Werkzeug aus
der Tabelle der Sprachen (wege.SPRACHEN, Feld guete). Es zählt nur, was die Änderung neu hineinbringt: Ein Befund,
den die Datei vorher schon an derselben Zeile hatte, gilt als alt. Sonst scheiterte jede Stufe an altem Code, den das
Modell nicht angefasst hat. Ein neuer Befund ist ein gescheiterter Versuch, und das Modell bekommt ihn. Fehlt das
Werkzeug, endet es mit einem eigenen Fehler oder nicht in der Frist, sagt es das Log, und der Versuch geht weiter.

Die Regeln legt die Werkbank fest, nicht die Fassung des Werkzeugs und nicht das Projekt: shellcheck ab der Stufe info
(darin das Quoting, SC2086), ruff --isolated mit E4, E7, E9, F und B ohne B905, für Python 3.11. Das Programm nennt
die Umgebungsvariable WERKBANK_<PROGRAMM> (WERKBANK_SHELLCHECK, WERKBANK_RUFF), sonst kommt es aus dem PATH; die Tests
der Werkbank setzen sie auf eine Attrappe oder ins Leere.

Seit Welle S75e (Kit-BL-395) prüft die Werkbank JavaScript selbst (EIGENE: jsguete.py, mit dem Python, das sie
fährt): Ohne npm liegt dafür kein Werkzeug auf der Maschine.
Seit Welle S84a (Kit-BL-582) ebenso PHP (phpguete.py): Ohne Composer liegt kein Werkzeug wie PHPStan da.
Seit Welle S92 (Kit-BL-396) Dart (dartguete.py): eigene Regeln und dart analyze in der Werkstatt der Brücke. Dart
versteht eine Datei nur mit ihren Nachbarn, darum nennt GUETE_WURZEL einer eigenen Prüfung das Projekt, wenn sie den
alten Stand einer Datei in einem leeren Ordner prüft. Seit Welle S110 (Kit-BL-387) PowerShell (pwshguete.py), ebenso.

Seit Welle S105 (Kit-BL-723) prüft sie in jeder Sprache auch, was kein Werkzeug sieht und im fertigen Programm falsch ist
(selbst): ein Datum, das nur auf 31 und 12 geprüft wird, und in Python eine Datei mit eigenen Trennzeichen.
"""
import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

FRIST_S = 120
HOECHSTENS = 10
_BEFUND = re.compile(r"^(?P<pfad>.+?):(?P<zeile>\d+):(?P<spalte>\d+): (?P<rest>.+)$")
_SC = re.compile(r"\s*\[(SC\d+)\]$")
_STUFE = re.compile(r"^(?:note|info|style|warning|error): ")
# Welle S61 (Kit-BL-543): Im Feld meldete ruff F401 für import sys, weil der Startblock fehlte; der nächste Versuch
# schrieb # noqa: F401 dahinter und kam durch. Ein neues Abschalten einer Prüfung ist darum selbst ein Befund.
ABSCHALTEN = re.compile(r"#\s*(?:noqa\b|ruff\s*:\s*noqa|type\s*:\s*ignore|shellcheck\s+disable|pylint\s*:\s*disable)"
                        r"|//\s*ignore(?:_for_file)?\s*:\s*\w", re.I)  # Dart (Welle S92, Kit-BL-396)


@dataclass(frozen=True)
class Befund:
    """Ein Befund des Werkzeugs: die Zeile in der Datei, die Regel und ihre Meldung."""
    zeile: int
    code: str
    meldung: str

    def text(self):
        """Der Befund in einer Zeile für das Modell: Zeile, Regel, Meldung."""
        return f"Zeile {self.zeile}: {self.code} {self.meldung}"


# Welle S75e (Kit-BL-395): Prüfungen der Werkbank selbst, je Name ihr Modul neben diesem; das Programm ist das Python,
# das die Werkbank fährt
EIGENE = {"jsguete": Path(__file__).resolve().with_name("jsguete.py"),
          # Welle S84a (Kit-BL-582): PHP ohne Composer
          "phpguete": Path(__file__).resolve().with_name("phpguete.py"),
          "dartguete": Path(__file__).resolve().with_name("dartguete.py"),  # Welle S92 (Kit-BL-396)
          "pwshguete": Path(__file__).resolve().with_name("pwshguete.py")}  # Welle S110 (Kit-BL-387)
# Diese beiden verstehen eine Datei nur mit ihren Nachbarn
MIT_NACHBARN = ("dartguete", "pwshguete")


def programm(sprache):
    """Das Programm der Prüfung einer Sprache: WERKBANK_<NAME> oder der Name aus der Tabelle, über den PATH gesucht;
    bei einer eigenen Prüfung (EIGENE) das Python der Werkbank; None, wenn die Sprache keine Prüfung hat oder das
    Programm fehlt."""
    if sprache is None or not sprache.guete:
        return None
    name = sprache.guete[0]
    if name in EIGENE:
        return sys.executable if EIGENE[name].is_file() else None
    return shutil.which(os.environ.get(f"WERKBANK_{name.upper()}") or name)


def befehl(sprache, pfad):
    """Der Befehl der Prüfung ohne die Datei: das Programm pfad, bei einer eigenen Prüfung ihr Modul, dann die festen
    Regeln aus der Tabelle (Welle S75e)."""
    name = sprache.guete[0]
    return [pfad, *([str(EIGENE[name])] if name in EIGENE else []), *sprache.guete[1:]]


def befunde(ausgabe):
    """Die Befunde aus der Ausgabe von shellcheck (-f gcc) oder ruff (concise), in ihrer Folge; andere Zeilen fallen
    weg."""
    ergebnis = []
    for zeile in ausgabe.splitlines():
        m = _BEFUND.match(zeile.strip())
        if not m:
            continue
        rest = m["rest"]
        sc = _SC.search(rest)
        if sc:
            code, meldung = sc.group(1), _STUFE.sub("", rest[:sc.start()])
        else:
            code, _, meldung = rest.partition(" ")
            code, meldung = code.rstrip(":"), meldung.removeprefix("[*] ")
        ergebnis.append(Befund(int(m["zeile"]), code, meldung.strip()))
    return ergebnis


def _pruefe(befehl, ordner, rel, projekt=None):
    """(Code, Ausgabe) der Prüfung der Datei rel im Ordner; Code None, wenn sie nicht in FRIST_S endet. projekt: der
    Ordner des Projekts für GUETE_WURZEL, wenn die Datei nicht darin liegt (Welle S92)."""
    umgebung = {**os.environ, "GUETE_WURZEL": str(Path(projekt).resolve())} if projekt else None
    try:
        lauf = subprocess.run([*befehl, rel], cwd=ordner, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=FRIST_S, check=False, env=umgebung)
    except subprocess.TimeoutExpired:
        return None, ""
    return lauf.returncode, lauf.stdout + lauf.stderr


def _schluessel(befund, zeilen):
    """Regel, Meldung und der Text der Zeile: so erkennt neue einen alten Befund, auch wenn er weitergerutscht ist."""
    text = zeilen[befund.zeile - 1].strip() if 0 < befund.zeile <= len(zeilen) else ""
    return befund.code, befund.meldung, text


def abgeschaltet(wurzel, rel, vorher=None):
    """Die Zeilen, in denen die Änderung eine Prüfung neu abschaltet (ABSCHALTEN), je als Befund mit dem Code noqa;
    eine Zeile, die die Datei vorher schon genau so trug, ist alt."""
    try:
        zeilen = (Path(wurzel) / rel).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    alt = {}
    for z in (vorher.decode("utf-8", "replace").splitlines() if vorher is not None else []):
        if ABSCHALTEN.search(z):
            alt[z.strip()] = alt.get(z.strip(), 0) + 1
    befunde_neu = []
    for nr, z in enumerate(zeilen, 1):
        if not ABSCHALTEN.search(z):
            continue
        if alt.get(z.strip(), 0) > 0:
            alt[z.strip()] -= 1
            continue
        befunde_neu.append(Befund(nr, "noqa", "schaltet eine Prüfung ab; behebe den Befund, statt ihn abzuschalten"))
    return befunde_neu


# Welle S105 (Kit-BL-723): In der Sprachrunde war ein Programm in Python fertig, jeder Test grün, Harry und Marv waren
# zufrieden. Von Hand bedient nahm es den 31.02.2026 an, denn der Plan prüfte den Tag auf 1 bis 31 und den Monat auf 1
# bis 12. Seine Datei hatte je Eintrag eine Zeile mit Tabs: Harry fand den Tab im Namen und danach den Zeilenumbruch;
# nach beiden Fixes machte ein \r sie noch immer unlesbar, und aus C:\neu waren zwei Zeilen geworden.
KALENDER = {  # je Sprache, was den Kalender kennt, und der Rat ohne ihn
    "python": (r"\b(?:strptime|fromisoformat|monthrange|calendar)\b|\bdate(?:time)?\(",
               'nimm datetime.strptime(text, "%d.%m.%Y"), es wirft dann ValueError'),
    "js": (r"\bnew Date\(|\bDate\.(?:UTC|parse)\(",
           "nimm const d = new Date(jahr, monat - 1, tag); den Tag gibt es nur, wenn d.getDate() === tag ist"),
    "php": (r"\bcheckdate\(|\bDateTime|\bstrtotime\(|\bdate_create", "nimm checkdate($monat, $tag, $jahr)"),
    "flutter": (r"\bDateTime\b", "nimm DateTime.utc(jahr, monat, tag); den Tag gibt es nur, wenn danach .day == tag ist"),
    "bash": (r"\bdate\b[^|;&]*\s(?:-d|--date)", 'nimm date -d "$jahr-$monat-$tag" +%F, es scheitert dann'),
    "pwsh": (r"(?i)\[(?:System\.)?Date(?:Time|Only)\]|\bGet-Date\b|ParseExact",
             "nimm [datetime]::TryParseExact($text, 'dd.MM.yyyy', [cultureinfo]::InvariantCulture, 'None', [ref]$datum)"),
}


def _bis(grenze, muster):
    """Der Vergleich einer Zahl mit ihrer Grenze (<= 31, > 31, < 32, -gt 31, range(1, 32)) oder dasselbe als Muster."""
    drueber = grenze + 1
    return re.compile(rf"(?:<=|(?<![=-])>|-(?:le|gt)\s)\s*{grenze}\b|(?:<|>=|-(?:lt|ge)\s)\s*{drueber}\b"
                      rf"|\b{grenze}\s*(?:>=|<(?!=))|\brange\(\s*1\s*,\s*{drueber}\s*\)|{muster}")


_BIS_31, _BIS_12 = _bis(31, r"3\[0-?1\]"), _bis(12, r"1\[0-?1?2\]")
_MIT_JAHR = re.compile(r"jahr|year|datum|date|j{4}|y{4}", re.I)
_MONATE_VON_HAND = re.compile(r"\b(?:28|29)\b")
UMKREIS = 10
TRENNER = {"\t": "\\t", ";": ";", "|": "|"}  # "|".join baut meist ein Muster, darum zählt es nur in einer f-Zeichenkette


def _datum(name, zeilen):
    """Je Stelle, die ein Datum nur auf 31 und 12 prüft, ein Befund: beide Grenzen und ein Jahr im UMKREIS, aber nichts,
    was den Kalender kennt (KALENDER), und keine Länge des Februars."""
    kalender, rat = KALENDER.get(name, (None, ""))
    funde, bis = [], 0
    for nr, zeile in enumerate(zeilen, 1) if kalender else ():
        if nr <= bis or not _BIS_31.search(zeile):
            continue
        umkreis = "\n".join(zeilen[max(0, nr - 1 - UMKREIS):nr + UMKREIS])
        if (_BIS_12.search(umkreis) and _MIT_JAHR.search(umkreis) and not re.search(kalender, umkreis)
                and not _MONATE_VON_HAND.search(umkreis)):
            funde.append(Befund(nr, "datum", "Tag und Monat sind nur auf 31 und 12 geprüft, so geht auch der 31.02. "
                                f"durch; {rat}"))
            bis = nr + UMKREIS
    return funde


def _fest(knoten):
    """Der Text eines Knotens, wenn er eine feste Zeichenkette ist, sonst None."""
    return knoten.value if isinstance(knoten, ast.Constant) and isinstance(knoten.value, str) else None


def _eigene_datei(text):
    """In Python: eine Datei, die der Code mit eigenen Trennzeichen schreibt und wieder zerlegt (split), und ein
    Zeilenumbruch, den er durch \\n ersetzt und zurück, ohne auf ein \\n zu achten, das schon im Text stand."""
    try:
        alle = list(ast.walk(ast.parse(text)))
    except (SyntaxError, ValueError):
        return []
    rufe = [k for k in alle if isinstance(k, ast.Call) and isinstance(k.func, ast.Attribute)]
    namen = {k.func.attr for k in rufe} | {k.func.id for k in alle if isinstance(k, ast.Call)
                                          and isinstance(k.func, ast.Name)}
    geschrieben = {_fest(k.func.value) for k in rufe if k.func.attr == "join"} - {"|"}
    for k in alle:
        if isinstance(k, ast.JoinedStr):
            geschrieben |= {_fest(teil) for teil in k.values}
    funde = []
    if namen & {"write", "write_text", "writelines"} and not re.search(r"^\s*(?:import|from)\s+csv\b", text, re.M):
        for k in rufe:
            zeichen = _fest(k.args[0]) if k.args else None
            if k.func.attr in ("split", "rsplit") and zeichen in TRENNER and zeichen in geschrieben:
                t = TRENNER[zeichen]
                funde.append(Befund(k.lineno, "format", f"die Datei hat eigene Trennzeichen (split('{t}')): Ein Tab, "
                                    "Semikolon oder Zeilenumbruch in einem Text macht sie unlesbar. Speichere JSON; nennt "
                                    f"die Schnittstelle diese Form, nimm das Modul csv (delimiter='{t}', "
                                    "lineterminator='\\n', die Datei geöffnet mit newline='')"))
                break
    ersetzt = {(_fest(k.args[0]), _fest(k.args[1])): k.lineno for k in rufe if k.func.attr == "replace" and len(k.args) == 2}
    if ("\n", "\\n") in ersetzt and ("\\n", "\n") in ersetzt:
        funde.append(Befund(ersetzt["\\n", "\n"], "format", "aus einem \\n, das schon im Text stand (etwa C:\\neu), wird so "
                            "ein Zeilenumbruch. Speichere JSON oder nimm das Modul csv, statt Zeichen zu ersetzen"))
    return funde


def selbst(sprache, wurzel, rel, vorher=None):
    """Die Befunde, die kein Werkzeug der Sprache kennt (Welle S105, Kit-BL-723): _datum in jeder Sprache, _eigene_datei in
    Python. Was die Datei vorher an derselben Zeile schon hatte, ist alt."""
    try:
        jetzt = (Path(wurzel) / rel).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    name, alt = getattr(sprache, "name", ""), set()
    if vorher is not None:
        frueher = vorher.decode("utf-8", "replace")
        alt = {_schluessel(b, frueher.splitlines()) for b in _selbst(name, frueher)}
    return [b for b in _selbst(name, jetzt) if _schluessel(b, jetzt.splitlines()) not in alt]


def _selbst(name, text):
    """Alle Befunde aus selbst in einem Text, nach Zeilen."""
    return sorted(_datum(name, text.splitlines()) + (_eigene_datei(text) if name == "python" else []),
                  key=lambda b: b.zeile)


def _kommt_noch(befund, zeilen):
    """Eine Variable oben im Skript, die noch niemand liest (Welle S105, Kit-BL-714): Eine Stufe legt oft an, was erst
    die nächste braucht; in Dart zählen unused_element und unused_field aus demselben Grund nicht. In der Sprachrunde
    verlangte der Plan in Stufe 1 die Variablen der Stufen 3 und 4, und der Bau wies genau diesen Code fünfmal ab. In
    einer Funktion bleibt es ein Befund."""
    zeile = zeilen[befund.zeile - 1] if 0 < befund.zeile <= len(zeilen) else " "
    return befund.code == "SC2034" and not zeile[:1].isspace()


def neue(sprache, wurzel, rel, vorher=None):
    """Die Befunde, die eine Änderung an rel (relativ zu wurzel) neu hineinbringt, als (befunde, hinweis). vorher sind
    die Bytes der Datei vor der Änderung, None bei einer neuen Datei. Ein Befund ist alt, wenn die Datei vorher einen
    mit derselben Regel, Meldung und Zeile hatte (je alter einer). Der hinweis nennt, warum das Werkzeug nicht prüfte —
    es fehlt, eigener Fehler (Code nicht 0 oder 1), Frist —, und dann stehen nur die Befunde aus selbst da."""
    name, pfad = sprache.guete[0], programm(sprache)
    eigene = selbst(sprache, wurzel, rel, vorher)  # Welle S105 (Kit-BL-723)
    if pfad is None:
        return eigene, f"{name} fehlt"
    befehl_ = befehl(sprache, pfad)
    code, ausgabe = _pruefe(befehl_, wurzel, rel)
    if code is None:
        return eigene, f"{name} endete nicht in {FRIST_S} s"
    if code not in (0, 1):
        erste = next((z.strip() for z in ausgabe.splitlines() if z.strip()), "")
        return eigene, f"{name} Code {code}: {erste[:200]}"
    zeilen = (Path(wurzel) / rel).read_text(encoding="utf-8", errors="replace").splitlines()
    jetzt = [b for b in befunde(ausgabe) if not _kommt_noch(b, zeilen)]
    aus = abgeschaltet(wurzel, rel, vorher) + eigene  # Welle S61 (Kit-BL-543)
    if not jetzt or vorher is None:
        return jetzt + aus, ""
    with tempfile.TemporaryDirectory() as ordner:
        alt_pfad = Path(ordner) / rel
        alt_pfad.parent.mkdir(parents=True, exist_ok=True)
        alt_pfad.write_bytes(vorher)
        mit = {"projekt": wurzel} if name in MIT_NACHBARN else {}  # die Nachbarn der Datei (Welle S92, Kit-BL-396)
        code_alt, ausgabe_alt = _pruefe(befehl_, ordner, rel, **mit)
    alt_zeilen = vorher.decode("utf-8", "replace").splitlines()
    rest = {}
    for b in (befunde(ausgabe_alt) if code_alt in (0, 1) else []):
        k = _schluessel(b, alt_zeilen)
        rest[k] = rest.get(k, 0) + 1
    neu = []
    for b in jetzt:
        k = _schluessel(b, zeilen)
        if rest.get(k, 0) > 0:
            rest[k] -= 1
        else:
            neu.append(b)
    return neu + aus, ""


def meldung(name, rel, neu):
    """Die Befunde einer Datei in einer Zeile für das Modell, höchstens HOECHSTENS, der Rest gezählt."""
    teile = [b.text() for b in neu[:HOECHSTENS]]
    if len(neu) > HOECHSTENS:
        teile.append(f"und {len(neu) - HOECHSTENS} weitere")
    return f"{name} {rel}: " + "; ".join(teile)
