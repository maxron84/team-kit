"""Aufgabe und Repo einer Aufgabe (Vertrag 4, 5, 6, 8 aus plans/team-kaskade-5-benchmarks.md)."""
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

FRIST_TEST_S = 10
NAME_ERLAUBT = re.compile(r"^[A-Za-z0-9_.-]+$")
FREMDE_MODULE = {"pytest", "_pytest", "pluggy"}
MARKEN = ("<<<<<<< SEARCH", "=======", ">>>>>>> REPLACE")
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
GITIGNORE = "__pycache__/\n.pytest_cache/\n"
BESTAND = "def test_bestand():\n    pass\n"
FRIST_CONFTEST = f'''import faulthandler

FRIST_TEST_S = {FRIST_TEST_S}


def pytest_runtest_setup(item):
    faulthandler.dump_traceback_later(FRIST_TEST_S, exit=True)


def pytest_runtest_teardown(item):
    faulthandler.cancel_dump_traceback_later()
'''


class Datenfehler(Exception):
    """Exit 3: ein Eintrag der Daten passt nicht ins Format; der Text nennt Datei und Zeile oder Eintrag."""


class DatenFehlen(Exception):
    """Exit 2: die Daten des Benchmarks liegen nicht da."""


@dataclass
class Aufgabe:
    benchmark: str
    name: str
    art: str
    titel: str
    text: str
    dateien: dict       # Pfad -> Text: das Repo vorher
    aendern: list
    lesen: list
    abnahme: dict       # Ziel unter tests/ -> Text
    muster: dict        # Pfad aus aendern -> Inhalt nach der Referenzlösung
    teil: str = ""


def lf(text):
    return text.replace("\r\n", "\n")


def lies_text(pfad):
    """Datei als UTF-8-Text mit LF; sonst Datenfehler mit dem Pfad."""
    try:
        return lf(Path(pfad).read_bytes().decode("utf-8"))
    except UnicodeDecodeError as fehler:
        raise Datenfehler(f"{pfad}: kein UTF-8 ({fehler.reason})") from None
    except OSError as fehler:
        raise Datenfehler(f"{pfad}: nicht lesbar ({fehler.strerror})") from None


def lies_jsonl(pfad, felder):
    """Zeilen einer JSONL-Datei als `(zeilennummer, eintrag)`; ungültiges JSON oder ein Feld, das fehlt
    oder kein Text ist, endet als Datenfehler mit `<datei> Zeile <n>`."""
    text = lies_text(pfad)
    eintraege = []
    for nummer, zeile in enumerate(text.split("\n"), 1):
        if not zeile.strip():
            continue
        try:
            eintrag = json.loads(zeile)
        except ValueError as fehler:
            raise Datenfehler(f"{pfad} Zeile {nummer}: kein gültiges JSON ({fehler})") from None
        if not isinstance(eintrag, dict):
            raise Datenfehler(f"{pfad} Zeile {nummer}: kein JSON-Objekt")
        for feld in felder:
            if not isinstance(eintrag.get(feld), str):
                raise Datenfehler(f"{pfad} Zeile {nummer}: Feld {feld!r} fehlt oder ist kein Text")
        eintraege.append((nummer, {k: lf(v) if isinstance(v, str) else v for k, v in eintrag.items()}))
    return eintraege


def pruefe_namen(aufgaben):
    """Name nur aus `A-Za-z0-9_.-`, am Ende kein Punkt, je Benchmark eindeutig ohne Groß/Klein."""
    gesehen = {}
    for a in aufgaben:
        if not NAME_ERLAUBT.match(a.name) or a.name.endswith("."):
            raise Datenfehler(f"{a.benchmark}: Name {a.name!r} nicht erlaubt (nur A-Za-z0-9_.-, am Ende kein Punkt)")
        schluessel = (a.benchmark, a.name.lower())
        if schluessel in gesehen:
            raise Datenfehler(f"{a.benchmark}: Name {a.name!r} und {gesehen[schluessel]!r} unterscheiden sich "
                              "nur in Groß- und Kleinschreibung")
        gesehen[schluessel] = a.name


def modulname(a):
    """Erstes oberstes Modul unter src/ oder tests/, das ein Standardmodul oder pytest ist; sonst None."""
    for pfad in list(a.dateien) + list(a.abnahme):
        teile = pfad.split("/")
        if teile[0] not in ("src", "tests") or len(teile) < 2:
            continue
        if len(teile) == 2:
            if not teile[1].endswith(".py"):
                continue
            modul = teile[1][:-3]
        else:
            modul = teile[1]
        if modul in sys.stdlib_module_names or modul in FREMDE_MODULE:
            return modul
    return None


def muster_antwort(a):
    """`(Antwort, None)` nach Vertrag 6 oder `(None, pfad)`, wenn im Inhalt eine Marke steht."""
    teile = []
    for pfad in a.aendern:
        zeilen = []
        for inhalt in (a.dateien[pfad], a.muster[pfad]):
            ein = inhalt.split("\n")
            if ein and ein[-1] == "":
                ein.pop()
            if any(z.strip() in MARKEN for z in ein):
                return None, pfad
            zeilen.append(ein)
        teile.append(f"datei: {pfad}\n<<<<<<< SEARCH\n" + "".join(z + "\n" for z in zeilen[0])
                     + "=======\n" + "".join(z + "\n" for z in zeilen[1]) + ">>>>>>> REPLACE\n")
    return "\n".join(teile), None


def _tiefer(text):
    """Überschriften außerhalb von Code-Zäunen zwei Ebenen tiefer, höchstens `######`."""
    import bauauftrag
    aus = []
    for zeile, zaun, _auf in bauauftrag._zeilen_mit_zaun(text.split("\n")):
        m = bauauftrag._UEBERSCHRIFT.match(zeile)
        if zaun is None and m:
            n = len(m.group(1))
            zeile = "#" * min(n + 2, 6) + zeile[n:]
        aus.append(zeile)
    return "\n".join(aus)


def plan_text(a):
    zaun = ([f"aendern: {p}" for p in a.aendern] + [f"lesen: {p}" for p in a.lesen]
            + [f"abnahme: {z}" for z in a.abnahme])
    return (f"# {a.benchmark}/{a.name}\n\n## Stufe 1 — {a.titel}\n\n{_tiefer(a.text)}\n\n"
            "```bauauftrag\n" + "\n".join(zaun) + "\n```\n")


def git(ordner, *args):
    r = subprocess.run(["git", "-C", str(ordner), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {(r.stdout + r.stderr).strip()}")
    return r.stdout


def baue_repo(a, ziel):
    """Repo nach Vertrag 5 unter `ziel` (fehlt oder ist leer); ein Commit, Baum sauber."""
    ziel = Path(ziel)
    dateien = {".gitignore": GITIGNORE, "pyproject.toml": PYPROJECT, "tests/test_bestand.py": BESTAND}
    dateien.update(a.dateien)
    vorhanden = dateien.get("conftest.py")
    dateien["conftest.py"] = (vorhanden.rstrip("\n") + "\n\n\n" if vorhanden else "") + FRIST_CONFTEST
    dateien["plans/aufgabe.md"] = plan_text(a)
    for z, text in a.abnahme.items():
        dateien[f"plans/aufgabe/stufe-1/{z}"] = text
    ziel.mkdir(parents=True, exist_ok=True)
    git(ziel, "init", "-q")
    for k, v in (("user.name", "messstand"), ("user.email", "messstand@example.invalid"),
                 ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        git(ziel, "config", "--local", k, v)
    for pfad, text in dateien.items():
        datei = ziel / pfad
        datei.parent.mkdir(parents=True, exist_ok=True)
        datei.write_bytes(text.encode("utf-8"))
    git(ziel, "add", "-A")
    git(ziel, "commit", "-q", "-m", f"{a.benchmark}/{a.name}")
