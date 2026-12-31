"""Die Ordner des Projekts aus der Konfiguration des Kits (Skizze H, Welle S5a).

In `Feld H` standen sie fest im Code: src/, tests/, plans/, dazu messstand/
als weiterer Produktivcode. Im Kit kommen sie aus team.config — der Einstieg
reicht sie der Werkbank in die Umgebung:

  TEAM_PRODUKTIVCODE   der Produktivcode (src)
  TEAM_TEST_ORDNER     die Tests, auch die Ziele der Abnahmetests (tests)
  TEAM_PLAN_ORDNER     Plaene und Abnahmequellen, nie Ziel eines Bauauftrags (plans)
  TEAM_WEITERER_CODE   weiterer Code ausserhalb des Produktivcodes, durch Leerzeichen
                       getrennt, Ordner und einzelne Dateien (leer)

Fuer die Pruefrollen (Welle S5b), wie team.config sie ableitet:

  TEAM_BEUTEBUCH         das Beutebuch (<Plan-Ordner>/beutebuch.md)
  TEAM_ERMITTLUNGSAKTEN  Axels Akten (<Plan-Ordner>/ermittlungsakten)
  TEAM_CHANGELOG         Franks Eintrag unter ### Fixes (CHANGELOG.md)
  TEAM_FIX_PRAEFIX       der Anfang von Franks Fix-Commit (fix(uat))

Ohne Wert gilt die Vorgabe des Kits. Geliefert wird je Ordner ein relativer
Pfad mit `/`, ohne `./` davor und ohne `/` dahinter.

Dazu die Daten der Maschine, nie im Repo (Welle S5d): WERKBANK_HEIM, Vorgabe
~/.werkbank — die Verlaeufe von Stresstest und Benchmark, die Datensaetze der
Benchmarks und die Arbeitsordner des Messstands.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# So ruft der Mensch Python auf. Unter Windows ist python3 nur ein Platzhalter, der den Store öffnet (Kit-BL-737).
PYTHON = "python" if os.name == "nt" else "python3"
# Ein Ordner zum Ausprobieren, so wie ihn der Berater in seiner Shell schreibt (Welle S114, Kit-BL-387)
WEGWERF = "$env:TEMP" if os.name == "nt" else "/tmp"
# Das alte Projekt, nur zum Nachlesen (Welle S120, Kit-BL-763); an der Marke in seiner .gitattributes erkennt es das Kit
LEGACY, LEGACY_MARKE = "legacy", "Kit-BL-763"
VORGABE = {"TEAM_PRODUKTIVCODE": "src", "TEAM_TEST_ORDNER": "tests", "TEAM_PLAN_ORDNER": "plans"}
VARIABLEN = ("TEAM_PRODUKTIVCODE", "TEAM_TEST_ORDNER", "TEAM_PLAN_ORDNER", "TEAM_WEITERER_CODE",
             "TEAM_BEUTEBUCH", "TEAM_ERMITTLUNGSAKTEN", "TEAM_CHANGELOG", "TEAM_FIX_PRAEFIX")


def editor():
    """Der Befehl, mit dem der Mensch eine Datei im Editor öffnet: codium, und code, wenn nur VS Code da ist (Welle
    S115, Kit-BL-741). Im Feld nannte die Handabnahme codium auf einer Maschine mit VS Code."""
    return "code" if shutil.which("code") and not shutil.which("codium") else "codium"


def fuer_hier(text):
    """Eine Karte oder ein Satz mit dem Namen von Python auf dieser Maschine (Kit-BL-737): Geschrieben steht dort
    python3."""
    return re.sub(r"\bpython3(?= )", PYTHON, text)


def ausgabe_utf8():
    """stdout und stderr in UTF-8 wie bei den Werkzeugen in team/tools (Kit-BL-133): In eine Pipe oder Datei schreibt
    Python unter Windows sonst cp1252, und programmstufe.py, langlauf.py, guete.py, der Vermittler und Cline lesen
    UTF-8 (Kit-BL-736)."""
    for ausgabe in (sys.stdout, sys.stderr):
        ausgabe.reconfigure(encoding="utf-8", errors="replace")


def mit_text(aufruf, was):
    """Der Aufruf mit einem Text dahinter, wie ihn der Berater in seinem Terminal in einem Stück schreibt (Welle S121,
    Kit-BL-774): in Bash als Heredoc, dessen Text Bash nicht anfasst; unter Windows (Cline nimmt dort Windows
    PowerShell) als Here-String, mit Umlauten nur, wenn $OutputEncoding UTF-8 ist."""
    if os.name == "nt":
        return f"$OutputEncoding = [Text.UTF8Encoding]::new(); @'\n{was}\n'@ | {aufruf}"
    return f"{aufruf} <<'ENDE'\n{was}\nENDE"


def eingabe():
    """Der Text, der hinter dem Aufruf steht (mit_text), aus der Standardeingabe in UTF-8; "" ohne ihn und in einem
    Terminal, denn dort wartete der Befehl darauf, dass jemand tippt."""
    try:
        if sys.stdin is None or sys.stdin.isatty():
            return ""
        roh = getattr(sys.stdin, "buffer", sys.stdin).read()
    except (OSError, ValueError):
        return ""
    text = roh.decode("utf-8", errors="replace") if isinstance(roh, bytes) else roh
    return text.lstrip("\ufeff").replace("\r\n", "\n").strip("\n")


def committen(wurzel, pfade, nachricht):
    """Committet genau pfade (relativ zu wurzel), nichts, was sonst offen ist; "" oder die Meldung von Git. Steht alles
    schon so in Git, ist nichts zu tun."""
    def git(*args):
        return subprocess.run(["git", "-C", str(wurzel), *args], capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
    pfade = [str(p) for p in pfade]
    r = git("add", "--", *pfade)
    if r.returncode == 0 and git("status", "--porcelain", "--", *pfade).stdout.strip():
        r = git("commit", "-q", "-m", nachricht, "--", *pfade)
    return "" if r.returncode == 0 else (r.stderr or r.stdout).strip() or f"git endete mit {r.returncode}"


def ohne_projekt(umgebung):
    """Die Umgebung ohne die Ordner des Projekts (VARIABLEN): fuer einen Bau in einem fremden Repo, das wie die
    Aufgaben des Messstands die Vorgabe src/, tests/, plans/ hat (Welle S5d)."""
    return {k: v for k, v in umgebung.items() if k.upper() not in VARIABLEN}


def heim():
    """Die Daten der Maschine (Welle S5d): WERKBANK_HEIM, Vorgabe ~/.werkbank."""
    return Path(os.environ.get("WERKBANK_HEIM") or Path.home() / ".werkbank")


def _norm(wert):
    wert = (wert or "").strip().replace("\\", "/")
    while wert.startswith("./"):
        wert = wert[2:]
    return wert.rstrip("/")


def _ordner(name):
    return _norm(os.environ.get(name)) or VORGABE[name]


def produktivcode():
    return _ordner("TEAM_PRODUKTIVCODE")


def testordner():
    return _ordner("TEAM_TEST_ORDNER")


def planordner():
    return _ordner("TEAM_PLAN_ORDNER")


def weiterer_code():
    """Die Eintraege aus TEAM_WEITERER_CODE, normalisiert; leer ohne Wert."""
    return [w for w in (_norm(t) for t in (os.environ.get("TEAM_WEITERER_CODE") or "").split()) if w]


def unter(pfad, ordner):
    """Liegt der relative Pfad (mit `/`) unter dem Ordner? Gross- und Kleinschreibung wie unter Windows egal."""
    teile, oben = _norm(pfad).casefold().split("/"), ordner.casefold().split("/")
    return len(teile) > len(oben) and teile[:len(oben)] == oben


def altes_projekt(wurzel):
    """Liegt unter legacy/ ein altes Projekt, das `legacy holen` hergeholt hat? Ein eigener Ordner dieses Namens gehört
    zum Programm und seinen Tests."""
    try:
        return LEGACY_MARKE in (Path(wurzel) / LEGACY / ".gitattributes").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def beutebuch():
    return _norm(os.environ.get("TEAM_BEUTEBUCH")) or f"{planordner()}/beutebuch.md"


def beutebuch_archiv():
    """Wie beutebuch.py des Kits: <Plan-Ordner>/beutebuch-archiv.md."""
    return f"{planordner()}/beutebuch-archiv.md"


def ermittlungsakten():
    return _norm(os.environ.get("TEAM_ERMITTLUNGSAKTEN")) or f"{planordner()}/ermittlungsakten"


def frank_ordner():
    """Franks Auftraege, einer je Fund: <Plan-Ordner>/frank."""
    return f"{planordner()}/frank"


def changelog():
    return _norm(os.environ.get("TEAM_CHANGELOG")) or "CHANGELOG.md"


def fix_praefix():
    return (os.environ.get("TEAM_FIX_PRAEFIX") or "").strip() or "fix(uat)"

