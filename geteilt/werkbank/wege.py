"""werkbank.toml: der Stack des Projekts — und kein Weg.

In `Feld H` trug werkbank.toml auch die Wege je Rolle (Tabelle [wege]). Im Kit
gibt den Weg nur das Kit: die Konfiguration (`TEAM_WEG_<ROLLE>`) oder ein
Zuruf, an die Werkbank weitergereicht als `--entfernt` bzw. als Schalter
`WERKBANK_OPENROUTER` (Skizze H, Welle S3; Entscheid des Owners vor S5:
„werkbank.toml ohne [wege]“). Steht die Tabelle noch in einer Datei, gilt sie
nicht — `alte_wege` sagt das, statt sie still zu uebergehen.
"""
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

DATEI = "werkbank.toml"
PWSHPRUEFER = Path(__file__).resolve().parent / "pwsh" / "pwshpruefer.ps1"


@dataclass(frozen=True)
class Sprache:
    """Eine Sprache des Produkts, deren Tests pytest sind (Skizze H, Welle S8a, BL-385): die Endung der Dateien unter
    src/, die Sprache des Codezauns im Bauauftrag, der Name im Satz „in einem <projekt>-Projekt“, der Befehl der
    Syntaxprüfung vor den Tests (die Datei kommt als letztes Argument dazu; leer: keine eigene) und das Muster einer
    Funktion oberster Ebene (der Name in Gruppe 1 oder 2). Seit Welle S9c dazu die Prüfung der Mindestqualität im Bau
    (guete.py): das Programm und seine festen Regeln, die Datei kommt als letztes Argument dazu; leer: keine."""
    name: str
    endung: str
    zaun: str
    projekt: str
    syntax: tuple
    funktion: str
    guete: tuple = ()
    seite: bool = False  # Welle S84a (Kit-BL-582): eine Seite in PHP, die die Stufe als Ganzes schreibt
    datei: str = ""  # Welle S92 (Kit-BL-396): die Datei der Stufe; in Flutter hängt an ihrem Ordner, was sie laden darf


# Welle S75a (Kit-BL-395): JavaScript als ES-Module unter src/, die Tests bleiben pytest und rufen den Code über die
# Brücke zu Node (js/jsbruecke.py, im Projekt unter tests/). node --check prüft ein Modul .js nur, wenn die
# package.json des Projekts "type": "module" trägt (Node 20 meldet sonst manchen Syntaxfehler nicht); das Kit legt
# sie an. Ohne npm liegt kein Werkzeug für die Mindestqualität auf der Maschine; seit Welle S75e prüft die Werkbank
# selbst, mit den Regeln aus den Karten (jsguete.py, guete.EIGENE).
# Welle S9c: Die Regeln der Mindestqualität legt die Werkbank fest, nicht die Fassung des Werkzeugs und nicht das
# Projekt — shellcheck ab der Stufe info (darin das Quoting), ruff --isolated mit E4, E7, E9, F und B ohne B905.
SPRACHEN = {
    "python": Sprache("python", ".py", "python", "Python", (), r"^(?:async[ \t]+)?def[ \t]+([A-Za-z_]\w*)",
                      ("ruff", "check", "--isolated", "--no-cache", "--output-format=concise",
                       "--select=E4,E7,E9,F,B", "--ignore=B905", "--target-version=py311")),
    "bash": Sprache("bash", ".sh", "bash", "Bash", ("bash", "-n"),
                    r"^(?:function[ \t]+)?([A-Za-z_][\w:.-]*)[ \t]*\(\)|^function[ \t]+([A-Za-z_][\w:.-]*)",
                    ("shellcheck", "--shell=bash", "--severity=info", "--format=gcc")),
    "js": Sprache("js", ".js", "javascript", "JavaScript", ("node", "--check"),
                  r"^(?:export[ \t]+(?:default[ \t]+)?)?(?:async[ \t]+)?function\*?[ \t]*([A-Za-z_$][\w$]*)|"
                  r"^(?:export[ \t]+)?(?:const|let|var)[ \t]+([A-Za-z_$][\w$]*)[ \t]*=", ("jsguete",)),
    # Welle S84a (Kit-BL-582): PHP 8.4 ohne Composer, Seiten auf dem Server, die Datenbank MariaDB über PDO; die Tests
    # bleiben pytest und rufen den Code über die Brücke zu PHP (php/phpbruecke.py, im Projekt unter tests/). php -l
    # prüft die Syntax; die Mindestqualität prüft die Werkbank selbst (phpguete.py, guete.EIGENE).
    "php": Sprache("php", ".php", "php", "PHP", ("php", "-l"),
                   r"^(?:function[ \t]+&?[ \t]*([A-Za-z_]\w*)[ \t]*\(|const[ \t]+([A-Za-z_]\w*)[ \t]*=)",
                   ("phpguete",)),
    # Welle S92 (Kit-BL-396): eine App in Flutter (Dart). Der Code liegt wie überall unter src/ (lib ist ein Verweis
    # darauf, flutterprojekt.py), die Tests bleiben pytest und rufen ihn über die Brücke zu Flutter
    # (flutter/flutterbruecke.py, im Projekt unter tests/). dart format liest jede Datei und scheitert an einem
    # Syntaxfehler; die Mindestqualität prüft die Werkbank selbst, samt dem Prüfer von Dart (dartguete.py).
    "flutter": Sprache("flutter", ".dart", "dart", "Flutter",
                       ("dart", "--suppress-analytics", "format", "--output=none"),
                       r"^(?!(?:if|for|while|switch|return|import|export|part|library|typedef|assert|catch)\b)"
                       r"(?:external[ \t]+)?(?:[\w$.]+(?:<[^\n=;{]*?>)?\??[ \t]+)?(?:get[ \t]+)?"
                       r"([A-Za-z_$][\w$]*)[ \t]*(?:<[^\n(]*>)?[ \t]*(?:\(|=>)|"
                       r"^(?:(?:abstract|base|final|interface|sealed|mixin)[ \t]+)*(?:class|enum|mixin|extension)[ \t]+"
                       r"([A-Za-z_$][\w$]*)", ("dartguete",)),
    # Welle S110 (Kit-BL-387): PowerShell 7. Die Tests bleiben pytest und rufen den Code über die Brücke zu PowerShell
    # (pwsh/pwshbruecke.py, im Projekt unter tests/). Syntax und Mindestqualität prüft die Werkbank am Syntaxbaum von
    # PowerShell selbst (pwsh/pwshpruefer.ps1, pwshguete.py); PSScriptAnalyzer käme aus dem Netz.
    "pwsh": Sprache("pwsh", ".ps1", "powershell", "PowerShell",
                    ("pwsh", "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(PWSHPRUEFER)),
                    r"(?i)^(?:(?:function|filter)[ \t]+(?:(?:script|global):)?([^\s({]+)|"
                    r"(?:(?:class|enum)[ \t]+|\$(?:script:)?(?!\w+Preference\b))(\w+)(?=[ \t]*(?:=(?!=)|[{:]|$)))",
                    ("pwshguete",)),
}
# Welle S75a (Kit-BL-395): Dateien, die ein Projekt einer Sprache als Ganzes schreibt, ohne Teile: die Seite und ihr
# Stil neben den Modulen in JavaScript. Ihr Zaun im Bauauftrag und in den Vorlagen.
GANZE = {"js": {".html": "html", ".css": "css"}, "php": {".css": "css"}}  # Welle S84a: der Stil der Seiten
# dart gilt nur in bau, mit eigenem Testlauf (dart test, K40); bis Welle S92 galt das auch für flutter.
STACKS = (*SPRACHEN, "dart")


def sprache(stack):
    """Die Sprache zu einem Stack aus SPRACHEN; None bei dart."""
    return SPRACHEN.get(stack)


def sprache_aus_dateien(pfade):
    """Die Sprache der Dateien eines Auftrags (Welle S8c2): eine aus SPRACHEN außer python, wenn jede Datei ihre Endung
    trägt oder (Welle S75c) eine ganze Datei der Sprache ist (GANZE: in JavaScript Seite und Stil), sonst python; ein
    Pfad darf hinter einem Leerzeichen die Namen der Teile tragen."""
    pfade = [p.split(" ", 1)[0] for p in pfade]
    return next((s for s in SPRACHEN.values() if s.name != "python" and pfade
                 and all(p.endswith((s.endung, *GANZE.get(s.name, {}))) for p in pfade)), SPRACHEN["python"])


def zaun(pfad):
    """Der Codezaun einer Datei (Welle S75c): bei einer ganzen Datei (GANZE) ihrer, etwa html, sonst der ihrer Sprache;
    ein Pfad darf hinter einem Leerzeichen die Namen der Teile tragen."""
    pfad = pfad.split(" ", 1)[0]
    ganz = next((z for ganze in GANZE.values() for e, z in ganze.items() if pfad.endswith(e)), None)
    return ganz or sprache_aus_dateien([pfad]).zaun


def endungen(stack="python"):
    """Die Endungen der Dateien unter src/, die die Prüfrollen lesen (Welle S75c): je Sprache aus SPRACHEN ihre, dazu
    die ganzen Dateien des Stacks (GANZE: in JavaScript Seite und Stil, sonst keine)."""
    return (*(s.endung for s in SPRACHEN.values()), *GANZE.get(stack, {}))


def funktionen(sprache, text):
    """Die Namen der Funktionen oberster Ebene in text, nach dem Muster der Sprache, in ihrer Folge."""
    return [next(g for g in m.groups() if g) for m in re.finditer(sprache.funktion, text, re.M)]


class WegFalsch(Exception):
    """werkbank.toml passt nicht (Exit 3)."""


def _lies(wurzel):
    """Die Tabellen der Datei, {} ohne Datei; WegFalsch, wenn sie sich nicht lesen laesst."""
    p = Path(wurzel) / DATEI
    if not p.exists():
        return {}
    try:
        return tomllib.loads(p.read_text(encoding="utf-8-sig"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, OSError) as e:
        raise WegFalsch(f"{DATEI} nicht lesbar: {e}")


def stack(wurzel):
    """Stack aus werkbank.toml, Tabelle [techstack], Schlüssel stack: ohne Datei, Tabelle oder Schlüssel
    python; ein Wert aus STACKS der Wert; jeder andere Wert WegFalsch. Ein ausdrückliches python gilt wie keins —
    die Vorlage trägt es, und bis Welle S8a endete bau daran mit Exit 3 (BL-390)."""
    tabelle = _lies(wurzel).get("techstack")
    if not isinstance(tabelle, dict):
        return "python"
    wert = tabelle.get("stack")
    if wert is None:
        return "python"
    if wert in STACKS:
        return wert
    raise WegFalsch(f"{DATEI}: stack = {wert}: erlaubt sind {', '.join(STACKS)}")


def stack_oder_python(wurzel):
    """Der Stack wie stack() (Welle S75c); eine werkbank.toml, die sich nicht lesen lässt oder einen fremden Wert
    trägt, zählt wie keine. Die Prüfrollen lesen daran nur, welche Dateien zum Produkt gehören; was falsch ist, meldet
    bau."""
    try:
        return stack(wurzel)
    except WegFalsch:
        return "python"


def alte_wege(wurzel):
    """Ein Satz, wenn werkbank.toml noch eine Tabelle [wege] traegt, sonst None. Eine unlesbare Datei
    meldet stack(), nicht diese Pruefung."""
    try:
        daten = _lies(wurzel)
    except WegFalsch:
        return None
    if "wege" not in daten:
        return None
    return (f"{DATEI}: Die Tabelle [wege] gilt im Kit nicht — den Weg gibt das Kit "
            f"(TEAM_WEG_<ROLLE> in team.config oder ein Zuruf); die Tabelle kann weg.")
