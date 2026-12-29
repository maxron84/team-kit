"""Die Probe einer Sprache mit dem lokalen Modell (Skizze H, Welle S74, Kit-BL-394).

DER ANLASS
    Der Owner nach Welle S8, wörtlich: „Vorschlag angenommen.“ Der Vorschlag: vor der Welle einer neuen Sprache fünf
    bis zehn typische Aufgaben in ihr über die Werkbank, erst wenn sie tragen, die Welle. Die Reihenfolge des Owners:
    HTML, CSS und JS (Kit-BL-395), dann Dart und Flutter (Kit-BL-396), zuletzt PowerShell auf der Windows-Maschine.
    Am 2026-12-23 setzte er PHP davor (Kit-BL-582); seine zehn Aufgaben kamen mit Welle S80. Dart und Flutter (die
    Sprache flutter) kamen mit Welle S92: zehn Aufgaben in Dart allein, vier mit Widgets, geprüft ohne Netz. PowerShell
    (die Sprache pwsh) kam mit Welle S109 auf der Windows-Maschine: zwölf Aufgaben, geprüft ohne Pester.

DIE AUFGABEN
    liegen unter proben/<sprache>/ als je eine Datei <nr>-<name>.md, in der Folge der Namen:

        # <Titel>
        Ziel: <Pfad der Datei, die das Modell schreibt>
        Befehl: <Befehl, der prüft; Exit 0 heißt gelöst>
        Datenbank: mariadb   (darf fehlen; seit Welle S84b: der Befehl bekommt eine leere Datenbank auf einem Server
                              von MariaDB zum Wegwerfen, über DB_DSN, DB_BENUTZER und DB_PASSWORT)

        ## Auftrag
        <was das Modell tun soll: Namen und Verhalten so genau wie die Schnittstelle eines Auftrags>

        ## Datei <Pfad>
        <ein Codezaun: eine Datei, die es schon gibt; das Modell sieht sie>

        ## Prüfung <Pfad>
        <ein Codezaun: eine Datei, die prüft; das Modell sieht sie erst, wenn sie rot ist>

    Datei und Prüfung dürfen fehlen oder mehrfach stehen.

DER LAUF
    Je Aufgabe ein Ordner unter dem Temp-Ordner mit den Dateien und Prüfungen. Die Anfrage nennt Auftrag, Dateien und
    Ziel; die Antwort ist genau ein Codezaun. Er kommt an sein Ziel, dann läuft der Befehl. Ist er rot, fragt die
    Werkbank noch einmal, wie die Selbstprüfung von plan: mit dem vorigen Text, dem Kern der Ausgabe und den Prüfungen,
    bis zu VERSUCHE Anfragen. Je Anfrage eine Zeile im Protokoll (Art probe, Quelle probe/<sprache>/<name>). Am Ende je
    Aufgabe eine Zeile mit Versuchen, Ergebnis, Sekunden und Token; der Bericht liegt unter
    <Notizordner>/probe/<sprache>-<Zeit>.md.

Aufruf: python3 team/werkbank/werkbank.py probe <sprache> [--aufgabe <name>]
    Exit 0 jede Aufgabe gelöst, 1 mindestens eine nicht, 2 Aufruf falsch, 4 LM Studio nicht erreichbar.
"""
import contextlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import bauauftrag
import lmrest
import lmsteuerung
import openrouter
import protokoll
import wissen
from modellwahl import MODELL_GROSS

PROBEN = Path(__file__).resolve().parent / "proben"
MODELL = MODELL_GROSS  # dasselbe Modell wie plan, das die Vorlagen schreibt
VERSUCHE = 3  # wie plan.fragen
FRIST_S = 120  # je Lauf des Befehls
AUSGABE_ZEICHEN = 1500  # Kern der roten Ausgabe in der nächsten Anfrage
SPRACHEN = {"js": "JavaScript, HTML und CSS: ES-Module ohne Pakete, geprüft mit Node 20 (node --test)",
            # Welle S80 (Kit-BL-582): ohne mbstring und ohne assert, wie auf der Maschine des Owners
            "php": "PHP 8.4 ohne Composer und ohne Pakete, geprüft mit php -l und einem Prüfskript in PHP, ohne "
                   "PHPUnit",
            # Welle S92 (Kit-BL-396): Material kommt aus material_ui; das in Flutter 3.50 selbst ist abgekündigt
            "flutter": "Dart 3.14 und Flutter 3.50 mit dem Paket material_ui, sonst ohne Pakete, geprüft mit einem "
                       "Prüfskript in Dart oder mit flutter test",
            # Welle S109 (Kit-BL-387): Pester gehört nicht zu PowerShell 7, und Module kämen aus dem Netz
            "pwsh": "PowerShell 7 (pwsh) ohne Module aus der Galerie, geprüft mit einem Prüfskript in PowerShell, ohne "
                    "Pester"}
ZAUN = {".js": "javascript", ".mjs": "javascript", ".html": "html", ".css": "css", ".py": "python", ".sh": "bash",
        ".php": "php", ".dart": "dart", ".yaml": "yaml", ".ps1": "powershell"}
# Welle S92 (Kit-BL-396): Ein Lauf von dart oder flutter meldet nichts an den Hersteller, fragt nichts und malt nichts.
# Welle S109 (Kit-BL-387): PowerShell meldet auch nichts, und seine Fehler kommen ohne Farbe. Die rote Ausgabe liest das
# Modell; mit Farbe bestand sie zu einem Drittel aus Steuerzeichen.
STILL = {".dart": {"FLUTTER_SUPPRESS_ANALYTICS": "true", "DART_SUPPRESS_ANALYTICS": "true", "CI": "true"},
         ".ps1": {"NO_COLOR": "1", "POWERSHELL_TELEMETRY_OPTOUT": "1", "POWERSHELL_UPDATECHECK": "Off"}}
EINLEITUNG = ("Du schreibst eine Datei für ein Projekt in {sprache}. Unten stehen der Auftrag, die Dateien, die es "
              "schon gibt, und das Ziel. Halte Namen, Aufrufe, Rückgaben und Texte aus dem Auftrag Zeichen für Zeichen "
              "ein.")
ZIEL = ("Schreibe den ganzen Inhalt von {ziel}. Antworte nur mit einem Codezaun ```{zaun}, ohne Text davor oder "
        "danach.")


class ProbeFalsch(Exception):
    """Eine Aufgabe ist nicht in Form, oder es gibt die Sprache nicht (Exit 2)."""


class NichtGeloest(Exception):
    """Die Antwort ist nicht in Form oder die Prüfung rot; der Text sagt, was fehlt."""


_ABSCHNITT = re.compile(r"^## (Auftrag|Datei|Prüfung)(?: (\S+))?\s*$", re.MULTILINE)
_ZAUN = re.compile(r"^(`{3,})[ \t]*([\w+-]*)[^\n]*\n(.*?)^\1[ \t]*$", re.MULTILINE | re.DOTALL)


def lies(pfad):
    """Eine Aufgabe aus ihrer Datei (siehe oben) als dict: name, titel, ziel, befehl, auftrag, dateien und pruefungen
    ({Pfad: Inhalt}). ProbeFalsch, wenn Titel, Ziel, Befehl oder Auftrag fehlen oder eine Datei keinen Codezaun hat."""
    pfad = Path(pfad)
    text = pfad.read_text(encoding="utf-8").replace("\r\n", "\n")
    kopf, _, rest = text.partition("\n## ")
    rest = "## " + rest if rest else ""
    titel = re.search(r"^# (.+)$", kopf, re.MULTILINE)
    ziel = re.search(r"^Ziel: (\S+)\s*$", kopf, re.MULTILINE)
    befehl = re.search(r"^Befehl: (.+)$", kopf, re.MULTILINE)
    datenbank = re.search(r"^Datenbank: (\S+)\s*$", kopf, re.MULTILINE)  # Welle S84b (Kit-BL-582)
    aufgabe = {"name": pfad.stem, "titel": titel and titel.group(1).strip(), "ziel": ziel and ziel.group(1),
               "befehl": befehl and befehl.group(1).strip(), "auftrag": None, "dateien": {}, "pruefungen": {}}
    if datenbank:
        aufgabe["datenbank"] = datenbank.group(1)
    treffer = list(_ABSCHNITT.finditer(rest))
    for i, m in enumerate(treffer):
        inhalt = rest[m.end():treffer[i + 1].start() if i + 1 < len(treffer) else len(rest)].strip("\n")
        if m.group(1) == "Auftrag":
            aufgabe["auftrag"] = inhalt.strip()
            continue
        zaun = _ZAUN.search(inhalt + "\n")
        if not m.group(2) or not zaun:
            raise ProbeFalsch(f"{pfad.name}: {m.group(1)} ohne Pfad oder ohne Codezaun")
        aufgabe["dateien" if m.group(1) == "Datei" else "pruefungen"][m.group(2)] = zaun.group(3)
    fehlt = [k for k in ("titel", "ziel", "befehl", "auftrag") if not aufgabe[k]]
    if fehlt:
        raise ProbeFalsch(f"{pfad.name}: es fehlt {', '.join(fehlt)}")
    if aufgabe.get("datenbank") not in (None, "mariadb"):
        raise ProbeFalsch(f"{pfad.name}: Datenbank {aufgabe['datenbank']}: nur mariadb")
    return aufgabe


def aufgaben(sprache, ordner=None):
    """Die Aufgaben einer Sprache in der Folge ihrer Dateinamen; ProbeFalsch, wenn es keine gibt."""
    ordner = Path(ordner or PROBEN) / sprache
    dateien = sorted(ordner.glob("*.md")) if ordner.is_dir() else []
    if not dateien:
        raise ProbeFalsch(f"keine Aufgaben unter {ordner}")
    return [lies(p) for p in dateien]


def zaun(pfad):
    """Die Sprache des Codezauns für eine Datei nach ihrer Endung; sonst text."""
    return ZAUN.get(Path(pfad).suffix, "text")


def anfrage(aufgabe, sprache):
    """Die Anfrage für eine Aufgabe: Einleitung, Auftrag, die Dateien, die es schon gibt, und das Ziel."""
    teile = [EINLEITUNG.format(sprache=SPRACHEN.get(sprache, sprache)), "=== AUFTRAG ===\n" + aufgabe["auftrag"]]
    if aufgabe["dateien"]:
        teile.append("=== DATEIEN ===\n" + "".join(f"--- {p} ---\n{bauauftrag.umzaeunen(t, zaun(p))}\n"
                                                    for p, t in aufgabe["dateien"].items()))
    teile.append("=== ZIEL ===\n" + ZIEL.format(ziel=aufgabe["ziel"], zaun=zaun(aufgabe["ziel"])))
    return "\n\n".join(teile) + "\n"


def code(antwort):
    """Der Inhalt des einen Codezauns einer Antwort; NichtGeloest, wenn sie keinen oder mehrere hat."""
    zaeune = _ZAUN.findall(antwort.replace("\r\n", "\n") + "\n")
    if len(zaeune) != 1:
        raise NichtGeloest(f"Die Antwort hat {len(zaeune)} Codezäune; verlangt ist genau einer mit der ganzen Datei.")
    return zaeune[0][2]


def _bruecke():
    """Die Brücke zu PHP aus php/ (Welle S84b): ihr Server von MariaDB zum Wegwerfen dient auch der Probe."""
    ordner = str(Path(__file__).resolve().parent / "php")
    if ordner not in sys.path:
        sys.path.insert(0, ordner)
    import phpbruecke  # erst hier: die Brücke liegt unter php/, im Projekt unter tests/
    return phpbruecke


@contextlib.contextmanager
def _datenbank(aufgabe):
    """Die Umgebung für den Befehl (Welle S84b, Kit-BL-582): mit Datenbank: mariadb eine leere Datenbank auf dem
    Server zum Wegwerfen (DB_DSN, DB_BENUTZER, DB_PASSWORT), danach wieder weg; sonst die Umgebung, wie sie ist, dazu
    STILL nach der Endung des Ziels."""
    umgebung = dict(os.environ, **STILL.get(Path(aufgabe["ziel"]).suffix, {}))
    if aufgabe.get("datenbank") != "mariadb":
        yield umgebung
        return
    bruecke = _bruecke()
    server = bruecke._server()
    name = f"probe_{os.getpid()}_{time.monotonic_ns() % 10**9}"
    verwaltung = bruecke.Datenbank("", server.dsn())
    bruecke.abfrage(verwaltung, f"CREATE DATABASE {name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    try:
        umgebung.update(bruecke.Datenbank(name, server.dsn(name)).umgebung())
        yield umgebung
    finally:
        bruecke.abfrage(verwaltung, f"DROP DATABASE IF EXISTS {name}")


def pruefen(aufgabe, inhalt, ort):
    """Schreibt inhalt an das Ziel unter ort und lässt den Befehl laufen (FRIST_S), mit Datenbank: mariadb mit einer
    leeren Datenbank (Welle S84b). (gelöst?, Ausgabe)."""
    ziel = Path(ort) / aufgabe["ziel"]
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(inhalt, encoding="utf-8", newline="\n")
    with _datenbank(aufgabe) as umgebung:
        try:
            lauf = subprocess.run(aufgabe["befehl"], shell=True, cwd=ort, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=FRIST_S, env=umgebung, check=False,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except subprocess.TimeoutExpired:
            return False, f"Der Befehl lief länger als {FRIST_S} s."
    return lauf.returncode == 0, (lauf.stdout + lauf.stderr).strip()


def rot_text(aufgabe, ausgabe):
    """Der Fehler für die nächste Anfrage: der Kern der roten Ausgabe und die Prüfungen, die das Modell bis dahin nicht
    sah."""
    kern = ausgabe[-AUSGABE_ZEICHEN:]
    text = f"Die Prüfung ist rot ({aufgabe['befehl']}):\n{bauauftrag.umzaeunen(kern, 'text')}"
    for p, t in aufgabe["pruefungen"].items():
        text += f"\n=== PRÜFUNG {p} ===\n{bauauftrag.umzaeunen(t, zaun(p))}"
    return text


def _ort(aufgabe):
    ort = Path(tempfile.mkdtemp(prefix="werkbank-probe-"))
    for p, t in {**aufgabe["dateien"], **aufgabe["pruefungen"]}.items():
        (ort / p).parent.mkdir(parents=True, exist_ok=True)
        (ort / p).write_text(t, encoding="utf-8", newline="\n")
    return ort


def loese(url, aufgabe, sprache, notizen):
    """Eine Aufgabe mit bis zu VERSUCHE Anfragen (Denkstufe medium, wie plan). Liefert dict mit name, geloest,
    versuche, sekunden, prompt_token, ausgabe_token, denk_token und grund (der letzte Fehler, leer bei gelöst).
    lmrest.ServerNichtErreichbar geht an den Aufrufer."""
    ort = _ort(aufgabe)
    erste = anfrage(aufgabe, sprache)
    meldung, summe = erste, {"sekunden": 0.0, "prompt_token": 0, "ausgabe_token": 0, "denk_token": 0}
    grund = ""
    try:
        for versuch in range(1, VERSUCHE + 1):
            start, erg, antwort = time.monotonic(), None, ""
            try:
                erg = openrouter.auftrag(url, MODELL, meldung, max_tokens=bauauftrag.max_tokens(meldung, MODELL),
                                         denkstufe="medium")
                antwort = erg.text
                geloest, ausgabe = pruefen(aufgabe, code(antwort), ort)
                grund = "" if geloest else rot_text(aufgabe, ausgabe)
            except lmrest.AntwortUnbrauchbar as e:
                erg, grund = getattr(e, "ergebnis", None), f"Antwort unbrauchbar: {e}"
            except NichtGeloest as e:
                grund = str(e)
            sekunden = round(time.monotonic() - start, 2)
            summe["sekunden"] += sekunden
            for k in ("prompt_token", "ausgabe_token", "denk_token"):
                summe[k] += getattr(erg, k, None) or 0
            protokoll.anhaengen(notizen, art="probe", quelle=f"probe/{sprache}/{aufgabe['name']}", modell=MODELL,
                                ergebnis="fehler" if grund else "ok", grund=grund.split("\n", 1)[0][:300],
                                exit=1 if grund else 0, sekunden=sekunden, versuch=versuch,
                                **{k: getattr(erg, k, None) for k in ("prompt_token", "ausgabe_token", "denk_token",
                                                                       "einlesen_s", "erzeugen_s")})
            if not grund:
                return {"name": aufgabe["name"], "geloest": True, "versuche": versuch, "grund": "", **summe}
            meldung = bauauftrag.wiederholung_menschen(erste, antwort, [grund], MODELL)
    finally:
        shutil.rmtree(ort, ignore_errors=True)
    return {"name": aufgabe["name"], "geloest": False, "versuche": VERSUCHE, "grund": grund, **summe}


def bericht(sprache, ergebnisse):
    """Der Bericht als Markdown: eine Tabelle je Aufgabe, dann die Summe und je ungelöste Aufgabe ihr letzter Fehler."""
    zeilen = [f"# Probe {sprache} mit {MODELL}", "", "| Aufgabe | Ergebnis | Versuche | Sekunden | Token (Denken) |",
              "|---|---|---|---|---|"]
    for e in ergebnisse:
        zeilen.append(f"| {e['name']} | {'gelöst' if e['geloest'] else 'nicht gelöst'} | {e['versuche']} | "
                      f"{e['sekunden']:.0f} | {e['ausgabe_token']} ({e['denk_token']}) |")
    geloest = [e for e in ergebnisse if e["geloest"]]
    summe = (f"Gelöst: {len(geloest)} von {len(ergebnisse)}; im ersten Versuch: "
             f"{sum(1 for e in geloest if e['versuche'] == 1)}; Sekunden zusammen: "
             f"{sum(e['sekunden'] for e in ergebnisse):.0f}.")
    zeilen += ["", summe]
    for e in ergebnisse:
        if not e["geloest"]:
            zeilen += ["", f"## {e['name']}: letzter Fehler", "", e["grund"]]
    return "\n".join(zeilen) + "\n"


def probe(sprache, nur=None, ordner=None):
    """Der Lauf (siehe oben). (Exit-Code, Pfad des Berichts oder Meldung)."""
    liste = aufgaben(sprache, ordner)
    if nur:
        liste = [a for a in liste if a["name"] == nur or a["name"].split("-", 1)[-1] == nur]
        if not liste:
            raise ProbeFalsch(f"keine Aufgabe {nur}")
    notizen = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    ergebnisse = []
    try:
        with openrouter.sitzung(url) as sitzung:
            sitzung.modell(MODELL)
            for aufgabe in liste:
                e = loese(url, aufgabe, sprache, notizen)
                ergebnisse.append(e)
                print(f"{aufgabe['name']}: {'gelöst' if e['geloest'] else 'nicht gelöst'} nach {e['versuche']} "
                      f"Versuch(en), {e['sekunden']:.0f} s", flush=True)
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as e:
        return 4, f"probe: LM Studio nicht erreichbar: {e}"
    ziel = notizen / "probe" / f"{sprache}-{time.strftime('%Y%m%d-%H%M%S')}.md"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(bericht(sprache, ergebnisse), encoding="utf-8", newline="\n")
    return (0 if all(e["geloest"] for e in ergebnisse) else 1), str(ziel)


def sprachen(ordner=None):
    """Die Sprachen, für die es Aufgaben gibt: die Ordner unter proben/."""
    ordner = Path(ordner or PROBEN)
    return sorted(p.name for p in ordner.iterdir() if p.is_dir()) if ordner.is_dir() else []


def main(werte, aufgabe=None):
    """werkbank.py probe <sprache> [--aufgabe <name>] (siehe oben): druckt je Aufgabe eine Zeile, dann den Bericht."""
    if len(werte) != 1:
        print("Aufruf: werkbank.py probe <sprache> [--aufgabe <name>]; Sprachen: " + ", ".join(sprachen()),
              file=sys.stderr)
        return 2
    try:
        code, text = probe(wissen.name(werte[0]), aufgabe)  # Welle S78c (Kit-BL-585): auch javascript
    except ProbeFalsch as e:
        print(f"probe: {e}", file=sys.stderr)
        return 2
    print(f"Bericht: {text}" if code in (0, 1) else text, file=sys.stderr if code == 4 else sys.stdout)
    return code
