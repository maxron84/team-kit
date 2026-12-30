"""Frank lokal (BL-25): ein Fund wird zum Ein-Stufen-Plan; Test und Fix schreibt das lokale Modell, den Dreisatz
das Programm."""
import ast
import contextlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import abnahmetest
import bashteile
import bau
import bauauftrag
import bausteine
import dienstfelder
import jsteile
import kitpfade
import phpteile
import pwshteile
import dartteile
import projektregeln
import teile
import testdatenbank
import wege

# Die Pfade aus der Konfiguration des Kits (Welle S5b), beim Start gelesen — der Einstieg reicht sie in die
# Umgebung. In `Feld H` standen plans/beutebuch.md, CHANGELOG.md, plans/frank und plans/ermittlungsakten fest.
BEUTEBUCH = kitpfade.beutebuch()
CHANGELOG = kitpfade.changelog()
ORDNER = kitpfade.frank_ordner()
OFFEN = "an Frank übergeben"
AN_AXEL = "an Axel übergeben"
FIX_PLAN = "Fix-Plan liegt vor"
AN_MENSCH = "an Mensch eskaliert"
AKTEN = kitpfade.ermittlungsakten()
EXIT_FALSCH = 3
ZAUN = "`" * 3
# beutebuch.py des Kits liegt neben der Werkbank: im Kit geteilt/tools/, im Projekt team/tools/.
WERKZEUG = Path(__file__).resolve().parent.parent / "tools" / "beutebuch.py"
KEIN_LM = "kein-lm-studio-im-test"

_KOPF = re.compile(r"^###\s+(HM-\d+)(?![0-9])(.*)$")
_STATUS = re.compile(r"^-\s+\*\*Status\*\*:\s*(.+?)\s*$")
_REPRODUCER = re.compile(r"^-\s+\*\*Reproducer-Test\*\*:\s*(.+?)\s*$")
# Welle S70 (Kit-BL-567): die Tests, die der Mensch für den Frank-Fix zu diesem Fund freigab (frankfix.freigeben)
FREIGABE_FELD = "Geänderte Datei"
_FREIGABE = re.compile(r"^-\s+\*\*Geänderte Datei\*\*:\s*(.*)$")
_DATEI = re.compile(r"`([A-Za-z0-9_./-]+\.[A-Za-z0-9]+)(?::[^`]*)?`")
_TESTDATEI = re.compile(re.escape(kitpfade.testordner()) + r"/test_[A-Za-z0-9_]+\.py")


class FrankFalsch(Exception):
    """Fund, Beutebuch, CHANGELOG oder Baum passen nicht (Exit 3)."""


class FrankHalt(FrankFalsch):
    """Ein Fehler, der jeden Fund trifft (Baum unsauber, Werkzeug fehlt): der Sammelaufruf hält an (K23)."""


def offene(text, status=None):
    """HM-Nummern mit einem der Werte aus status in der Reihenfolge des Beutebuchs; der Abschnitt Vorlage zählt
    nicht. Ohne status gelten OFFEN und FIX_PLAN (K24: Frank baut auch mit der Akte von Axel)."""
    status = (OFFEN, FIX_PLAN) if status is None else tuple(status)
    ergebnis, hm, vorlage = [], None, False
    for zeile in text.replace("\r\n", "\n").split("\n"):
        if zeile.startswith("## "):
            vorlage, hm = zeile.strip().lower().startswith("## vorlage"), None
        elif vorlage:
            continue
        elif zeile.startswith("### "):
            m = _KOPF.match(zeile)
            hm = m.group(1) if m else None
        elif hm and (s := _STATUS.match(zeile)):
            if s.group(1) in status:
                ergebnis.append(hm)
            hm = None
    return ergebnis


def fund(text, hm):
    """Der Fund hm: titel, status, block (ohne Kopf), dateien (Pfade in Backticks), reproducer (Pfad oder None),
    freigegeben (die Pfade in Backticks der Zeile Geänderte Datei, Welle S70, Kit-BL-567)."""
    zeilen = text.replace("\r\n", "\n").split("\n")
    treffer = [i for i, z in enumerate(zeilen) if (m := _KOPF.match(z)) and m.group(1) == hm]
    if not treffer:
        raise FrankFalsch(f"{hm} steht nicht im Beutebuch")
    if len(treffer) > 1:
        raise FrankFalsch(f"{hm} steht mehrfach im Beutebuch")
    start = treffer[0]
    ende = next((j for j in range(start + 1, len(zeilen)) if zeilen[j].startswith(("### ", "## "))), len(zeilen))
    block = zeilen[start + 1:ende]
    status = next((s.group(1) for z in block if (s := _STATUS.match(z))), None)
    reproducer = None
    for z in block:
        r = _REPRODUCER.match(z)
        if r:
            pfad = _DATEI.search(r.group(1))
            reproducer = pfad.group(1) if pfad else None
            break
    titel = re.sub(r"^[^\w`]+", "", _KOPF.match(zeilen[start]).group(2)).strip() or hm
    frei = next((re.findall(r"`([^`]+)`", m.group(1)) for z in block if (m := _FREIGABE.match(z))), [])
    return {"hm": hm, "titel": titel, "status": status, "block": "\n".join(block).strip(),
            "dateien": list(dict.fromkeys(_DATEI.findall("\n".join(block)))), "reproducer": reproducer,
            "freigegeben": list(dict.fromkeys(frei))}


def akte(wurzel, hm):
    """Die neueste Ermittlungsakte zum Fund (K24): plans/ermittlungsakten/AX-<n>.md, deren erste Zeile auf
    (Bezug: HM-<n>) endet; sonst None."""
    treffer = []
    for p in (Path(wurzel) / AKTEN).glob("AX-*.md"):
        m = re.fullmatch(r"AX-(\d+)\.md", p.name)
        kopf = p.read_text(encoding="utf-8", errors="replace").split("\n", 1)[0].rstrip() if m else ""
        if kopf.endswith(f"(Bezug: {hm})"):
            treffer.append((int(m.group(1)), f"{AKTEN}/{p.name}"))
    return max(treffer)[1] if treffer else None


def pruefe(f, wurzel):
    """(aendern, lesen) für bau: die genannten vorhandenen Dateien unter src/ und Tests ohne den Reproducer; mit
    Status FIX_PLAN dazu die Akte (K24). Welle S70 (Kit-BL-567): Die Tests, die der Mensch für den Frank-Fix freigab
    (freigegeben), stehen unter aendern, und die neueste Akte unter lesen."""
    hm, reproducer = f["hm"], f["reproducer"]
    if f["status"] not in (OFFEN, FIX_PLAN):
        raise FrankFalsch(f"{hm}: Status ist {f['status']}, nicht {OFFEN} oder {FIX_PLAN}")
    if not reproducer or not _TESTDATEI.fullmatch(reproducer):
        raise FrankFalsch(f"{hm}: die Zeile Reproducer-Test nennt keine Datei tests/test_*.py in Backticks")
    wurzel = Path(wurzel)
    # Welle S8c2: auch Skripte in Bash (Endungen aus der Tabelle der Sprachen); seit Welle S75c auch Module in
    # JavaScript und, in einem Projekt in JavaScript, seine Seite und sein Stil (wege.GANZE)
    endungen = wege.endungen(wege.stack_oder_python(wurzel))
    aendern = [p for p in f["dateien"] if p.startswith("src/") and p.endswith(endungen) and (wurzel / p).is_file()]
    if not aendern:
        raise FrankFalsch(f"{hm}: der Fund nennt keine vorhandene Datei unter src/ in Backticks")
    frei = [p for p in f.get("freigegeben", []) if _TESTDATEI.fullmatch(p) and p != reproducer
            and (wurzel / p).is_file()]
    lesen = [p for p in f["dateien"] if p.startswith("tests/") and p.endswith(".py") and p != reproducer
             and p not in frei and (wurzel / p).is_file()]
    if f["status"] == FIX_PLAN:
        pfad = akte(wurzel, hm)
        if pfad is None:
            raise FrankFalsch(f"{hm}: {FIX_PLAN}, aber keine Akte unter {AKTEN}/ nennt den Fund")
        lesen.append(pfad)
    elif frei and akte(wurzel, hm):
        lesen.append(akte(wurzel, hm))
    return aendern + frei, lesen


def plan_pfad(hm):
    """Der Ein-Stufen-Plan des Funds: plans/frank/hm-<n>.md."""
    return f"{ORDNER}/{hm.lower()}.md"


def quelle_pfad(hm, reproducer):
    """Die Abnahmequelle, wo bau sie zum Plan sucht."""
    return f"{ORDNER}/{hm.lower()}/stufe-1/{reproducer}"


_ORT = re.compile(r"^-\s+\*\*Ort des Fixes\*\*:\s*(.*)$")


def ort_namen(block):
    """Die Funktionen aus der Zeile Ort des Fixes (K25, BL-34): jedes Wort in Backticks ohne Pfad und ohne Endung
    einer Datei, bei modul.name der Name, bei name(...) ohne Klammer; jeder Name einmal, in seiner Folge."""
    namen = []
    for zeile in block.replace("\r\n", "\n").split("\n"):
        m = _ORT.match(zeile)
        for wort in re.findall(r"`([^`]+)`", m.group(1)) if m else []:
            wort = wort.split("(")[0].strip()
            if "/" in wort or re.search(r"\.(py|sh|js|php|dart|html|css|md|toml|yaml|json|txt)$", wort):  # Kit-BL-631
                continue
            # Welle S92 (Kit-BL-396): In Dart nennt Posten.fromJson die Klasse Posten, nur sie ist ein Teil der Datei
            name = wort.split(".")[0 if ".dart`" in zeile and re.match(r"_*[A-Z]", wort) else -1]
            if (name.isidentifier() or re.fullmatch(r"[A-Za-z_$][\w$]*", name)) and name not in namen:
                namen.append(name)
    return namen


def dart_klassen(namen, inhalte):
    """Welle S92 (Kit-BL-396): je Name aus namen, der in den Dateien in Dart aus inhalte kein Name oberster Ebene ist
    und nur in einer ihrer Klassen steht, diese Klasse: {"_eintragen": "_ZettelSeiteState"}. Der Code einer Seite steht
    in Klassen, und bau lässt nur die Teile ändern, die eine Zeile funktion nennt."""
    teile_ = []
    for pfad, inhalt in inhalte.items():
        if pfad.endswith(".dart"):
            with contextlib.suppress(dartteile.TeilFalsch):
                teile_ += [(t.name, t.art, dartteile.maske("\n".join(t.zeilen)))
                           for t in dartteile.teile(inhalt.lstrip(chr(0xFEFF))) if t.name]
    oben, raus = {name for name, _, _ in teile_}, {}
    for name in namen:
        muster = re.compile(rf"(?<![\w$]){re.escape(name)}(?![\w$])")
        wo = [(n, art) for n, art, code in teile_ if name not in oben and muster.search(code)]
        if len(wo) == 1 and wo[0][1] == "klasse":
            raus[name] = wo[0][0]
    return raus


TEILE = {".php": phpteile, ".dart": dartteile, ".ps1": pwshteile}


def akte_namen(text, inhalte):
    """Die Funktionen aus dem Fix-Plan einer Akte (K26): jedes Wort in Backticks im Abschnitt Schrittweiser Fix-Plan,
    bei name(...) ohne Klammer, bei modul.name der Name, das in einem der Texte aus inhalte ein Name oberster Ebene
    ist (Funktion, Klasse oder Wert); jeder Name einmal, in seiner Folge."""
    m = re.search(r"(?ms)^## Schrittweiser Fix-Plan[ \t]*\n(.*?)(?=^## |\Z)", text.replace("\r\n", "\n"))
    if not m:
        return []
    oben = set()
    for pfad, inhalt in inhalte.items():
        if pfad.endswith(".sh"):  # Welle S8c2: die Teile eines Skripts (bashteile)
            try:
                oben.update(bashteile.namen(inhalt.lstrip(chr(0xFEFF))))
            except bashteile.TeilFalsch:
                pass
            continue
        if pfad.endswith(".js"):  # Welle S75c (Kit-BL-395): die Teile eines Moduls (jsteile)
            try:
                oben.update(jsteile.namen(inhalt.lstrip(chr(0xFEFF))))
            except jsteile.TeilFalsch:
                pass
            continue
        if pfad.endswith((".php", ".dart", ".ps1")):  # Welle S84a (Kit-BL-582): die Teile in PHP; S92: Dart; S110: PowerShell
            modul = TEILE[Path(pfad).suffix]
            try:
                oben.update(modul.namen(inhalt.lstrip(chr(0xFEFF))))
            except modul.TeilFalsch:
                pass
            continue
        try:
            baum = ast.parse(inhalt.lstrip(chr(0xFEFF)))
        except SyntaxError:
            continue
        for knoten in baum.body:
            if getattr(knoten, "name", None):
                oben.add(knoten.name)
            oben.update(z.id for z in getattr(knoten, "targets", []) if isinstance(z, ast.Name))
            if isinstance(knoten, ast.AnnAssign) and isinstance(knoten.target, ast.Name):
                oben.add(knoten.target.id)
    namen = []
    worte = [wort.split("(")[0].strip() for wort in re.findall(r"`([^`\n]+)`", m.group(1))]
    klassen = dart_klassen({w.split(".")[-1] for w in worte}, inhalte)  # Welle S92 (Kit-BL-396)
    # Welle S110 (Kit-BL-387): `get-summe -A 1` meint in PowerShell die Funktion Get-Summe
    ps = {n.lower(): n for n in oben} if any(p.endswith(".ps1") for p in inhalte) else {}
    for wort in worte:
        name = (wort.split() or [""])[0].split(".")[-1] if ps else wort.split(".")[-1]
        name = klassen.get(name, ps.get(name.lower(), name))
        if name in oben and name not in namen:
            namen.append(name)
    return namen


ZITAT_MIN = 8  # K31: kürzere Wörter in Backticks sind Namen, kein zitierter Code


def zitat_namen(block, inhalte):
    """Die Namen oberster Ebene um zitierten Code im Fund (K31): Ein Wort in Backticks im Block mit mindestens
    ZITAT_MIN Zeichen, das kein bloßer Name und kein Dateipfad ist, zählt als Zitat. Steht ein Zitat in den Zeilen
    eines Knotens oberster Ebene (Funktion, Klasse oder Wert) eines Texts aus inhalte, kommt sein Name dazu. Jeder
    Name einmal, in der Folge der Zitate; ein Text, der kein Python ist, zählt nicht."""
    zitate = []
    for wort in re.findall(r"`([^`\n]+)`", block):
        zitat = wort.strip()
        if (len(zitat) >= ZITAT_MIN and not zitat.isidentifier() and zitat not in zitate
                and not re.fullmatch(r"[\w./-]+\.(py|sh|js|php|dart|ps1|html|css|md|toml|yaml|json|txt)", zitat)):
            zitate.append(zitat)
    stellen = []
    for pfad, inhalt in inhalte.items():
        text = inhalt.replace("\r\n", "\n").lstrip(chr(0xFEFF))
        if pfad.endswith(".sh"):  # Welle S8c2: je Teil eines Skripts sein Name und seine Zeilen
            try:
                stellen += [(t.name, "\n".join(t.zeilen)) for t in bashteile.teile(text) if t.name]
            except bashteile.TeilFalsch:
                pass
            continue
        if pfad.endswith(".js"):  # Welle S75c (Kit-BL-395): ebenso je Teil eines Moduls
            try:
                stellen += [(t.name, "\n".join(t.zeilen)) for t in jsteile.teile(text) if t.name]
            except jsteile.TeilFalsch:
                pass
            continue
        if pfad.endswith((".php", ".dart", ".ps1")):  # Welle S84a (Kit-BL-582): ebenso in PHP; S92: Dart; S110: PowerShell
            modul = TEILE[Path(pfad).suffix]
            try:
                stellen += [(t.name, "\n".join(t.zeilen)) for t in modul.teile(text) if t.name]
            except modul.TeilFalsch:
                pass
            continue
        try:
            baum = ast.parse(text)
        except SyntaxError:
            continue
        zeilen = text.split("\n")
        for knoten in baum.body:
            ziele = getattr(knoten, "targets", None) or [getattr(knoten, "target", None)]
            namen = [knoten.name] if getattr(knoten, "name", None) else [z.id for z in ziele if isinstance(z, ast.Name)]
            if namen:
                stellen.append((namen[0], "\n".join(zeilen[knoten.lineno - 1:knoten.end_lineno])))
    namen = []
    for zitat in zitate:
        for name, rumpf in stellen:
            if zitat in rumpf and name not in namen:
                namen.append(name)
    return namen


def _mit_startblock(pfad, inhalt):
    """Ob die Datei ein Skript in Bash mit einem Startblock ist (bashteile.START)."""
    try:
        return pfad.endswith(".sh") and bashteile.START in bashteile.namen(inhalt.lstrip(chr(0xFEFF)))
    except bashteile.TeilFalsch:
        return False


def plan_text(f, aendern, lesen, wurzel=None):
    """Der Plan für bau: Aufgabe ist der Fund, Abnahme der Reproducer-Test. Je Name aus der Zeile Ort des Fixes
    (ort_namen) eine Zeile funktion; mit wurzel dazu die Namen, die der Fix-Plan einer Akte unter lesen nennt
    (akte_namen über die Dateien aus aendern, K26), die Namen um zitierten Code im Fund (zitat_namen über
    dieselben Dateien, K31) und der Startblock eines Skripts in Bash."""
    namen = ort_namen(f["block"])
    frei = [p for p in aendern if _TESTDATEI.fullmatch(p)]  # Welle S70 (Kit-BL-567)
    zusatz = ""
    vorgaben = projektregeln.fuer_frank(wurzel) if wurzel is not None else ""  # Welle S98 (Kit-BL-689)
    if wurzel is not None:
        wurzel = Path(wurzel)
        inhalte = {p: (wurzel / p).read_text(encoding="utf-8", errors="replace") for p in aendern
                   if (wurzel / p).is_file() and p not in frei}
        for p in lesen:
            if p.startswith(AKTEN + "/") and (wurzel / p).is_file():
                for name in akte_namen((wurzel / p).read_text(encoding="utf-8", errors="replace"), inhalte):
                    if name not in namen:
                        namen.append(name)
        for name in zitat_namen(f["block"], inhalte):
            if name not in namen:
                namen.append(name)
        klassen = dart_klassen(namen, inhalte)  # Welle S92 (Kit-BL-396)
        namen = list(dict.fromkeys(klassen.get(name, name) for name in namen))
        # Welle S105 (Kit-BL-714): Im Startblock eines Skripts stehen die Angaben des Menschen, und ein Fund kann ihn
        # nicht beim Namen nennen. In der Sprachrunde lag ein Fehler dort; Frank durfte nur drei Funktionen ändern, und
        # jeder Versuch ging zurück.
        if namen and bashteile.START not in namen and any(_mit_startblock(p, t) for p, t in inhalte.items()):
            namen.append(bashteile.START)
        if frei:
            zusatz = dienstfelder.abschnitt(wurzel, inhalte)
    if frei:
        zusatz = "\n" + freigabe_text(frei) + "\n" + zusatz
    zaun = ("".join(f"aendern: {p}\n" for p in aendern) + "".join(f"lesen: {p}\n" for p in lesen)
            + "".join(f"funktion: {n}\n" for n in namen))
    return (f"# Frank lokal: {f['hm']}\n\n"
            f"Geschrieben von werkbank.py frank aus {BEUTEBUCH}.\n\n"
            f"## Stufe 1: {f['titel']} ({f['hm']})\n\n"
            "Behebe den Fund unten im Code. Der Abnahmetest zeigt den Fehler: Er schlägt jetzt fehl und wird mit "
            "dem Fix grün. Alle anderen Tests bleiben grün.\n\n"
            f"{f['block']}\n\n{vorgaben}"
            f"{ZAUN}bauauftrag\n{zaun}abnahme: {f['reproducer']}\n{ZAUN}\n{zusatz}")


def freigabe_text(frei):
    """Der Absatz im Plan, wenn der Mensch Tests für den Frank-Fix freigab (Welle S70, Kit-BL-567)."""
    welche, einer = ", ".join(frei), len(frei) == 1
    return (f"Freigabe des Menschen (Kit-BL-567): {welche} {'schreibt' if einer else 'schreiben'} den Fehler fest, so "
            f"nennt es Axel in seiner Akte, und der Mensch hat freigegeben, dass dieser Fix "
            f"{'den Test' if einer else 'die Tests'} anpasst. Ändere darin nur die Fälle, die dein Fix rot macht, "
            "und was sie brauchen (Hilfsfunktionen, Attrappen); ein angepasster Fall prüft das richtige Verhalten, "
            "wie der Fund es erwartet. Jeder Fall behält seinen Namen und jede Prüfung (assert), kein skip, kein "
            "xfail.\n")


def ohne_xfail(text):
    """Der Test ohne xfail-Marken (Dekoratoren und pytestmark), damit er rot zählt; nicht lesbar: unverändert."""
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return text
    weg = set()
    for knoten in ast.walk(baum):
        for d in getattr(knoten, "decorator_list", []):
            if "xfail" in ast.unparse(d):
                weg.update(range(d.lineno - 1, d.end_lineno))
        if (isinstance(knoten, ast.Assign) and "xfail" in ast.unparse(knoten.value)
                and any(getattr(z, "id", None) == "pytestmark" for z in knoten.targets)):
            weg.update(range(knoten.lineno - 1, knoten.end_lineno))
    zeilen = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return "\n".join(z for i, z in enumerate(zeilen) if i not in weg)


_NAME = re.compile(r"`([A-Za-z_][\w-]*)\.([A-Za-z_][\w-]*)(?:\([^`]*\))?`")  # mit -: Get-Summe (Welle S110)


def js_modul(wurzel, modul):
    """Der Pfad des Moduls <modul>.js unter src/ (Welle S79, Kit-BL-587): src/<modul>.js, sonst die eine Datei des
    Namens in einem Ordner darunter (src/logik/, src/oberflaeche/ …); gibt es keine oder mehrere, src/<modul>.js."""
    oben = f"{kitpfade.produktivcode()}/{modul}.js"
    if (Path(wurzel) / oben).is_file():
        return oben
    treffer = sorted((Path(wurzel) / kitpfade.produktivcode()).rglob(f"{modul}.js"))
    return treffer[0].relative_to(wurzel).as_posix() if len(treffer) == 1 else oben


def php_datei(wurzel, modul, endung=".php"):
    """Der Pfad der Datei <modul>.php unter src/ (Welle S84a, Kit-BL-582), wie js_modul: src/<modul>.php, sonst die eine
    Datei des Namens in einem Ordner darunter (src/logik/, src/daten/); gibt es keine oder mehrere, src/<modul>.php.
    Seit Welle S92 mit endung .dart auch die Datei in Dart."""
    oben = f"{kitpfade.produktivcode()}/{modul}{endung}"
    if (Path(wurzel) / oben).is_file():
        return oben
    treffer = sorted((Path(wurzel) / kitpfade.produktivcode()).rglob(f"{modul}{endung}"))
    return treffer[0].relative_to(wurzel).as_posix() if len(treffer) == 1 else oben


def _ps_teil(wurzel, modul, name, gezeigt):
    """Welle S110 (Kit-BL-387): der Teil name einer Datei in PowerShell unter src/ als (Pfad, Teil), groß und klein
    gleich; modul ist der Dateiname ohne Endung, leer heißt jede Datei. Das Programm und eine Datei der Logik heißen oft
    gleich (src/einkauf.ps1 und src/logik/einkauf.ps1), darum zählt die erste, die den Teil hat. Dateien in gezeigt
    fehlen; None, wenn nichts passt."""
    for p in sorted((Path(wurzel) / kitpfade.produktivcode()).rglob("*.ps1")):
        pfad = p.relative_to(wurzel).as_posix()
        if pfad in gezeigt or (modul and p.stem.lower() != modul.lower()):
            continue
        try:
            alle = pwshteile.teile(p.read_text(encoding="utf-8", errors="replace"))
        except pwshteile.TeilFalsch:
            continue
        treffer = next((t for t in alle if (t.name or "").lower() == name.lower()), None)
        if treffer is not None:
            return pfad, treffer
    return None


def code_aus_erwartung(wurzel, f, gezeigt):
    """Der Code, den die Erwartung des Funds als `modul.name` nennt (K24): Funktion, Klasse oder Konstante aus
    src/<modul>.py. In PowerShell (Welle S110, Kit-BL-387) genügt der Name der Funktion, `Get-Summe`. Dateien in gezeigt
    stehen schon ganz im Auftrag und fehlen hier; leer, wenn nichts passt."""
    zeilen = f["block"].split("\n")
    i = next((j for j, z in enumerate(zeilen) if z.startswith("- **Erwartung**:")), None)
    if i is None:
        return ""
    erwartung = [zeilen[i]]
    for z in zeilen[i + 1:]:
        if not z.startswith("  "):
            break
        erwartung.append(z)
    teile = []
    genannt = _NAME.findall("\n".join(erwartung))
    funde = {(m, n): _ps_teil(wurzel, m, n, gezeigt) for m, n in dict.fromkeys(
        genannt + [("", n) for n in re.findall(r"`([A-Za-z]+-\w+)\b[^`.]*`", "\n".join(erwartung))])}
    for pfad, teil in {(p, t.name): (p, t) for p, t in filter(None, funde.values())}.values():
        teile.append(f"--- {pfad}: {teil.name} ---\n" + bauauftrag.umzaeunen("\n".join(teil.zeilen), "powershell"))
    for modul, name in dict.fromkeys(genannt):
        if funde[modul, name]:
            continue
        pfad = f"src/{modul}.py"
        skript = f"src/{modul}.sh"  # Welle S8c2: ein Skript in Bash nach seinen Teilen
        modul_php = php_datei(wurzel, modul)  # Welle S84a (Kit-BL-582): eine Datei in PHP nach ihren Teilen
        if not (Path(wurzel) / pfad).is_file() and modul_php not in gezeigt and (Path(wurzel) / modul_php).is_file():
            try:
                alle = phpteile.teile((Path(wurzel) / modul_php).read_text(encoding="utf-8", errors="replace"))
            except phpteile.TeilFalsch:
                continue
            treffer = next((t for t in alle if t.name == name), None)
            if treffer is not None:
                teile.append(f"--- {modul_php}: {name} ---\n" + bauauftrag.umzaeunen("\n".join(treffer.zeilen), "php"))
            continue
        in_dart = php_datei(wurzel, modul, ".dart")  # Welle S92 (Kit-BL-396): eine Datei in Dart nach ihren Teilen
        if not (Path(wurzel) / pfad).is_file() and in_dart not in gezeigt and (Path(wurzel) / in_dart).is_file():
            try:
                alle = dartteile.teile((Path(wurzel) / in_dart).read_text(encoding="utf-8", errors="replace"))
            except dartteile.TeilFalsch:
                continue
            treffer = next((t for t in alle if t.name == name), None)
            if treffer is not None:
                teile.append(f"--- {in_dart}: {name} ---\n" + bauauftrag.umzaeunen("\n".join(treffer.zeilen), "dart"))
            continue
        modul_js = js_modul(wurzel, modul)  # Welle S75c (Kit-BL-395): ein Modul in JavaScript nach seinen Teilen
        if not (Path(wurzel) / pfad).is_file() and modul_js not in gezeigt and (Path(wurzel) / modul_js).is_file():
            try:
                alle = jsteile.teile((Path(wurzel) / modul_js).read_text(encoding="utf-8", errors="replace"))
            except jsteile.TeilFalsch:
                continue
            treffer = next((t for t in alle if t.name == name), None)
            if treffer is not None:
                teile.append(f"--- {modul_js}: {name} ---\n"
                             + bauauftrag.umzaeunen("\n".join(treffer.zeilen), "javascript"))
            continue
        if not (Path(wurzel) / pfad).is_file() and skript not in gezeigt and (Path(wurzel) / skript).is_file():
            try:
                alle = bashteile.teile((Path(wurzel) / skript).read_text(encoding="utf-8", errors="replace"))
            except bashteile.TeilFalsch:
                continue
            treffer = next((t for t in alle if t.name == name), None)
            if treffer is not None:
                teile.append(f"--- {skript}: {name} ---\n" + bauauftrag.umzaeunen("\n".join(treffer.zeilen), "bash"))
            continue
        if pfad in gezeigt or not (Path(wurzel) / pfad).is_file():
            continue
        text = (Path(wurzel) / pfad).read_text(encoding="utf-8", errors="replace")
        try:
            baum = ast.parse(text)
        except SyntaxError:
            continue
        for knoten in baum.body:
            if isinstance(knoten, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                namen = [knoten.name]
            else:
                namen = [z.id for z in getattr(knoten, "targets", []) if isinstance(z, ast.Name)]
            if name in namen:
                teile.append(f"--- {pfad}: {name} ---\n"
                             + bauauftrag.umzaeunen(ast.get_source_segment(text, knoten), "python"))
                break
    return "=== CODE AUS DER ERWARTUNG ===\n" + "\n".join(teile) + "\n" if teile else ""


def raise_zeilen(wurzel, f):
    """Wie der Code die Ausnahmen wirft, die der Fund in Backticks nennt (K25): jede raise-Anweisung unter src/, die
    einen dieser Namen wirft, mit Datei und Zeile, höchstens 20; leer, wenn der Code keinen davon wirft. Im Kit
    ist src/ der Produktivcode aus TEAM_PRODUKTIVCODE (Welle S5b). Seit Welle S75c (Kit-BL-395) auch jede Zeile
    throw new <Name>( in einem Modul src/*.js, seit Welle S92 throw <Name>( in Dart, seit Welle S110
    throw [<Name>]::new( in PowerShell."""
    namen = {w.split("(")[0].strip().split(".")[-1] for w in re.findall(r"`([^`]+)`", f["block"])}
    funde = []
    # Welle S79: auch in Ordnern; S84a: auch PHP; S92: Dart; S110: PowerShell
    for pfad in sorted(p for e in ("*.js", "*.php", "*.dart", "*.ps1")
                       for p in (Path(wurzel) / kitpfade.produktivcode()).rglob(e)):
        zeilen = pfad.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").split("\n")
        rel = pfad.relative_to(wurzel).as_posix()
        funde += [f"{rel}:{nr}: {z.strip()}" for nr, z in enumerate(zeilen, 1)
                  if (m := re.search(r"\bthrow\s+(?:new\s+|const\s+)?\\?([A-Za-z_$][\w$]*)\s*\(", z)
                      or re.search(r"\bthrow\s+\[(?:\w+\.)*(\w+)\]::new\(", z, re.I))
                  and m.group(1) in namen]
    for pfad in sorted((Path(wurzel) / kitpfade.produktivcode()).glob("*.py")):
        text = pfad.read_text(encoding="utf-8", errors="replace")
        try:
            baum = ast.parse(text)
        except SyntaxError:
            continue
        stellen = []
        for knoten in ast.walk(baum):
            if isinstance(knoten, ast.Raise) and knoten.exc is not None:
                ziel = knoten.exc.func if isinstance(knoten.exc, ast.Call) else knoten.exc
                name = ziel.attr if isinstance(ziel, ast.Attribute) else getattr(ziel, "id", None)
                if name in namen:
                    stellen.append((knoten.lineno, ast.get_source_segment(text, knoten)))
        funde += [f"src/{pfad.name}:{nr}: {quelle}" for nr, quelle in sorted(stellen)]
    if not funde:
        return ""
    return "=== SO WIRFT DER CODE DIE GENANNTEN AUSNAHMEN ===\n" + "\n".join(funde[:20]) + "\n\n"


TEIL_ZUSAGE = ("\n=== TEIL {k} VON {n} ===\nSchreibe in diesem Teil nur Tests für diese Zusagen der Erwartung:\n"
               "{liste}\n")


def zusagen(f):
    """Die Zusagen der Erwartung (K25, BL-34), je Satz eine: der Text nach der Zusicherung und ihrem Doppelpunkt,
    ohne Zusicherung der ganze Text der Zeile Erwartung samt Folgezeilen. Den Namen der Zusicherung erkennt zusagen
    nur in geraden Anführungszeichen, wie in sweep.REGELN; mit anderen Anführungszeichen gilt die Erwartung als ohne
    Zusicherung."""
    zeilen = f["block"].split("\n")
    i = next((j for j, z in enumerate(zeilen) if z.startswith("- **Erwartung**:")), None)
    if i is None:
        return []
    stuecke = [zeilen[i][len("- **Erwartung**:"):].strip()]
    for z in zeilen[i + 1:]:
        if not z.startswith("  "):
            break
        stuecke.append(z.strip())
    text = " ".join(stuecke)
    m = re.match(r'Zusicherung\b(?:\s+"[^"]*")?:\s+', text)
    rumpf = text[m.end():] if m else text
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z`"])', rumpf) if s.strip()]


def teile_der_zusagen(f):
    """Je Gruppe der Zusagen ein Text für den Testschreiber, höchstens teile.TEILE (K25); unter zwei Gruppen keiner."""
    gruppen = teile.gruppen(zusagen(f))
    if len(gruppen) < 2:
        return []
    return [TEIL_ZUSAGE.format(k=k, n=len(gruppen), liste="\n".join(f"- {z}" for z in gruppe))
            for k, gruppe in enumerate(gruppen, 1)]


def changelog_zeile(f, commit):
    """Der Eintrag im CHANGELOG: Titel, Fund, Commit, Nachweis."""
    return (f"- **{f['titel']} ({f['hm']}, {commit}).** Behoben von Frank lokal (werkbank.py frank); "
            f"Nachweis `{f['reproducer']}`.")


def changelog_neu(text, zeile):
    """Der CHANGELOG mit zeile als erstem Eintrag unter ### Fixes im Abschnitt ## [Unreleased], mit LF."""
    zeilen = text.replace("\r\n", "\n").split("\n")
    start = next((i for i, z in enumerate(zeilen) if z.startswith("## [Unreleased]")), None)
    if start is None:
        raise FrankFalsch(f"{CHANGELOG}: Abschnitt ## [Unreleased] fehlt")
    for i in range(start + 1, len(zeilen)):
        if zeilen[i].startswith("## "):
            break
        if zeilen[i].strip() == "### Fixes":
            j = i + 1
            while j < len(zeilen) and zeilen[j] == "":
                j += 1
            rest = zeilen[j:]
            trenner = [] if rest and rest[0].startswith("- ") else [""]
            return "\n".join(zeilen[:i + 1] + ["", zeile] + trenner + rest)
    raise FrankFalsch(f"{CHANGELOG}: ### Fixes fehlt unter ## [Unreleased]")


def status_setzen(wurzel, hm, commit):
    """Status auf erledigt (Frank-Fix, commit) über das Werkzeug des Kits; scheitert es: FrankFalsch."""
    r = subprocess.run([sys.executable, str(WERKZEUG), "--pfad", str(Path(wurzel) / BEUTEBUCH),
                        "set", hm, f"erledigt (Frank-Fix, {commit})"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise FrankFalsch(f"Status von {hm} nicht gesetzt: {(r.stderr or r.stdout).strip()}")


TESTSCHREIBER = """Du schreibst den Reproducer-Test zu einem Fund aus dem Beutebuch eines Python-Projekts. Unten stehen der Fund, die Dateien, wie sie jetzt sind, und der Name der Testdatei. Der Test soll jetzt fehlschlagen, weil der Fehler aus dem Fund im Code steckt, und grün werden, sobald er behoben ist.

Regeln:
- Antworte nur mit dem Inhalt der Testdatei, ohne Text davor oder danach.
- pytest: Jede Testfunktion heißt test_… und prüft mit assert oder pytest.raises.
- Je Zusage der Zeile Erwartung genau ein assert oder pytest.raises. Prüfe nichts, was die Erwartung nicht zusagt.
- Der Test scheitert nur an einer Prüfung, nie an sich selbst: keine Ausnahme im eigenen Code des Tests.
- Kein skip, kein xfail. Dateien schreibst du nur unter tmp_path.
- Nie das echte LM Studio: Ruft der Code lmsteuerung.Sitzung oder lmrest.auftrag, ersetzt der Test beide mit monkeypatch durch Attrappen.
- Wirft eine Attrappe eine Ausnahme des Codes, dann so, wie der Code sie wirft (Abschnitt SO WIRFT DER CODE), mit denselben Argumenten.
- Die Module unter src/ werden direkt importiert, etwa import rechner für src/rechner.py. Eine Fixture, die der Test braucht, schreibt er selbst; aus einer conftest.py nimmt er nur, was unter DATEIEN steht."""

# Welle S8c2 (BL-385): in einem Bash-Projekt bleibt der Reproducer-Test pytest und ruft die Skripte als Prozess auf.
TESTSCHREIBER_BASH = (TESTSCHREIBER.replace("eines Python-Projekts", "eines Bash-Projekts")
                      .replace(abnahmetest.MODULE_SATZ,
                               "- Die Skripte unter src/ ruft der Test als Prozess auf: WURZEL = "
                               "Path(__file__).resolve().parents[1], dann subprocess.run([\"bash\", str(WURZEL / "
                               "\"src\" / \"<name>.sh\"), ...], capture_output=True, text=True). Programme wie "
                               "apt oder sudo ersetzt er durch Attrappen in einem Ordner unter tmp_path, den er vorn "
                               "in PATH setzt, oder über die Umgebungsvariablen, die der Fund nennt. Eine Fixture, "
                               "die er braucht, schreibt er selbst."))


# Welle S75c (Kit-BL-395): in einem JavaScript-Projekt bleibt der Reproducer-Test pytest und ruft den Code über die
# Brücke zu Node, nach denselben Regeln wie der Abnahmetest (abnahmetest.REGELN_BRUECKE); Attrappen für LM Studio und
# für Ausnahmen des Codes gibt es dort nicht.
TESTSCHREIBER_JS = (TESTSCHREIBER.replace("eines Python-Projekts", "eines JavaScript-Projekts")
                    .replace("- Nie das echte LM Studio: Ruft der Code lmsteuerung.Sitzung oder lmrest.auftrag, "
                             "ersetzt der Test beide mit monkeypatch durch Attrappen.\n", "")
                    .replace("- Wirft eine Attrappe eine Ausnahme des Codes, dann so, wie der Code sie wirft (Abschnitt "
                             "SO WIRFT DER CODE), mit denselben Argumenten.\n", "")
                    .replace(abnahmetest.MODULE_SATZ, abnahmetest.REGELN_BRUECKE))


# Welle S84a (Kit-BL-582): ebenso in einem PHP-Projekt, nach den Regeln des Abnahmetests (abnahmetest.REGELN_PHP); nur
# den Fall ohne Datenbank, den kein Abnahmetest prüft (Kit-BL-611), darf der Reproducer zeigen, wenn es im Fund um ihn
# geht (Welle S89, Kit-BL-621): Sonst ließe sich eine Seite, die ohne Datenbank eine leere Liste zeigt, nie beheben.
OHNE_DATENBANK = "Einen Fall ohne Datenbank (etwa ohne DB_DSN) prüft darum kein Test (Kit-BL-611)."
FUND_OHNE_DATENBANK = ("Geht es im Fund darum, dass die Datenbank nicht erreichbar ist, ist genau das der Fall: Dann "
                       "ruft der Test ohne db=db und prüft, was der Mensch sieht (Kit-BL-621). Sonst prüft kein Test "
                       "einen Fall ohne Datenbank.")
TESTSCHREIBER_PHP = (TESTSCHREIBER.replace("eines Python-Projekts", "eines PHP-Projekts")
                     .replace("- Nie das echte LM Studio: Ruft der Code lmsteuerung.Sitzung oder lmrest.auftrag, "
                              "ersetzt der Test beide mit monkeypatch durch Attrappen.\n", "")
                     .replace("- Wirft eine Attrappe eine Ausnahme des Codes, dann so, wie der Code sie wirft "
                              "(Abschnitt SO WIRFT DER CODE), mit denselben Argumenten.\n", "")
                     .replace(abnahmetest.MODULE_SATZ, abnahmetest.REGELN_PHP)
                     .replace(OHNE_DATENBANK, FUND_OHNE_DATENBANK))


# Welle S92 (Kit-BL-396): ebenso in einem Flutter-Projekt, nach den Regeln des Abnahmetests (abnahmetest.REGELN_FLUTTER)
TESTSCHREIBER_FLUTTER = (TESTSCHREIBER.replace("eines Python-Projekts", "eines Flutter-Projekts")
                         .replace("- Nie das echte LM Studio: Ruft der Code lmsteuerung.Sitzung oder lmrest.auftrag, "
                                  "ersetzt der Test beide mit monkeypatch durch Attrappen.\n", "")
                         .replace("- Wirft eine Attrappe eine Ausnahme des Codes, dann so, wie der Code sie wirft "
                                  "(Abschnitt SO WIRFT DER CODE), mit denselben Argumenten.\n", "")
                         .replace(abnahmetest.MODULE_SATZ, abnahmetest.REGELN_FLUTTER)
                         .replace("Zeichen für Zeichen aus der Aufgabe", "Zeichen für Zeichen aus dem Abschnitt DIE "
                                  "APP, aus DATEIEN oder aus dem Fund (\"Neue Aufgabe\" und \"Hinzufügen\" oben sind "
                                  "nur Beispiele)"))


# Welle S110 (Kit-BL-387): ebenso in einem PowerShell-Projekt (abnahmetest.REGELN_PWSH)
TESTSCHREIBER_PWSH = (TESTSCHREIBER.replace("eines Python-Projekts", "eines PowerShell-Projekts")
                      .replace("- Nie das echte LM Studio: Ruft der Code lmsteuerung.Sitzung oder lmrest.auftrag, "
                               "ersetzt der Test beide mit monkeypatch durch Attrappen.\n", "")
                      .replace("- Wirft eine Attrappe eine Ausnahme des Codes, dann so, wie der Code sie wirft "
                               "(Abschnitt SO WIRFT DER CODE), mit denselben Argumenten.\n", "")
                      .replace(abnahmetest.MODULE_SATZ, abnahmetest.REGELN_PWSH))


def testschreiber(aendern):
    """Die Vorgabe des Testschreibers für die Dateien des Funds: TESTSCHREIBER_BASH, wenn jede ein Skript in Bash ist,
    TESTSCHREIBER_JS, wenn eine ein Modul, eine Seite oder ein Stil in JavaScript ist (Welle S75c), in PHP, Flutter und
    PowerShell ihre eigene, sonst TESTSCHREIBER (Welle S8c2)."""
    if wege.sprache_aus_dateien(aendern).name == "bash":
        return TESTSCHREIBER_BASH
    if any(p.split(" ", 1)[0].endswith(".php") for p in aendern):  # Welle S84a (Kit-BL-582)
        return TESTSCHREIBER_PHP
    if any(p.split(" ", 1)[0].endswith(".dart") for p in aendern):  # Welle S92 (Kit-BL-396)
        return TESTSCHREIBER_FLUTTER
    if any(p.split(" ", 1)[0].endswith(".ps1") for p in aendern):  # Welle S110 (Kit-BL-387)
        return TESTSCHREIBER_PWSH
    js = (wege.SPRACHEN["js"].endung, *wege.GANZE["js"])
    if any(p.split(" ", 1)[0].endswith(js) for p in aendern):
        return TESTSCHREIBER_JS
    return TESTSCHREIBER


GEGENLESER = (
    "Du liest einen Reproducer-Test gegen den Fund, für den er geschrieben ist. Prüfe zweierlei: Verlangt eine "
    "Testfunktion etwas, das die Erwartung des Funds nicht zusagt? Fehlt eine Zusage der Erwartung, die kein assert "
    "prüft?\n\n"
    "Antworte mit OK, wenn alles passt. Sonst schreibe je Einwand genau eine Zeile in einer dieser Formen:\n"
    'test_name: "wörtliches Zitat aus dem Fund" Grund\n'
    'fehlt: "wörtliches Zitat aus der Erwartung" Grund\n'
    "Das Zitat steht Zeichen für Zeichen im Fund. Kein anderer Text.")


# Welle S90 (Kit-BL-630): Geht es im Fund um die fehlende Datenbank, ist die Meldung der Brücke „Der Test gab kein db=
# mit“ kein Fehler des Tests, sondern der Absturz, den er zeigen soll (FUND_OHNE_DATENBANK).
_UM_DIE_DATENBANK = re.compile(r"ohne (?:die |eine )?Datenbank\b|Datenbank\b[^.\n]{0,80}(?:nicht erreichbar|nicht läuft|"
                               r"angehalten|gestoppt|ist aus\b|fehlt)", re.IGNORECASE)


GRUEN = "Der Test schlägt ohne Fix nicht fehl"  # mit (Code 0) sucht es fakten.ungeprueft in der Notiz


def _urteil(erg, block=""):
    """Warum ein Lauf nicht als rot zählt, oder None (K22): rot heißt, ein Test scheitert an einer Prüfung, keiner an
    sich selbst, ohne Sammel- oder Setup-Fehler; K24: ohne LM Studio (tests/conftest.py sperrt es mit KEIN_LM). Mit
    block, dem Fund, zählt ein Absturz ohne Datenbank, wenn es im Fund um ihn geht (_UM_DIE_DATENBANK)."""
    if KEIN_LM in (erg.get("ausgabe") or ""):
        return ("Der Test erreicht LM Studio: lmsteuerung.Sitzung und lmrest.auftrag gehören als Attrappe in den Test "
                "(monkeypatch), nie das echte LM Studio.")
    if erg.get("sammelfehler") or erg.get("fehler"):
        return "Der Test sammelt nicht oder scheitert im Setup: Er muss laufen und an einer Prüfung scheitern."
    an_sich = [z for z in erg.get("an_sich") or []
               if not (testdatenbank.MARKE in z and _UM_DIE_DATENBANK.search(block))]
    if an_sich:
        return ("Der Test scheitert an sich selbst, nicht an einer Prüfung (Ausnahme im eigenen Code des Tests): "
                + "; ".join(an_sich))
    if erg.get("code") != 1 or not erg.get("gescheitert"):
        return f"{GRUEN} (Code {erg.get('code')}): Er zeigt den Fehler aus dem Fund nicht."
    return None


# Welle S92 (Kit-BL-396): In der Generalprobe für Flutter wurde ein Fehlalarm zum Fund: Sein Test tippte in ein Feld
# „Neue Aufgabe“, das es in der App nicht gibt (der Name stand im Beispiel der Vorgabe). So ist ein Test rot, ob der
# Fund stimmt oder nicht. Der Testschreiber bekommt darum die Texte der App (app_texte), und sucht ein Test einen Text,
# den nichts und niemand kennt, zählt er nicht als rot (erfundene_texte).
_SUCHT = re.compile(r"AssertionError: (?:(?:das Feld )?„([^\n]+?)“(?: bei „([^\n]+?)“)? ist nicht zu sehen|"
                    r"kein Haken, Schalter oder Knopf zur Wahl bei „([^\n]+?)“); (zu sehen[^\n]*)")
_GRIFFE = frozenset({"druecke", "halte", "tippe", "bestaetige", "wische", "ziehe", "rolle", "zeigt", "schalte", "haken",
                     "aktiv", "stil", "lage", "feld", "fehler"})
_SCHRITTE = re.compile(r"^- \*\*Reproschritte\*\*:.*?(?=^- \*\*|\Z)", re.M | re.S)
_VON_FLUTTER = frozenset({"OK", "Cancel", "Abbrechen", "Back", "Zurück", "Close", "Schließen", "Show menu",
                          "Menü anzeigen", "Open navigation menu", "Navigationsmenü öffnen"})


def app_texte(wurzel, gezeigt):
    """Der Abschnitt DIE APP für den Test zu einem Fund in Flutter: ob es src/main.dart gibt, und welche Texte in den
    Seiten stehen, die nicht unter gezeigt im Auftrag sind; leer in jeder anderen Sprache."""
    if wege.stack_oder_python(wurzel) != "flutter":
        return ""
    src = Path(wurzel) / kitpfade.produktivcode()
    start = f"{kitpfade.produktivcode()}/main.dart"
    zeilen = []
    for pfad in [*sorted(src.glob("*.dart")), *sorted((src / "oberflaeche").rglob("*.dart"))]:
        rel = pfad.relative_to(wurzel).as_posix()
        texte = [] if rel in gezeigt else dartteile.beschriftungen(pfad.read_text(encoding="utf-8", errors="replace"))
        if texte:
            zeilen.append(f"- {rel}: " + ", ".join(f"„{t}“" + (f" ({w})" if w else "") for t, w in texte[:40]))
    return ("=== DIE APP ===\n"
            + (f"{start} gibt es: Ein Test darf die ganze App mit app() bedienen." if (Path(wurzel) / start).is_file()
               else f"{start} gibt es nicht: Ein Widget oder eine Seite prüft der Test mit zeige(…), nie mit app().")
            + ("\nDiese Texte stehen in ihren Seiten (<> ist ein Wert, in Klammern, wofür der Text da ist):\n"
               + "\n".join(zeilen) if zeilen else "") + "\n\n")


def _kennt(name, block, daten, code):
    """Ob es den Text name, den ein Test auf dem Bildschirm sucht, irgendwo gibt: im Fund (ohne die Reproschritte, die
    nur sagen, wie man hinkommt), in den Daten des Tests, im Code oder in Flutter selbst (_VON_FLUTTER, etwa die Knöpfe
    der Auswahl eines Datums). Ein Text ohne Buchstaben ist ein Wert, einer mit einer Zahl darin ist zusammengesetzt
    („27. Dezember“): Da zählt jedes Wort. #name steht im Code als Zeichenkette."""
    schluessel, name = name.startswith("#"), " ".join(name.removeprefix("#").split())
    if not re.search(r"[^\W\d_]", name) or name in _VON_FLUTTER:
        return True
    if not schluessel and re.search(r"\d", name):
        return all(_kennt(w, block, daten, code) for w in re.findall(r"[^\W\d_]{2,}", name))
    ganz = rf"(?<!\w){re.escape(name)}(?!\w)"
    if re.search(ganz, " ".join(_SCHRITTE.sub("", block).split()), re.IGNORECASE):
        return True
    if any(name in d or len(d) > 1 and d in name for d in daten):
        return True
    for text in code:
        if not schluessel and re.search(ganz, text):  # auch der Wert eines enum
            return True
        for m in dartteile.muster(text):
            teile = m.split("<>")
            if any(c.isalpha() for c in "".join(teile)) and re.fullmatch(".*".join(map(re.escape, teile)), name):
                return True
    return False


def erfundene_texte(wurzel, test, ausgabe, block):
    """Warum ein roter Test in Flutter nicht zählt: Er sucht einen Text auf dem Bildschirm, den es weder im Code noch im
    Fund noch in den Daten des Tests gibt; sonst None. Welchen Text er suchte, sagt die Meldung der Brücke."""
    treffer = _SUCHT.findall(ausgabe)
    if not treffer:
        return None
    try:
        baum = ast.parse(test)
    except SyntaxError:
        return None
    namen = set()  # die Texte, mit denen der Test etwas sucht, und die Beschreibungen: keine Daten
    for k in ast.walk(baum):
        if isinstance(k, ast.Call) and getattr(k.func, "attr", None) in _GRIFFE:
            worte = k.args[:1] if k.func.attr == "tippe" else k.args
            namen.update(id(a) for a in [*worte, *(w.value for w in k.keywords if w.arg != "text")])
        elif isinstance(k, ast.Expr):
            namen.add(id(k.value))
    daten = {" ".join(k.value.split()) for k in ast.walk(baum)
             if isinstance(k, ast.Constant) and isinstance(k.value, str) and id(k) not in namen}
    code = [p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
            for p in sorted((Path(wurzel) / kitpfade.produktivcode()).rglob("*.dart"))]
    fremd = {n: da for *gesucht, da in treffer for n in gesucht if n and not _kennt(n, block, daten, code)}
    if not fremd:
        return None
    gesucht, da = ", ".join(f"„{n}“" for n in fremd), next(iter(fremd.values()))[:600]
    return (f"Der Test sucht in der App {gesucht}, und das gibt es dort nicht: Der Text steht weder im Code unter src/ "
            "noch in Erwartung oder Realität des Funds. So ist der Test rot, ob der Fund stimmt oder nicht. Nimm einen "
            f"Text, den die App hat ({da}), oder rufe die Funktion aus dem Fund mit rufe(…) auf.")


def nicht_rot(wurzel, test, erg, block=""):
    """Warum der Lauf erg eines Tests zum Fund block nicht als rot zählt (_urteil, erfundene_texte), oder None."""
    return _urteil(erg, block) or erfundene_texte(wurzel, test, erg.get("ausgabe") or "", block)


def _laufen(wurzel, inhalt, ziel):
    """Test (Bytes) an sein Ziel, laufen lassen, wieder weg; das Ergebnis von bausteine.abnahme."""
    pfad = Path(wurzel) / ziel
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_bytes(inhalt)
    try:
        return bausteine.abnahme(wurzel, [ziel])
    finally:
        pfad.unlink()


ATTRAPPE = "Der Test ersetzt eine Funktion aus dem Fund durch eine Attrappe und prüft sie so nicht"
FREIE_ATTRAPPEN = (("lmsteuerung", "Sitzung"), ("lmrest", "auftrag"))


def attrappen(test, block):
    """Die Funktionen aus dem Fund, die der Test durch eine Attrappe ersetzt (K30, Entscheid des Owners Nr. 4): je Aufruf
    setattr(modul, "name", ...) oder setattr("modul.name", ...) im Test, auch monkeypatch.setattr, das Paar (modul,
    name), wenn der Fund es nennt: im Ort des Fixes (eine Datei src/<modul>.py und ein Name aus ort_namen) oder in
    der Zeile Realität als modul.name in Backticks. FREIE_ATTRAPPEN zählen nie. Liste modul.name, sortiert, jedes
    einmal; ein Test, der nicht kompiliert, hat keine."""
    try:
        baum = ast.parse(test)
    except SyntaxError:
        return []
    zeilen = block.replace("\r\n", "\n").split("\n")
    ort = next((z for z in zeilen if z.startswith("- **Ort des Fixes**:")), "")
    realitaet = next((z for z in zeilen if z.startswith("- **Realität**:")), "")
    namen = {(Path(p).stem, n) for p in re.findall(r"`src/([\w/-]+)\.(?:py|sh|js)`", ort) for n in ort_namen(block)}
    for stueck in re.findall(r"`([^`]+)`", realitaet):
        namen.update(re.findall(r"\b([a-z_]\w*)\.([A-Za-z_]\w*)", stueck))
    ergebnis = set()
    for knoten in ast.walk(baum):
        if not (isinstance(knoten, ast.Call) and len(knoten.args) >= 2
                and getattr(knoten.func, "attr", getattr(knoten.func, "id", None)) == "setattr"):
            continue
        ziel, name = knoten.args[0], knoten.args[1]
        if (isinstance(name, ast.Constant) and isinstance(name.value, str)
                and not (isinstance(ziel, ast.Constant) and isinstance(ziel.value, str) and "." in ziel.value)):
            modul = (ziel.value.rsplit(".", 1)[-1]
                    if isinstance(ziel, ast.Constant) and isinstance(ziel.value, str)
                    else getattr(ziel, "attr", getattr(ziel, "id", "")))
            paar = (modul, name.value)
        elif isinstance(ziel, ast.Constant) and isinstance(ziel.value, str) and "." in ziel.value:
            modul, _, name = ziel.value.rpartition(".")
            modul = modul.rsplit(".", 1)[-1]
            if (modul, name) in namen and (modul, name) not in FREIE_ATTRAPPEN:
                ergebnis.add(f"{modul}.{name}")
            continue
        else:
            continue
        if paar in namen and paar not in FREIE_ATTRAPPEN:
            ergebnis.add(".".join(paar))
    return sorted(ergebnis)


def rot(wurzel, quelle, ziel, block=""):
    """Test an sein Ziel, laufen lassen, wieder weg. (rot, Ausgabe); rot nach nicht_rot, sonst steht der Grund am Ende.
    Ersetzt der Test eine Funktion aus dem Fund block (attrappen, K30), ist er nicht rot, ohne Lauf."""
    test = (Path(wurzel) / quelle).read_bytes()
    falsch = attrappen(test.decode("utf-8", "replace"), block)
    if falsch:
        return False, f"{ATTRAPPE}: {', '.join(falsch)}"
    erg = _laufen(wurzel, test, ziel)
    grund = nicht_rot(wurzel, test.decode("utf-8", "replace"), erg, block)
    return grund is None, erg["ausgabe"] if grund is None else f"{erg['ausgabe']}\n{grund}"


# Welle S73 (Kit-BL-573): In Kaskade 7 von `Feld L` meldete Harry, der Diff füge `_cmd_spieltag` eine Behandlung von
# sqlite3.OperationalError hinzu, entgegen der Zusage „die Fehlermeldungen … bleiben unverändert“. Sie stand dort seit
# Kaskade 6. Sein Test verlangte einen Traceback, und Frank machte ihn grün, indem er die Behandlung entfernte.
WIDERLEGT = 9  # auftrag_anlegen: der Fund ist keine Regression dieser Kaskade (keine_regression)
BLEIBT = re.compile(r"unverändert|unveraendert|ändert sich nicht|ändern sich nicht|\bbleib(?:t|en)\b|wie bisher|"
                    r"wie vorher|wie vor der Änderung", re.IGNORECASE)


def erwartung(block):
    """Das Feld Erwartung eines Fundblocks mit seinen Folgezeilen, Leerraum einfach; leer, wenn es fehlt."""
    zeilen = block.replace("\r\n", "\n").split("\n")
    i = next((j for j, z in enumerate(zeilen) if z.startswith("- **Erwartung**:")), None)
    if i is None:
        return ""
    teile = [zeilen[i][len("- **Erwartung**:"):]]
    for z in zeilen[i + 1:]:
        if not z.startswith("  "):
            break
        teile.append(z)
    return " ".join(" ".join(teile).split())


def keine_regression(wurzel, f, test, ziel):
    """Warum der Fund f keine Regression der Kaskade ist, sonst leer (Welle S73, Kit-BL-573). Geprüft wird nur ein
    Fund mit f["vorher"] (dem Stand vor der Kaskade, von sweep), dessen Erwartung sagt, dass etwas bleibt, wie es ist
    (BLEIBT): Sein Test (Bytes, als ziel) muss dann vorher grün sein. Scheitert er vor der Kaskade an denselben Fällen,
    mit derselben Art der Meldung, je an einer Prüfung, wie an HEAD, hat die Kaskade das nicht geändert; der Test
    verlangt etwas, das vorher nicht galt. Ist er vorher grün, scheitert er vorher anders (etwa weil eine neue Funktion
    fehlt, auch als Sammelfehler) oder an etwas anderem als einer Prüfung (einem Absturz im Code: den behebt Frank),
    oder lässt sich ein Stand nicht holen, gilt der Fund wie bisher."""
    vorher = f.get("vorher")
    if not vorher or not BLEIBT.search(erwartung(f.get("block", ""))):
        return ""
    davor = bausteine.faelle_am_stand(wurzel, vorher, {ziel: test})
    if not davor or not davor["rot"] or not all(pruefung for _, pruefung in davor["rot"].values()):
        return ""
    jetzt = bausteine.faelle_am_stand(wurzel, "HEAD", {ziel: test})
    if not jetzt or jetzt["rot"] != davor["rot"]:
        return ""
    try:
        kurz = bausteine.git(wurzel, "rev-parse", "--short", vorher).strip()
    except bausteine.BausteinFehler:
        kurz = vorher[:7]
    return (f"keine Regression dieser Kaskade: Die Erwartung sagt, dass etwas bleibt, wie es ist, aber der Test "
            f"scheitert schon vor der Kaskade (Stand {kurz}) an derselben Prüfung wie jetzt "
            f"({', '.join(sorted(davor['rot']))}). Er verlangt etwas, das vorher nicht galt (Kit-BL-573).")


def ohne_fix_gruen(wurzel, hm, reproducer):
    """Ist der Test des Plans zu hm schon ohne Änderung grün (K29, Lücke aus K28)? Nur wenn die Quelle unter
    plans/frank/ liegt und reproducer unter tests/ fehlt: dann die Ausgabe des Laufs, wenn jeder Test grün ist, sonst
    None. Ohne reproducer, ohne Quelle oder mit einer Datei am Ort von reproducer: None."""
    wurzel = Path(wurzel)
    if not reproducer:
        return None
    quelle = quelle_pfad(hm, reproducer)
    if (wurzel / reproducer).exists() or not (wurzel / quelle).is_file():
        return None
    erg = _laufen(wurzel, (wurzel / quelle).read_bytes(), reproducer)
    return erg["ausgabe"] if erg["code"] == 0 else None


# Welle S93 (Kit-BL-656): Harry fand, dass eine App abstürzt, wenn man drückt, bevor sie geladen hat. Der Test dazu
# begann mit zeige(…); die Brücke wartet dort, bis geladen ist. Er verlangte dann, dass der Knopf gesperrt bleibt: rot
# vor und nach jedem richtigen Fix. Frank und Axel verloren daran über 16 Minuten.
_BEIM_LADEN = re.compile(r"\b(?:bevor|ehe|solange|während|vor(?: dem)?)\b[^.;\n]{0,60}(?:\b_?(?:ge)?lad|lädt)|"
                         r"\bnoch nicht (?:\w+ ){0,2}geladen\b|\blädt noch\b|\bnoch lädt\b", re.IGNORECASE)
_WARTET = re.compile(r"\b(?:app|zeige|neustart)\(")
SCHON_GELADEN = ("Der Fund gilt, solange die App noch lädt. app(), zeige() und neustart() warten aber, bis sie geladen "
                 "hat: Diesen Augenblick sieht der Test so nie. Halt sie darin an: with app(laedt=True) as a: (ebenso "
                 "zeige(…, laedt=True) und a.neustart(laedt=True)), tu dort, was der Fund beschreibt, und danach "
                 "a.geladen().")


def schon_geladen(test, block):
    """Ob ein Test in Flutter die App erst sieht, wenn sie geladen hat, der Fund block aber den Augenblick davor
    meint."""
    return ("flutterbruecke" in test and "laedt=True" not in test and bool(_WARTET.search(test))
            and bool(_BEIM_LADEN.search(block)))


# Welle S117 (Kit-BL-751): Ein Reproducer schachtelte 10000 Klammern ineinander, 3000 hätten den Fehler auch gezeigt. Er
# brauchte 21 Sekunden, und seitdem jeder Lauf der Tests 24 statt 3. Die meisten Tests brauchen unter einer.
LANGSAM_S = 10


def zu_langsam(erg):
    """Warum ein roter Test zu lange braucht, oder None: ein Test über LANGSAM_S Sekunden."""
    name, dauer = max((erg.get("dauer") or {}).items(), key=lambda d: d[1], default=("", 0))
    if dauer <= LANGSAM_S:
        return None
    return (f"{name} ist rot, wie er soll, braucht aber {dauer:.0f} Sekunden, und jeder Lauf der Tests wartet dann darauf. "
            "Derselbe Fall mit einem viel kleineren Wert, der den Fehler noch zeigt (etwa ein Zehntel der Länge oder "
            "Tiefe), sonst nichts anders.")


def _pruefer(wurzel, ziel, block=""):
    """Prüfung für den Testschreiber (K22): leer, wenn der Test rot ist, sonst der Grund und das Ende der Ausgabe.
    Ersetzt der Test eine Funktion aus dem Fund block (attrappen, K30) oder kommt er zu spät (schon_geladen), ist das
    der Grund, ohne Lauf. pruefen.gruen zählt die Tests, die liefen und ohne Fix grün blieben (Welle S92,
    Kit-BL-646). Ein roter Test, der zu lange braucht, geht einmal zurück (zu_langsam, Welle S117); er steht in
    pruefen.langsam und gilt, wenn kein schnellerer kommt. Nur in Flutter nicht: Dort baut jeder Test erst die App."""
    flutter = wege.stack_oder_python(wurzel) == "flutter"

    def pruefen(test):
        falsch = attrappen(test, block)
        if falsch:
            return [f"{ATTRAPPE}: {', '.join(falsch)}"]
        if schon_geladen(test, block):
            return [SCHON_GELADEN]
        erg = _laufen(wurzel, test.encode("utf-8"), ziel)
        pruefen.gruen += erg.get("code") == 0
        grund = nicht_rot(wurzel, test, erg, block)
        if grund is None and pruefen.langsam is None and not flutter and (langsam := zu_langsam(erg)):
            pruefen.langsam = test
            return [langsam]
        return [] if grund is None else [f"{grund}\n{erg['ausgabe'][-1500:]}"]
    pruefen.gruen, pruefen.langsam = 0, None
    return pruefen


def _ablage(wurzel, hm, quelle):
    """Kopie des Tests für den Menschen unter <Notizordner>/frank/; liefert den Pfad oder None."""
    ziel = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "frank" / f"{hm.lower()}-{Path(quelle).name}"
    try:
        ziel.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(wurzel) / quelle, ziel)
    except OSError:
        return None
    return ziel


def _aufraeumen(wurzel, plan, quelle, ziel, vorhanden):
    """Der Baum wie vor auftrag_anlegen: Plan und Quelle weg, ein entfernter Test des Red Teams wieder da."""
    for pfad in (plan, quelle):
        (Path(wurzel) / pfad).unlink(missing_ok=True)
    if vorhanden:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", ziel)


def _geteilte_datei(text):
    """True wenn die Datei mehrere Testfunktionen enthält und mindestens eine xfail trägt."""
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return False
    test_funktionen = [k for k in ast.walk(baum)
                       if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))
                       and k.name.startswith("test_")]
    if len(test_funktionen) <= 1:
        return False
    for knoten in ast.walk(baum):
        for d in getattr(knoten, "decorator_list", []):
            if "xfail" in ast.unparse(d):
                return True
    return False


def auftrag_anlegen(wurzel, f, aendern, lesen, test=None, schon_rot=False):
    """Plan und Test anlegen, rot prüfen, committen. (Exit-Code, Meldung); außer bei 0 bleibt der Baum, wie er war.
    Mit test ist der Text des Tests schon fertig (absturzprobe, Welle S90, Kit-BL-627), kein Modell schreibt ihn. Mit
    schon_rot ist er ein Test des Projekts (Welle S105, Kit-BL-699): Es zählt nur, dass er scheitert, nicht, wie."""
    wurzel, hm, ziel = Path(wurzel), f["hm"], f["reproducer"]
    plan, quelle = plan_pfad(hm), quelle_pfad(hm, ziel)
    vorhanden = (wurzel / ziel).is_file()
    (wurzel / plan).parent.mkdir(parents=True, exist_ok=True)
    (wurzel / plan).write_text(plan_text(f, aendern, lesen, wurzel), encoding="utf-8", newline="\n")
    try:
        if vorhanden:
            text = (wurzel / ziel).read_text(encoding="utf-8")
            eigen = Path(ziel).name.startswith(f"test_{hm.lower().replace('-', '')}_")
            if not eigen and _geteilte_datei(text):
                _aufraeumen(wurzel, plan, quelle, ziel, vorhanden)
                return EXIT_FALSCH, f"{hm}: Reproducer-Datei {ziel} enthält weitere Tests mit xfail-Marken"
            (wurzel / quelle).parent.mkdir(parents=True, exist_ok=True)
            (wurzel / quelle).write_text(ohne_xfail(text), encoding="utf-8", newline="\n")
            (wurzel / ziel).unlink()
        elif test is not None:
            (wurzel / quelle).parent.mkdir(parents=True, exist_ok=True)
            (wurzel / quelle).write_text(test, encoding="utf-8", newline="\n")
        else:
            pruefen = _pruefer(wurzel, ziel, f["block"])
            erg = abnahmetest.abnahme_lokal(wurzel, plan, 1, vorlage=testschreiber(aendern), gegenleser=GEGENLESER,
                                            pruefen=pruefen,
                                            zusatz=(app_texte(wurzel, aendern + lesen)
                                                    + code_aus_erwartung(wurzel, f, aendern + lesen)
                                                    + raise_zeilen(wurzel, f)),
                                            teile=teile_der_zusagen(f))
            if erg["code"] in (6, 7) and pruefen.langsam is not None:  # Welle S117: lieber langsam als keiner
                (wurzel / quelle).parent.mkdir(parents=True, exist_ok=True)
                (wurzel / quelle).write_text(pruefen.langsam, encoding="utf-8", newline="\n")
            elif erg["code"] != 0:
                _aufraeumen(wurzel, plan, quelle, ziel, vorhanden)
                gruende = "; ".join(erg["fehler"])
                if pruefen.gruen and f"{GRUEN} (Code 0)" not in gruende:
                    # Welle S92 (Kit-BL-646): Scheiterte erst der letzte Versuch am Gegenleser, ging verloren, dass ein
                    # Test davor lief und grün war; der Mensch sollte die Vermutung dann von Hand ausprobieren.
                    gruende += f"; davor lief ein Test, den der Gegenleser gelten ließ: {GRUEN} (Code 0)"
                return erg["code"], f"{hm}: kein Test geschrieben (Code {erg['code']}): {gruende}"
        try:
            bauauftrag.lies(wurzel, plan, 1)
        except bauauftrag.AuftragFalsch as e:
            _aufraeumen(wurzel, plan, quelle, ziel, vorhanden)
            return EXIT_FALSCH, f"{hm}: Plan nicht lesbar: {e}"
        if schon_rot:
            erg = _laufen(wurzel, (wurzel / quelle).read_bytes(), ziel)
            ist_rot, ausgabe = erg["code"] == 1 and bool(erg["gescheitert"]), erg["ausgabe"]
        else:
            ist_rot, ausgabe = rot(wurzel, quelle, ziel, f["block"])
        if not ist_rot:
            kopie = _ablage(wurzel, hm, quelle)
            _aufraeumen(wurzel, plan, quelle, ziel, vorhanden)
            return 6, (f"{hm}: der Test schlägt ohne Fix nicht fehl oder sammelt nicht, Fund nicht nachgestellt; "
                       f"Test: {kopie}\n{ausgabe[-1500:]}")
        grund = keine_regression(wurzel, f, (wurzel / quelle).read_bytes(), ziel)  # Welle S73 (Kit-BL-573)
        if grund:
            kopie = _ablage(wurzel, hm, quelle)
            _aufraeumen(wurzel, plan, quelle, ziel, vorhanden)
            return WIDERLEGT, f"{hm}: {grund} Test: {kopie}"
        bausteine.committe(wurzel, [plan, quelle] + ([ziel] if vorhanden else []),
                           f"docs(frank): {hm} Auftrag und Reproducer-Test für Frank lokal")
    except BaseException:
        _aufraeumen(wurzel, plan, quelle, ziel, vorhanden)
        raise
    return 0, ""


def _behebe(wurzel, hm):
    """Ein Fund: Auftrag (oder der vorhandene), bau, volle Suite, Dreisatz. (Exit-Code, Meldung); sonst bleibt
    der Status. Ist der Test eines vorhandenen Auftrags ohne Änderung grün (ohne_fix_gruen), Exit 6 ohne
    bau (K29). Bricht die Suite ab (Strg+C), ist der Fix zurückgenommen, wenn er oben liegt; sonst ändert sich
    nichts (HM-192), und der Abbruch geht weiter. Steht ein Fix ohne Doku, läuft vor dem Dreisatz die volle Suite;
    rot nimmt sie den Fix zurück, wenn er oben liegt (Exit 6), sonst Exit 3 (K30)."""
    wurzel = Path(wurzel)
    if bausteine.unsauber(wurzel):
        raise FrankHalt("Baum nicht sauber: erst committen oder aufräumen")
    try:
        f = fund((wurzel / BEUTEBUCH).read_text(encoding="utf-8"), hm)
        changelog = (wurzel / CHANGELOG).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise FrankFalsch(f"nicht lesbar: {e}") from None
    aendern, lesen = pruefe(f, wurzel)
    changelog_neu(changelog, "")
    if not WERKZEUG.is_file():
        raise FrankHalt(f"Werkzeug fehlt: {WERKZEUG}")
    plan = plan_pfad(hm)
    if (wurzel / plan).exists():
        plan_inhalt = (wurzel / plan).read_text(encoding="utf-8")
        preamble_ende = "Alle anderen Tests bleiben grün.\n\n"
        zaun_anfang = "\n\n" + ZAUN + "bauauftrag"
        i_anfang = plan_inhalt.find(preamble_ende)
        i_ende = plan_inhalt.find(zaun_anfang)
        if i_anfang != -1 and i_ende != -1:
            block_im_plan = plan_inhalt[i_anfang + len(preamble_ende):i_ende].strip()
            if block_im_plan != f["block"]:
                return EXIT_FALSCH, f"{hm}: Fund-Block hat sich seit dem Auftrag geändert; alter Plan in {plan}"
        if (wurzel / f["reproducer"]).is_file():
            commit = bausteine.git(wurzel, "log", "-F", "--grep", f"Werkbank-Plan: {plan}", "-1", "--format=%h").strip()
            if commit:
                try:
                    suite, ausgabe, _ = bausteine.smoke_test(wurzel)
                except BaseException:  # bricht die Suite ab (Strg+C): der Fix zurück, wenn er oben liegt (HM-192)
                    oben = bausteine.git(wurzel, "rev-parse", "HEAD").strip()
                    if oben == bausteine.git(wurzel, "rev-parse", commit).strip():
                        bausteine.git(wurzel, "reset", "-q", "--hard", "HEAD~1")
                    raise
                if suite != 0:
                    oben = bausteine.git(wurzel, "rev-parse", "HEAD").strip()
                    if oben != bausteine.git(wurzel, "rev-parse", commit).strip():
                        return EXIT_FALSCH, (f"{hm}: volle Suite nach dem Fix {commit} rot (Code {suite}); der Fix "
                                             f"liegt nicht oben, erst der Mensch\n{ausgabe[-1500:]}")
                    bausteine.git(wurzel, "reset", "-q", "--hard", "HEAD~1")
                    return 6, (f"{hm}: volle Suite nach dem Fix rot (Code {suite}), Fix zurückgenommen\n"
                               f"{ausgabe[-1500:]}")
                (wurzel / CHANGELOG).write_text(changelog_neu(changelog, changelog_zeile(f, commit)), encoding="utf-8",
                                                newline="\n")
                try:
                    status_setzen(wurzel, hm, commit)
                except FrankFalsch:
                    bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", CHANGELOG)
                    return EXIT_FALSCH, f"{hm}: Fix steht (Commit {commit}), nur der Status fehlt"
                bausteine.committe(wurzel, [CHANGELOG, BEUTEBUCH], f"docs: {hm} erledigt, CHANGELOG ({hm})")
                return 0, f"{hm} erledigt: Frank lokal, Fix {commit}"
            if f["status"] != FIX_PLAN:
                return EXIT_FALSCH, f"{hm}: Fix-Commit fehlt (kein Commit mit 'Werkbank-Plan: {plan}' im Text); Status unverändert"
        gruen = ohne_fix_gruen(wurzel, hm, f["reproducer"])
        if gruen is not None:
            return 6, (f"{hm}: Test ohne Änderung grün (ein Doppel, schon behoben, oder der Test prüft nichts); "
                       f"Auftrag in {plan}\n{gruen[-1500:]}")
    else:
        try:
            code, meldung = auftrag_anlegen(wurzel, f, aendern, lesen)
        except bauauftrag.AuftragFalsch as e:
            raise FrankFalsch(f"{hm}: {e}") from None
        if code != 0:
            return code, meldung
    vorher = bausteine.git(wurzel, "rev-parse", "HEAD").strip()
    code = bau.baue_stufe(plan, 1, wurzel=wurzel)
    if code != 0:
        return code, f"{hm}: nicht behoben (bau Exit {code}); der Auftrag bleibt in {plan}"
    try:
        # Welle S98 (Kit-BL-697): der Bau fuhr sie gerade für diesen Stand, dann nicht noch einmal
        suite, ausgabe, _ = (0, "", 0) if bau.gemerkt(wurzel) else bausteine.smoke_test(wurzel)
    except BaseException:  # K30: bricht die Suite ab (Strg+C), ist der Fix zurückgenommen
        bausteine.git(wurzel, "reset", "-q", "--hard", vorher)
        raise
    if suite != 0:
        bausteine.git(wurzel, "reset", "-q", "--hard", vorher)
        return 6, f"{hm}: volle Suite nach dem Fix rot (Code {suite}), Fix zurückgenommen\n{ausgabe[-1500:]}"
    commit = bausteine.git(wurzel, "rev-parse", "--short=7", "HEAD").strip()
    (wurzel / CHANGELOG).write_text(changelog_neu(changelog, changelog_zeile(f, commit)), encoding="utf-8",
                                    newline="\n")
    try:
        status_setzen(wurzel, hm, commit)
    except FrankFalsch:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", CHANGELOG)
        raise
    bausteine.committe(wurzel, [CHANGELOG, BEUTEBUCH], f"docs: {hm} erledigt, CHANGELOG ({hm})")
    return 0, f"{hm} erledigt: Frank lokal, Fix {commit}"


def _status(wurzel, hm, wert):
    """Status setzen über das Werkzeug des Kits (K24); scheitert es: FrankFalsch."""
    r = subprocess.run([sys.executable, str(WERKZEUG), "--pfad", str(Path(wurzel) / BEUTEBUCH), "set", hm, wert],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise FrankFalsch(f"Status von {hm} nicht gesetzt: {(r.stderr or r.stdout).strip()}")


def behebe(wurzel, hm):
    """Ein Fund (K24): wie _behebe; endet er mit Exit 6 oder 7 (K25: zu lang, auch in Teilen), geht er an Axel, nach
    einem Fix-Plan an den Menschen. Franks Meldung steht dann unter <Notizordner>/axel/<hm>.md, der neue Status im
    Beutebuch (eigener Commit)."""
    code, meldung = _behebe(wurzel, hm)
    if code not in (6, bau.EXIT_ZU_LANG):
        return code, meldung
    wurzel = Path(wurzel)
    f = fund((wurzel / BEUTEBUCH).read_text(encoding="utf-8"), hm)
    neu = AN_MENSCH if f["status"] == FIX_PLAN else AN_AXEL
    notiz = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "axel" / f"{hm.lower()}.md"
    notiz.parent.mkdir(parents=True, exist_ok=True)
    notiz.write_text(f"# Frank lokal: {hm}, Exit {code}\n\n{meldung}\n", encoding="utf-8", newline="\n")
    _status(wurzel, hm, neu)
    try:
        bausteine.committe(wurzel, [BEUTEBUCH], f"docs(beute): {hm} {neu} (Frank lokal Exit {code})")
    except BaseException:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", BEUTEBUCH)
        raise
    return code, f"{meldung}\n{hm}: Status {neu}"


HALT = (1, 2, 4, 130)


def frank(wurzel, hm=None):
    """Ein Fund oder alle offenen nacheinander (K23): scheitert einer, geht es mit dem nächsten weiter, am Ende
    nennt die Meldung alle offenen. Halt nur bei einem Fehler, der jeden Fund trifft: FrankHalt, Exit 1, 2, 4, 130."""
    wurzel = Path(wurzel)
    if hm is not None:
        return behebe(wurzel, hm.strip().upper())
    try:
        liste = offene((wurzel / BEUTEBUCH).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as e:
        raise FrankFalsch(f"{BEUTEBUCH} nicht lesbar: {e}") from None
    if not liste:
        return 0, f"nichts zu tun: kein Fund mit Status {OFFEN}"
    meldungen, offen, ergebnis = [], [], 0
    for i, nummer in enumerate(liste):
        halt = False
        try:
            code, meldung = behebe(wurzel, nummer)
        except FrankHalt as e:
            code, meldung, halt = EXIT_FALSCH, str(e), True
        except FrankFalsch as e:
            code, meldung = EXIT_FALSCH, str(e)
        meldungen.append(meldung)
        if code != 0:
            offen.append(nummer)
            if code == bau.EXIT_ZU_LANG:
                ergebnis = bau.EXIT_ZU_LANG
            elif ergebnis == 0:
                ergebnis = code
            if halt or code in HALT:
                offen.extend(liste[i + 1:])
                break
    if offen:
        meldungen.append(f"offen: {', '.join(offen)}")
    return ergebnis, "\n".join(meldungen)
