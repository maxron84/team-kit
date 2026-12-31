#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug, von beiden Installern aufgerufen)
"""kit_stand.py — die Pruefsummenliste der Kit-Dateien eines Projekts
(Kit-BL-270).

DIE LAGE
    Ein `--update` ersetzt jede Kit-Datei im Projekt durch die Fassung des
    Kits. Im Feld hat es so drei bewusst gesetzte Stellen ueberschrieben —
    einen ueber Fund, Fix und Reproducer eingebauten Waechter in der
    Bibliothek, den ausgefuellten Commit-Entscheid im Architekten-Briefing und
    eine Projektausnahme im Briefing der bauenden Rolle —, und wenige Stunden
    spaeter dieselben drei ein zweites Mal. Gemeldet wurde nichts. Fuer die
    Briefings KONNTE die alte Pruefung nichts melden: Sie verglich mit der
    Kit-Fassung, und eine gerenderte Datei weicht davon IMMER ab.

DER WEG
    Das Update merkt sich, was es selbst geschrieben hat: je Datei eine
    Pruefsumme in `team/.kit-stand`, NACH dem Rendern. Weicht eine Datei beim
    naechsten Update davon ab, hat sie seither jemand geaendert — dann wird
    sie gesichert und namentlich gemeldet, bevor sie ersetzt wird. Eine
    Kit-Aenderung allein meldet nichts mehr; das war das Rauschen, gegen das
    die alte Pruefung die Briefings ausnehmen musste (BL-175).

    Verglichen wird ohne BOM und mit LF: Ein Checkout mit `core.autocrlf` ist
    keine Aenderung im Projekt.

NUTZUNG (aus den Installern, nicht von Hand)
    kit_stand.py pruefen  --ziel Z --kit K     Pfade, die von der Liste
                                                abweichen, je Zeile. Exit 3,
                                                wenn es noch keine Liste gibt.
    kit_stand.py sichern  --ziel Z --stempel S PFAD...
    kit_stand.py sichern  --ziel Z --kit K --stempel S --alle
                                                nach backups/update-S/
    kit_stand.py schreiben --ziel Z --kit K     die Liste neu, ueber alles,
                                                was das Kit im Projekt hat
    kit_stand.py vorher --ziel Z                den Arbeitsbaum festhalten,
                                                BEVOR der Installer schreibt
    kit_stand.py commit-vorschlag --ziel Z --nachricht N
                                                die Commit-Zeilen nur ueber
                                                die eigenen Pfade (Kit-BL-318)

DER RUECKKANAL ALS PFLICHT (Skizze H, Welle S6)
    Bis S6 sah eine Abweichung erst das naechste Update. Jetzt prueft das
    Projekt laufend, ohne das Kit daneben — gegen die Liste selbst:

    kit_stand.py abweichend --ziel Z            je Kit-Datei, die von der
                                                Liste abweicht, eine Zeile
                                                "geaendert  <pfad>" oder
                                                "fehlt  <pfad>". Exit 3 ohne
                                                Liste, sonst 0.

    kit_stand.py tests-zu --ziel Z --test-ordner T PFAD...
                                                je ersetzter .py-Datei die
                                                Tests des Projekts, die ihren
                                                Modulnamen nennen: "PFAD:
                                                test, test" (Kit-BL-378)

    kit_stand.py unveraendert --ziel Z PFAD...  von den Pfaden die, die in der
                                                Liste stehen und gleich ihrer
                                                Pruefsumme sind, je Zeile. Exit
                                                3 ohne Liste (Kit-BL-526: nur
                                                sie entfernt ein Update, das
                                                eine Bahn abwaehlt)

    kit_stand.py weggefallen --ziel Z --kit K   Dateien aus der Liste, die das
                                                Kit nicht mehr hat und die noch
                                                daliegen, je Zeile. Das Update
                                                nennt sie nur (Kit-BL-700)
    --test-ordner T bei pruefen, sichern, schreiben und weggefallen: wo die
    Bruecke zu Node, PHP, Flutter oder PowerShell liegt (Vorgabe tests/)
    schreiben --ergaenzen                       nur dazu, was in der Liste
                                                fehlt (ein zweiter Lauf der
                                                Einrichtung ueberspringt, was
                                                daliegt)

    Startpruefung und team-status nennen sie mit dem Weg ueber kit-melden,
    ohne anzuhalten; der Closeout verlangt im Abschluss-Doc die Zeile
    "Kit-Meldungen dieser Kaskade:" (gemeldet, abgelegt oder keine) —
    Entscheid des Owners vor S6: "Warnen, Closeout-Pflicht (Recommended)".
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

# BL-133: Die Ausgabe ist UTF-8 — unabhaengig von der Locale des Wirts. Unter
# einem deutschen Windows schriebe Python sonst cp1252, und jeder Aufrufer im
# Kit liest UTF-8.
for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

LISTE = os.path.join("team", ".kit-stand")


# Die Hooks fuer Cline (Welle S26) legt der Installer unter drei Namen ab, fuer Windows mit der Endung .ps1 (Welle S114);
# eine Datei dieses Namens, die nicht vom Kit ist, bleibt unangetastet und gehoert nicht in die Liste.
HOOKS = ("TaskStart", "TaskResume", "UserPromptSubmit", "TaskStart.ps1", "TaskResume.ps1", "UserPromptSubmit.ps1")
HOOK_MARKE = "Kit-BL-446"


def _vom_kit(pfad):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as fh:
            return HOOK_MARKE in fh.read()
    except OSError:
        return False


def kit_dateien(kit, ziel, test_ordner=None):
    """Die Pfade (relativ, mit `/`), die das Kit in ein Projekt legt und die
    dort liegen. Dieselbe Paarung wie in den Installern — die Konfigurationen
    sind Projektdaten und fehlen deshalb. Seit Welle S99 (Kit-BL-700) auch
    die Proben, das Plugin, die Hooks und die Bruecken unter dem Testordner:
    Bis dahin ersetzte ein Update dort eine Aenderung, ohne sie zu nennen."""
    paare = []
    for ordner, muster in (("bash/entry", "*.sh"), ("pwsh/entry", "*.ps1"),
                           ("pwsh/entry", "*.cmd")):
        for f in glob.glob(os.path.join(kit, ordner, muster)):
            name = os.path.basename(f)
            if name not in ("team.config.sh", "team.config.ps1"):
                paare.append(name)
    for f in ("bash/lib.sh", "bash/redteam.sh", "pwsh/lib.psm1",
              "pwsh/redteam.ps1"):
        if os.path.isfile(os.path.join(kit, f)):
            paare.append("team/" + os.path.basename(f))
    for ordner, muster, ziel_ordner in (
            ("geteilt/tools", "*.py", "team/tools"),
            ("geteilt/prompts", "*.md", "team/prompts"),
            ("geteilt/tests", "test_*.py", "team/tests"),
            # Welle S5a: die Werkbank des local kit, nur wo sie liegt (--lokal).
            ("geteilt/werkbank", "*.py", "team/werkbank"),
            ("geteilt/werkbank/tests", "*.py", "team/werkbank/tests"),
            ("geteilt/werkbank/tests/daten", "*", "team/werkbank/tests/daten"),
            # Welle S5d: der Messstand samt Sieb und Stichprobe aus K5.
            ("geteilt/werkbank/messstand", "*.py", "team/werkbank/messstand"),
            ("geteilt/werkbank/messstand", "*.md", "team/werkbank/messstand"),
            ("geteilt/werkbank/messstand/ergebnisse", "*.json", "team/werkbank/messstand/ergebnisse"),
            ("geteilt/werkbank/pytest_plugin", "*.py", "team/werkbank/pytest_plugin"),
            ("geteilt/werkbank/js", "*", "team/werkbank/js"),
            ("geteilt/werkbank/php", "*", "team/werkbank/php"),
            ("geteilt/werkbank/flutter", "*", "team/werkbank/flutter"),
            ("geteilt/werkbank/pwsh", "*", "team/werkbank/pwsh")):
        for f in glob.glob(os.path.join(kit, ordner, muster)):
            if os.path.isfile(f):
                paare.append(f"{ziel_ordner}/{os.path.basename(f)}")
    # Die Bruecken legt der Installer unter den Testordner, jede nur in einem Projekt ihrer Sprache.
    tests = (test_ordner or "tests").strip().replace("\\", "/").rstrip("/") or "tests"
    for muster in ("js/jsbruecke.*", "js/browserblick.*", "php/phpbruecke.*", "flutter/flutterbruecke*",
                   "pwsh/pwshbruecke.*"):
        for f in glob.glob(os.path.join(kit, "geteilt", "werkbank", *muster.split("/"))):
            paare.append(f"{tests}/{os.path.basename(f)}")
    paare += [f".clinerules/hooks/{name}" for name in HOOKS
              if _vom_kit(os.path.join(ziel, ".clinerules", "hooks", name))]
    # Welle S74: die Proben je Sprache, proben/<sprache>/ und darunter loesungen/
    proben = os.path.join(kit, "geteilt", "werkbank", "proben")
    for f in glob.glob(os.path.join(proben, "*", "*.md")) + glob.glob(os.path.join(proben, "*", "loesungen", "*")):
        if os.path.isfile(f):
            paare.append("team/werkbank/proben/" + os.path.relpath(f, proben).replace(os.sep, "/"))
    # Welle S9a (Kit-BL-397): das Wissen je Sprache, je Ordner wissen/<sprache>/.
    for f in glob.glob(os.path.join(kit, "geteilt", "werkbank", "wissen", "*", "*.md")):
        if os.path.isfile(f):
            sprache = os.path.basename(os.path.dirname(f))
            paare.append(f"team/werkbank/wissen/{sprache}/{os.path.basename(f)}")
    paare += ["team/tests/conftest.py", "TEAM.md"]
    return sorted(p for p in set(paare)
                  if os.path.isfile(os.path.join(ziel, p)))


def pruefsumme(pfad):
    with open(pfad, "rb") as fh:
        roh = fh.read()
    if roh.startswith(b"\xef\xbb\xbf"):
        roh = roh[3:]
    return hashlib.sha256(roh.replace(b"\r\n", b"\n")).hexdigest()


def liste_lesen(ziel):
    pfad = os.path.join(ziel, LISTE)
    if not os.path.isfile(pfad):
        return None
    stand = {}
    with open(pfad, encoding="utf-8") as fh:
        for zeile in fh:
            teile = zeile.rstrip("\r\n").split("  ", 1)
            if len(teile) == 2 and len(teile[0]) == 64:
                stand[teile[1]] = teile[0]
    return stand


def abweichungen(ziel):
    """Die Kit-Dateien des Projekts, die von `team/.kit-stand` abweichen, als
    Liste (Pfad, "geaendert" oder "fehlt") in der Folge der Liste; None, wenn
    es keine Liste gibt (Welle S6). Braucht das Kit nicht."""
    stand = liste_lesen(ziel)
    if stand is None:
        return None
    ergebnis = []
    for rel, summe in stand.items():
        pfad = os.path.join(ziel, rel)
        if not os.path.isfile(pfad):
            ergebnis.append((rel, "fehlt"))
        elif pruefsumme(pfad) != summe:
            ergebnis.append((rel, "geaendert"))
    return ergebnis


def unveraendert(ziel, pfade):
    """Kit-BL-526 (Welle S55): von pfade die, die in `team/.kit-stand` stehen und deren Datei noch genau die
    Pruefsumme dort hat, in der Folge von pfade; None ohne Liste. Nur so eine Datei entfernt ein Update, das eine
    Bahn abwaehlt: Sie liegt unveraendert aus dem Kit da und kommt mit `--beide-bahnen` genau so zurueck. Eine
    geaenderte oder unbekannte Datei bleibt (Lehre BL-12)."""
    stand = liste_lesen(ziel)
    if stand is None:
        return None
    return [rel for rel in pfade
            if rel in stand and os.path.isfile(os.path.join(ziel, rel))
            and pruefsumme(os.path.join(ziel, rel)) == stand[rel]]


def weggefallen(ziel, kit, test_ordner=None):
    """Kit-BL-700 (Welle S99): Dateien aus `team/.kit-stand`, die das Kit nicht mehr hat und die noch daliegen. Sie
    bleiben liegen und in der Liste, und jedes Update nennt sie: Ein alter Test liefe sonst gegen den neuen Code, und
    niemand wuesste mehr, woher er kommt."""
    da = set(kit_dateien(kit, ziel, test_ordner))
    return [rel for rel in liste_lesen(ziel) or {} if rel not in da and os.path.isfile(os.path.join(ziel, rel))]


# Die Pflichtzeile des Abschluss-Docs (Welle S6): "Kit-Meldungen dieser
# Kaskade:" mit einem Wert — gemeldet (Datei), abgelegt (Datei) oder keine.
# Fett gesetzt oder nicht, am Zeilenanfang; ein leerer Wert zaehlt nicht.
ZEILE = "Kit-Meldungen dieser Kaskade"


def zeile_wert(text):
    """Der Wert der Pflichtzeile im Text eines Abschluss-Docs, sonst None."""
    import re
    for zeile in (text or "").replace("\r\n", "\n").split("\n"):
        m = re.match(r"^\s*(?:[-*]\s+)?\**" + re.escape(ZEILE) + r":?\**:?\s*(.*?)\s*$", zeile)
        if m and m.group(1).strip("* "):
            return m.group(1).strip("* ")
    return None


def tests_zu(ziel, test_ordner, pfade):
    """Kit-BL-378 (mit Welle S6): Ersetzt ein Update eine im Projekt
    geaenderte Kit-Datei, kann ein Test des Projekts an der alten Fassung
    haengen — im Feld rief einer `umgebung(befehl, wurzel=…)` aus
    smoke_warten.py, und erst die naechste volle Suite war rot. Je .py-Datei
    aus `pfade`: die Testdateien unter `test_ordner`, die ihren Modulnamen
    als Wort nennen, als Liste (Pfad, [Testdateien]). Entscheid des Owners
    vor S6: „Betroffene Tests nennen (Recommended)“ — keine Suite beim
    Update."""
    import re
    ordner = os.path.join(ziel, (test_ordner or "tests").strip().rstrip("/\\") or "tests")
    if not os.path.isdir(ordner):
        return []
    texte = []
    for f in sorted(glob.glob(os.path.join(ordner, "**", "*.py"), recursive=True)):
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                texte.append((os.path.relpath(f, ziel).replace(os.sep, "/"), fh.read()))
        except OSError:
            continue
    ergebnis = []
    for rel in pfade:
        if not rel.endswith(".py"):
            continue
        modul = os.path.splitext(os.path.basename(rel))[0]
        muster = re.compile(r"(?<!\w)" + re.escape(modul) + r"(?!\w)")
        # Eine Brücke unter tests/ nennt sich selbst (Kit-BL-743): Das ist kein Test, der an ihr haengt.
        treffer = [name for name, text in texte if name != rel and muster.search(text)]
        if treffer:
            ergebnis.append((rel, treffer))
    return ergebnis


def pruefen(ziel, kit, test_ordner=None):
    stand = liste_lesen(ziel)
    if stand is None:
        return 3
    for rel in kit_dateien(kit, ziel, test_ordner):
        if rel in stand and pruefsumme(os.path.join(ziel, rel)) != stand[rel]:
            print(rel)
    return 0


def sichern(ziel, stempel, pfade):
    wurzel = os.path.join(ziel, "backups", f"update-{stempel}")
    for rel in pfade:
        quelle = os.path.join(ziel, rel)
        if not os.path.isfile(quelle):
            continue
        ziel_pfad = os.path.join(wurzel, rel)
        os.makedirs(os.path.dirname(ziel_pfad), exist_ok=True)
        shutil.copy2(quelle, ziel_pfad)
    print(os.path.join("backups", f"update-{stempel}"))
    return 0


def schreiben(ziel, kit, test_ordner=None, ergaenzen=False):
    """Die Liste neu; was das Kit nicht mehr hat, bleibt mit seiner alten Pruefsumme stehen. Mit ergaenzen (Kit-BL-700)
    bleibt alles, was darin steht: Ein zweiter Lauf der Einrichtung ueberspringt jede Datei, die daliegt, und eine im
    Projekt geaenderte gaelte sonst als die des Kits."""
    alt, weg = liste_lesen(ziel) or {}, weggefallen(ziel, kit, test_ordner)
    bleibt = {rel for rel in alt if ergaenzen or rel in weg}
    zeilen = [f"{alt[rel] if rel in bleibt else pruefsumme(os.path.join(ziel, rel))}  {rel}\n"
              for rel in sorted({*kit_dateien(kit, ziel, test_ordner), *weg})]
    pfad = os.path.join(ziel, LISTE)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# Kit-BL-270: Pruefsummen der Kit-Dateien, wie das letzte "
                 "Update sie schrieb. Nicht von Hand pflegen.\n")
        fh.writelines(zeilen)
    return 0


# --- Kit-BL-318: Der Commit nach dem Installer nimmt nur, was er geschrieben hat
#
# Die Commit-Zeile am Ende von Update und Einrichtung lautete `add -A`. Im Feld
# lag eine Szenarioaenderung des Menschen uncommittet im Produktivcode; er
# uebernahm die Zeile woertlich, und die halbe Produktaenderung landete im
# Commit "chore: T.E.A.M. aktualisiert" — einem Commit, den jeder, der die
# Geschichte nach Produktaenderungen durchsieht, ueberspringt.
#
# Welche Pfade dem Installer gehoeren, misst er jetzt, statt sie zu raten:
# `vorher` haelt den Arbeitsbaum fest, BEVOR er etwas schreibt (Pfad und
# Fingerabdruck jeder Aenderung); `commit-vorschlag` vergleicht danach. Was neu
# geaendert ist oder sich seither veraendert hat, gehoert in den Commit; was
# vorher schon genau so dalag, nicht. Die Pfadliste liegt im Git-Verzeichnis
# (nicht im Arbeitsbaum, wo sie selbst eine Aenderung waere), NUL-getrennt und
# woertlich (`:(literal)`), damit kein Name mit Leerzeichen oder `*` stoert.
# `git commit --pathspec-from-file` nimmt nur diese Pfade — auch dann, wenn
# vorher schon anderes gestaged war.
VORHER = "team-arbeitsbaum-vorher.json"
PFADE = "team-commit-pfade"

# BL-437 (Skizze H, Welle S21): Ein Cache von Python gehoert nie in Git. Im
# Feld lag vor einem Update `tests/__pycache__/` im Baum, und der Vorschlag
# nannte jede Datei darin unter "Getrennt committen". Das Muster ist der Teil
# von TEAM_GUARD_LAUFZEIT (bash/lib.sh, pwsh/lib.psm1, BL-432), den das
# gitignore-Fragment mit Absicht nicht abdeckt: Es nimmt nur
# team/**/__pycache__/ aus Git, ohne Eintraege fuer den Stack des Projekts.
# Solche Pfade stehen in keiner Liste und nie im Commit; eine Zeile nennt sie.
CACHE = re.compile(r"^([^/]+/)*__pycache__/")


def _git(ziel, *args):
    return subprocess.run(["git", "-C", ziel, *args], capture_output=True)


def _git_datei(ziel, name):
    r = _git(ziel, "rev-parse", "--git-path", name)
    if r.returncode != 0:
        return None
    pfad = r.stdout.decode("utf-8", "surrogateescape").strip()
    return os.path.abspath(pfad if os.path.isabs(pfad)
                           else os.path.join(ziel, pfad))


def _fingerabdruck(pfad):
    if os.path.isdir(pfad):
        return "ordner"
    try:
        with open(pfad, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return "fehlt"


def _geaendert(ziel):
    """{pfad: fingerabdruck} fuer alles, was `git status` meldet — auch
    ungetrackte Dateien einzeln. None, wenn ziel kein Git-Arbeitsbaum ist."""
    r = _git(ziel, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    if r.returncode != 0:
        return None
    eintraege = r.stdout.split(b"\0")
    ergebnis = {}
    i = 0
    while i < len(eintraege):
        e = eintraege[i]
        i += 1
        if len(e) < 4:
            continue
        status = e[:2].decode("ascii", "replace")
        pfad = e[3:].decode("utf-8", "surrogateescape")
        if "R" in status or "C" in status:
            i += 1          # -z: der Herkunftspfad folgt als eigener Eintrag
        ergebnis[pfad] = _fingerabdruck(os.path.join(ziel, pfad))
    return ergebnis


def vorher(ziel):
    stand = _geaendert(ziel)
    datei = _git_datei(ziel, VORHER) if stand is not None else None
    if datei is None:
        return 0            # kein Git-Arbeitsbaum: nichts festzuhalten
    with open(datei, "w", encoding="utf-8", errors="surrogateescape") as fh:
        json.dump(stand, fh, ensure_ascii=False)
    return 0


def _auflisten(pfade, hoechstens=20):
    for p in pfade[:hoechstens]:
        print(f"      {p}")
    if len(pfade) > hoechstens:
        print(f"      … und {len(pfade) - hoechstens} weitere (git status)")


def commit_vorschlag(ziel, nachricht):
    nachher = _geaendert(ziel)
    if nachher is None:
        print(f'    git -C "{ziel}" add -A; git -C "{ziel}" commit -m "{nachricht}"')
        print("    (Kein Git-Arbeitsbaum erkannt — vorher `git status` ansehen.)")
        return 0
    cache = sorted(p for p in nachher if CACHE.match(p))
    nachher = {p: f for p, f in nachher.items() if not CACHE.match(p)}
    stand_datei = _git_datei(ziel, VORHER)
    stand = None
    if stand_datei and os.path.isfile(stand_datei):
        try:
            with open(stand_datei, encoding="utf-8",
                      errors="surrogateescape") as fh:
                stand = json.load(fh)
        except (OSError, ValueError):
            stand = None
    if stand is None:
        eigene, fremde, gemischt = sorted(nachher), [], []
    else:
        eigene = sorted(p for p, f in nachher.items() if stand.get(p) != f)
        fremde = sorted(p for p, f in nachher.items() if stand.get(p) == f)
        gemischt = sorted(p for p in eigene if p in stand)
    if not eigene:
        print("    Nichts zu committen — der Installer hat im Arbeitsbaum nichts "
              "geändert.")
    else:
        liste = _git_datei(ziel, PFADE)
        with open(liste, "wb") as fh:
            fh.write(b"\0".join((":(literal)" + p).encode(
                "utf-8", "surrogateescape") for p in eigene))
        spec = f'--pathspec-file-nul --pathspec-from-file="{liste}"'
        print(f'    git -C "{ziel}" add {spec}')
        print(f'    git -C "{ziel}" commit -m "{nachricht}" {spec}')
        anzahl = (f"{len(eigene)} Pfad" if len(eigene) == 1
                  else f"{len(eigene)} Pfade")
        print(f"    ({anzahl} — genau, was der Installer geändert hat; "
              f"Kit-BL-318)")
    if stand is None:
        print("    ACHTUNG: Kein Vorher-Stand — die Liste enthält ALLES, was "
              "gerade geändert ist. Vorher `git status` ansehen.")
    if fremde:
        print(f"    Nicht im Commit — lag schon vorher geändert im Arbeitsbaum "
              f"und gehört nicht zum Installer. Getrennt committen:")
        _auflisten(fremde)
    if gemischt:
        print("    Im Commit, aber schon VORHER geändert — prüfe, ob deine "
              "eigene Änderung daran mit hinein soll:")
        _auflisten(gemischt)
    if cache:
        anzahl = "1 Datei" if len(cache) == 1 else f"{len(cache)} Dateien"
        print(f"    Nie committen: {anzahl} unter __pycache__/, ein Cache von "
              f"Python, gehört nicht in Git (Kit-BL-437).")
    return 0


# BL-329: die drei Schreibweisen der Hilfe wie bei kosten.py und den
# Entrypoints (BL-223) — an jeder Stelle, als exakter Token. Dann der
# Dateikopf, Exit 0, und sonst nichts: Hinter einem schreibenden Verb
# wird nichts geschrieben.
HILFE_SCHALTER = ("--hilfe", "--help", "-h")


def main(argv):
    # Die Pfadliste liest die bash-Bahn per Befehlsersetzung. Unter Windows
    # schreibt Pythons Textmodus "\r\n"; das \r blieb am Pfad haengen, und
    # gesichert wurde nur die LETZTE Datei — beim Bauen an zwei geaenderten
    # Dateien gefunden.
    try:
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    except (AttributeError, ValueError, OSError):
        pass
    if any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    verben = ("pruefen", "sichern", "schreiben", "vorher", "commit-vorschlag", "abweichend",
              "tests-zu", "unveraendert", "weggefallen")
    if not argv or argv[0] not in verben:
        was = f"unbekanntes Verb '{argv[0]}'" if argv else "Verb fehlt"
        print(f"kit_stand.py: {was} — erlaubt: {', '.join(verben)}. "
              f"Hilfe: kit_stand.py --hilfe", file=sys.stderr)
        return 2
    verb, rest = argv[0], argv[1:]
    werte = {"--ziel": None, "--kit": None, "--stempel": None,
             "--nachricht": None, "--test-ordner": None}
    alle = ergaenzen = False
    pfade = []
    i = 0
    while i < len(rest):
        if rest[i] in werte and i + 1 < len(rest):
            werte[rest[i]] = rest[i + 1]
            i += 2
        elif rest[i] == "--alle":
            alle = True
            i += 1
        elif rest[i] == "--ergaenzen":
            ergaenzen = True
            i += 1
        else:
            pfade.append(rest[i])
            i += 1
    ziel, kit, stempel = werte["--ziel"], werte["--kit"], werte["--stempel"]
    if verb == "vorher":
        return vorher(ziel) if ziel else 2
    if verb == "tests-zu":
        if not ziel:
            print("Fehler: tests-zu braucht --ziel", file=sys.stderr)
            return 2
        for rel, treffer in tests_zu(ziel, werte["--test-ordner"], pfade):
            print(f"{rel}: {', '.join(treffer)}")
        return 0
    if verb == "unveraendert":  # Kit-BL-526 (Welle S55)
        if not ziel:
            print("Fehler: unveraendert braucht --ziel", file=sys.stderr)
            return 2
        liste = unveraendert(ziel, pfade)
        if liste is None:
            return 3
        for rel in liste:
            print(rel)
        return 0
    if verb == "abweichend":
        if not ziel:
            print("Fehler: abweichend braucht --ziel", file=sys.stderr)
            return 2
        liste = abweichungen(ziel)
        if liste is None:
            return 3
        for rel, art in liste:
            print(f"{art}  {rel}")
        return 0
    if verb == "commit-vorschlag":
        if not ziel or not werte["--nachricht"]:
            print("Fehler: commit-vorschlag braucht --ziel und --nachricht",
                  file=sys.stderr)
            return 2
        return commit_vorschlag(ziel, werte["--nachricht"])
    if not ziel or (verb != "sichern" and not kit):
        print(f"Fehler: {verb} braucht --ziel und --kit", file=sys.stderr)
        return 2
    tests = werte["--test-ordner"]
    if verb == "pruefen":
        return pruefen(ziel, kit, tests)
    if verb == "schreiben":
        return schreiben(ziel, kit, tests, ergaenzen)
    if verb == "weggefallen":
        for rel in weggefallen(ziel, kit, tests):
            print(rel)
        return 0
    if not stempel or (alle and not kit):
        print("Fehler: sichern braucht --stempel (und mit --alle --kit)",
              file=sys.stderr)
        return 2
    return sichern(ziel, stempel, kit_dateien(kit, ziel, tests) if alle else pfade)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
