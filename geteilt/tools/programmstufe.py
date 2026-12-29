#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug, von beiden Bahnen gerufen)
"""programmstufe.py — baut eine Stufe mit einem konfigurierten Programm statt
der Agenten-CLI und prueft die Quittung am Diff (Kit-BL-352, Kit-BL-354
Ebene 1, Kit-BL-247 Punkt 4); ebenso fuer die Pruefrollen Harry, Marv, Frank
und Axel (Verb `rolle`, Welle S2, Kit-BL-354) und fuer den Architekten
(Verb `architekt`, Welle S4).

DIE LAGE
    Ein lokales Modell baut nicht ueber die Agenten-CLI, sondern ueber ein
    eigenes Programm — in `Feld H` die Werkbank (`werkbank.py bau <plan>
    <stufe>`). Der Loop rief je Stufe immer die CLI; eine lokal gebaute Stufe
    quittierte ein Mensch von Hand, `.ralph-state` eingeschlossen, und sie
    hinterliess kein Log. Im Ledger fehlte deshalb die Bauzeile von neunzehn
    Kaskaden (das Muster aus Kit-BL-4).

DER VERTRAG (Skizze H, entschieden 2026-12-03 und 2026-12-06)
    Steht `TEAM_WEG_RALPH` auf `lokal` oder `openrouter`, ruft der Loop je
    Stufe dieses Werkzeug statt der CLI. Exit 0 des Programms und mindestens ein neuer Commit sind
    die Quittung; ein Promise gibt es nicht. Jeder andere Ausgang haelt den
    Loop an (Exit 47), ohne Rueckfall auf die CLI und ohne Rollback. Die
    Abnahmetests schreibt der Architekt vorher; geprueft wird am Diff, dass
    das Programm sie nicht veraendert hat.

VORAB, OHNE AUFRUF (Exit 2)
    1. Der Befehl traegt `{plan}` und `{stufe}`.
    2. Unter `<planstamm>/stufe-<N>/` liegt im HEAD mindestens eine
       Abnahmequelle. Der Planstamm ist der Pfad der Plandatei ohne `.md`;
       die Quelle `<planstamm>/stufe-<N>/<ziel>` gehoert ins Repo unter
       `<ziel>`.
    3. Der Baum ist sauber bis auf Laufzeitartefakte (`TEAM_GUARD_LAUFZEIT`
       und `TEAM_GUARD_IGNORIERT` aus der Umgebung, sonst nur die
       Log-Ordner). Die Werkbank setzt ihren Baum nach einem Fehlschlag mit
       `reset --hard` zurueck — fremde Arbeit darin waere verloren.

DER LAUF
    Erst der Stub nach LOG (`team_versuch: "abgebrochen"`, wie beim
    CLI-Aufruf, Kit-BL-326): Endet der Lauf vorher, findet der Wiederanlauf
    ihn. Dann der Befehl in der Shell, in einer eigenen Prozessgruppe, mit
    Frist. Seine Ausgabe geht in die Nebendatei `<LOG ohne .json>.ausgabe`
    (nie `.json`: die Kostenwerkzeuge lesen jedes `*.json` der Log-Ordner)
    und laufend auf die Konsole. Gemessen wird die Wanduhrzeit. Ein Abbruch
    (Strg+C, Signal) reicht das Signal an das Programm weiter und laesst den
    Stub stehen.

DIE QUITTUNG (alle Bedingungen, sonst Exit 47)
    Exit 0; HEAD ist weitergerueckt, auf dem Stand vor der Stufe; der Baum ist
    sauber; keiner der neuen Commits aendert etwas unter
    `<planstamm>/stufe-<N>/`; jede Quelle steht im HEAD byte-gleich unter
    ihrem Ziel.

    Ist die Stufe schon gebaut, holt der Lauf nur die Quittung nach
    (Kit-BL-744): Strg+C traf den vorigen zwischen dem Commit des Programms
    und der Quittung. Erkannt wird sie am Trailer `*-Plan: <plan>, Stufe <n>`.

DAS ERGEBNIS
    Nach LOG, im Format eines CLI-Ergebnisses, damit die Leser in kosten.py es
    nehmen: `type: result`, `subtype`, `total_cost_usd`, `duration_ms`,
    `num_turns: 0`, `result` (die letzten Zeilen des Programms), dazu
    `team_weg` und `team_programm` (Befehl, Exit, Commits, Abnahmeziele,
    Grund). Traegt ein neuer Commit die Trailer `*-Modell:` und `*-Token:
    prompt P, ausgabe A[, denken D]`, stehen die Token als `modelUsage`
    darin; das Denken zaehlt in der Ausgabe schon mit
    (`completion_tokens`). `team_weg` ist der bestellte Weg (`--weg`, Welle
    S3): `lokal` mit 0 USD, oder `openrouter` mit dem Betrag des Trailers
    `*-USD:` in `total_cost_usd` (die Werkbank schreibt ihn nur ueber
    OpenRouter). Ein Fehlschlag hinterlaesst keinen Commit und damit keinen
    Betrag — die Kosten eines gescheiterten Laufs ueber OpenRouter stehen nur
    im Bericht des Programms. Logs aus S1 und S2 tragen fuer denselben Weg
    noch `entfernt`.

DER CHANGELOG-EINTRAG (Verb `changelog`, Entscheid des Owners 2026-12-06)
    Nach der Quittung traegt der Loop die Stufe in den [Unreleased]-Block ein,
    unter `### Added` (changelog.py, `eintragen`): `- Stufe N (lokal gebaut,
    <hash>): <Betreff>`, in einem eigenen Commit `docs(stufe<N>):
    CHANGELOG`. Das Programm kennt den Block nicht. Hat es doch selbst etwas
    hineingeschrieben, bleibt es bei seinem Eintrag.

DIE PRUEFROLLEN (Verb `rolle`, Welle S2, Kit-BL-354, Kit-BL-364)
    Steht `TEAM_WEG_HARRY`, `_MARV`, `_FRANK` oder `_AXEL` auf `lokal`, ruft
    der Einstieg der Rolle dieses Verb statt der CLI — ueber dieselbe Naht
    wie der Bau: Stub, Frist, Nebendatei `.ausgabe`, Abbruch. Das Programm
    (in `Feld H` die Verben `harry`, `marv`, `frank`, `axel` der Werkbank)
    committet selbst: Fundblock, Auftrag fuer Frank, Fix, CHANGELOG, Status,
    Akte. Das Kit prueft danach am Diff und am Beutebuch und bildet den
    Ausgang des Programms auf den Ausgang der Rolle ab:

      Programm   Harry/Marv           Frank                  Axel
      0          0, Stand gesetzt     0 (Dreisatz folgt)     nach Status:
                                                             0, oder 46 bei
                                                             'an Mensch
                                                             eskaliert'
      7          0, Stand gesetzt;    46 — der Status wird   46 — ebenso
                 der Punkt steht im   'an Mensch eskaliert'
                 Abschlussbericht
      6          1                    nach Status: 46 bei    1 (keine Akte,
                                      'an Mensch eskaliert', der Fall bleibt)
                                      sonst 1 (an Axel)
      3          2                    5 (Kit-BL-210)         2
      2          2                    2                      2
      4          42 (das Modell war nicht erreichbar — wie eine Pause)
      130        130
      sonst      1

    Vorrang vor der Abbildung hat die Quittung des Laufs (sonst 47, ohne
    Rollback — die Werkbank committet selbst, ein halber Rueckbau
    hinterliesse einen Baum, an dem die naechste Rolle scheitert): HEAD steht
    auf dem Stand davor auf, der Baum ist sauber, jeder geaenderte Pfad liegt
    in der Zone der Rolle (`--zone`, fuer Harry, Marv und Axel Test- und
    Plan-Ordner), keine Abnahmequelle und kein Abnahmeziel des aktiven Plans
    ist angefasst, und Exit 0 bei Frank und Axel hat committet.

    Vorab, ohne Aufruf (Exit 2): die Platzhalter (`{plan}` und `{von}` fuer
    die Sweeps, `{hm}` fuer Frank und Axel), die festen Pfade des Programms
    (die Werkbank aus `Feld H` liest `src/`, `tests/`, `plans/beutebuch.md`,
    schreibt Notizen nach `notizen/`, Frank braucht `### Fixes` unter
    `## [Unreleased]` und schreibt `fix(uat):`; die Werkbank des Kits nimmt
    die Pfade seit Welle S5b aus der Konfiguration, fuer sie fallen sie weg —
    der Notizordner und `### Fixes` bleiben) und ein sauberer Baum.

    Den Stand der Sweeps fuehrt das Kit: `{von}` kommt aus `--stand-datei`
    (ohne Stand: der Commit, der den Plan anlegte, sonst der erste), und nach
    Ausgang 0 steht dort der HEAD vor dem Lauf. Die Token stehen bei der
    Werkbank nicht im Commit, sondern in ihrem Protokoll: gezaehlt wird, was
    das Programm waehrend des Laufs an `--protokoll` angehaengt hat (sonst
    die Trailer der Commits). Ein Modell `openrouter/…` dort oder ein Trailer
    `*-USD:` heisst ueber OpenRouter gelaufen — bei `--weg lokal` ist der Lauf
    dann nicht quittiert (siehe DER WEG). Die Zeilen `Punkt <i>: …` eines
    Sweeps stehen im Ergebnis als `ABDECKUNG <i>: …` (Kit-BL-299).

DER WEG (`--weg`, Welle S3, Entscheid des Owners 2026-12-06)
    `lokal` (Vorgabe) oder `openrouter`: dasselbe Programm, einmal mit dem
    lokalen Modell, einmal ueber OpenRouter — das ist „entfernt“ im local
    kit; die Agenten-CLI (`entfernt`) ruft dieses Werkzeug nie. Was das
    Programm ueber OpenRouter schickt, steht in `TEAM_PROGRAMM_OPENROUTER`
    (Zuweisungen `NAME=WERT`, Vorgabe `WERKBANK_OPENROUTER=1`, aus der
    Umgebung — nicht als Argument, denn unter Windows zerlegte ein
    .bat-Shim das `=`). Bei `openrouter` setzt das Werkzeug sie dem
    Programm in die Umgebung und verlangt `OPENROUTER_API_KEY`; bei `lokal`
    nimmt es dieselben Namen und den Schluessel heraus. Kein Weg wechselt
    von selbst: Laeuft ein lokal bestellter Lauf doch ueber OpenRouter
    (Modell `openrouter/…` im Protokoll oder in einem Trailer, oder ein
    Trailer `*-USD:`), ist er nicht quittiert (47) — ohne Rollback, der
    Mensch entscheidet. Ein Lauf ueber OpenRouter heisst im Ergebnis
    `team_weg: "openrouter"`; seinen Betrag kennt nur der Trailer `*-USD:`
    (die Werkbank schreibt ihn fuer den Bau). Fehlt er, steht
    `usd_unbekannt` im Ergebnis, und die Kosten zaehlen mit 0 — unter `api`.

DER ARCHITEKT (Verb `architekt`, Welle S4, Entscheid des Owners 2026-12-07)
    Steht `TEAM_WEG_ARCHITEKT` auf `lokal` oder `openrouter` (Vorgabe
    `entfernt`: Claude in der Sitzung des Menschen — dann ruft niemand dieses
    Verb), faehrt der Einstieg `architekt` je Verb ein Programm ueber dieselbe
    Naht: `plan` mit `{auftrag}` (`plans/team-kaskade-<N>-<name>/auftrag.md`),
    `aushaertung` und `abschluss` mit `{plan}`. Die Programme committen nicht;
    was sie schreiben, liest Claude oder der Mensch gegen und committet es.
    Einen sauberen Baum verlangt das Verb deshalb nicht: Es haelt vor dem Lauf
    die Pruefsummen aller geaenderten Pfade fest und vergleicht danach.

    Die Quittung (sonst 47, ohne Rollback): HEAD steht still; geschrieben ist
    nur in der Zone des Verbs — `plan`: die Plandatei
    `plans/team-kaskade-<N>-<name>.md` und Abnahmequellen unter
    `<planstamm>/stufe-<N>/`, und mit Exit 0 liegt die Plandatei da;
    `aushaertung`: neue Abnahmequellen und `<planstamm>/sequenz.md` samt
    ihrem Skript (`sequenz.sh`, `sequenz.ps1`; Kit-BL-460), weder der Plan
    noch eine Quelle, die schon lag; `abschluss`: nur
    `kaskade-<N>-abschluss.md` und `kaskade-<N>-abschluss-fragen.md` neben
    dem Plan. Dazu die Regel des Wegs (DER WEG); bestellt `openrouter`, ohne
    dass das Protokoll OpenRouter belegt, gibt es nur einen Hinweis (in
    `Feld H` kennt `abschluss` keinen Weg ueber OpenRouter). Der Ausgang
    des Programms:
    0 -> 0, 7 -> 46 (offen, an den Menschen: der Plan, die Aushaertung —
    bei der Werkbank aus `Feld H` etwa der Plan-Ordner in `TEAM_PLAN_ORDNER_BESTAND` — oder die
    Fragen des Abschlusses), 6 -> 1, 3 und 2 -> 2, 4 -> 42, 130 -> 130,
    sonst 1.

    Jeder Lauf, der das Programm rief, bucht sich sofort unter Kaskade N als
    Architektenzeile (`kosten.akteur_abschluss`, `--addieren`): `auth` `lokal`
    mit 0 USD, ueber OpenRouter `api` mit unbekanntem Betrag; Sekunden und
    Token stehen in der Quelle (`laeufe`). Die Domaene ist die der
    Architektenzeile unter N, sonst die erste erlaubte (`TEAM_DOMAENEN`). Die Zeile
    ist nicht committet — die Buchung der Sitzung nimmt sie mit. Misslingt
    sie, sagt die Meldung, wie man nachtraegt; der Ausgang bleibt.

    Vorab, ohne Aufruf (Exit 2): das Verb, der Weg (`entfernt` lehnt ab), der
    Befehl mit seinem Platzhalter, das Ziel und seine Form (der Auftrag unter
    dem Plan-Ordner aus `TEAM_PLAN_ORDNER`), die festen Pfade eines anderen
    Programms als der Werkbank des Kits (`plans`, `tests`, `src` — die des
    Kits nimmt sie seit Welle S5c aus der Konfiguration).

Aufruf:
  programmstufe.py fahren --plan P --stufe N --befehl B --log DATEI [--frist S]
                   [--weg lokal|openrouter]
  programmstufe.py changelog --log DATEI [--datei CHANGELOG]
  programmstufe.py rolle --rolle R --befehl B --log DATEI [--frist S]
                   [--plan P --stand-datei D] [--hm HM-<n>] [--zone REGEX]
                   [--protokoll DATEI] [--weg lokal|openrouter]
  programmstufe.py architekt --verb V --befehl B --log DATEI [--frist S]
                   (--auftrag A | --plan P) [--protokoll DATEI]
                   [--ledger DATEI] [--weg lokal|openrouter]
  programmstufe.py --hilfe          diesen Kopf zeigen (auch --help, -h)
Exit: fahren: 0 = quittiert · 47 = nicht quittiert (Grund und die letzten
      Zeilen auf stderr) · 2 = vorab abgelehnt oder Bedienfehler, das
      Programm lief nicht · 130 = abgebrochen (der Stub bleibt stehen)
      changelog: 0 = eingetragen oder schon da · 3 = nicht eingetragen (der
      Grund auf stderr, der Baum wie vorher) · 2 = Bedienfehler
      rolle: der Ausgang der Rolle nach der Tabelle oben · 47 = nicht
      quittiert · 2 = vorab abgelehnt, das Programm lief nicht
      architekt: 0 = geschrieben und gebucht · 46 = offen, an den Menschen ·
      47 = nicht quittiert · 42 = das Modell war nicht erreichbar · 1 = ohne
      Ergebnis · 2 = vorab abgelehnt, das Programm lief nicht · 130 =
      abgebrochen
"""
import hashlib
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import time

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

HILFE_SCHALTER = ("--hilfe", "--help", "-h")
QUITTIERT, NICHT_QUITTIERT, BEDIENFEHLER, ABGEBROCHEN = 0, 47, 2, 130
CHANGELOG_NICHT = 3
MARKE = "Kit-BL-352"
FRIST_DEFAULT = 10800
LETZTE_ZEILEN = 20
NACHFRIST_S = 30
# Ohne die Muster der Bibliothek (ein Aufruf von Hand): nur die Log-Ordner,
# in die dieses Werkzeug selbst schreibt.
LAUFZEIT_OHNE_BIBLIOTHEK = r"^(\.ralph-logs/|\.team-logs/)"

TRAILER_MODELL = re.compile(r"^[A-Za-z][\w-]*-Modell:[ \t]*(\S[^\r\n]*?)[ \t]*$",
                            re.M)
TRAILER_TOKEN = re.compile(
    r"^[A-Za-z][\w-]*-Token:[ \t]*prompt[ \t]+(\d+)[ \t]*,[ \t]*ausgabe[ \t]+(\d+)"
    r"(?:[ \t]*,[ \t]*denken[ \t]+(\d+))?", re.M | re.I)
TRAILER_USD = re.compile(r"^[A-Za-z][\w-]*-USD:[ \t]*(\d+(?:[.,]\d+)?)", re.M)
TRAILER_PLAN = re.compile(r"^[A-Za-z][\w-]*-Plan:[ \t]*(\S[^\r\n]*?), Stufe (\d+)[ \t]*$",
                          re.M)
TRAILER_SEKUNDEN = re.compile(r"^[A-Za-z][\w-]*-Sekunden:[ \t]*(\d+(?:\.\d+)?)", re.M)

# Welle S3: die Wege dieses Werkzeugs und was es dem Programm dafuer sagt.
WEGE = ("lokal", "openrouter")
OPENROUTER_VORGABE = "WERKBANK_OPENROUTER=1"
OPENROUTER_SCHLUESSEL = "OPENROUTER_API_KEY"
ZUWEISUNG = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=\S*$")
FERN_PRAEFIX = "openrouter/"


def weg_text(weg):
    """Wie eine Meldung den Weg nennt: 'lokal' oder 'ueber OpenRouter'."""
    return "über OpenRouter" if weg == "openrouter" else "lokal"


def openrouter_zuweisungen(wert):
    """[(name, wert)] aus TEAM_PROGRAMM_OPENROUTER (leer: die Vorgabe), oder
    ValueError mit dem Grund — dieselbe Regel wie in startpruefung.py."""
    wert = (wert or "").strip() or OPENROUTER_VORGABE
    paare = []
    for teil in wert.split():
        if not ZUWEISUNG.match(teil):
            raise ValueError(f"'{teil}' ist keine Zuweisung NAME=WERT")
        name, _, inhalt = teil.partition("=")
        paare.append((name, inhalt))
    return paare


def programm_umgebung(weg, umgebung):
    """(Umgebung des Programms, None) — oder (None, Grund), wenn der Weg vorab
    nicht geht. Bei `openrouter` die Zuweisungen aus TEAM_PROGRAMM_OPENROUTER
    gesetzt, bei `lokal` dieselben Namen und OPENROUTER_API_KEY entfernt: Ein
    stehengebliebener Schalter schickt keinen lokalen Lauf zu OpenRouter."""
    try:
        paare = openrouter_zuweisungen(umgebung.get("TEAM_PROGRAMM_OPENROUTER"))
    except ValueError as grund:
        if weg == "openrouter":
            return None, (f"TEAM_PROGRAMM_OPENROUTER ist nicht lesbar: {grund} "
                          f"(Vorgabe {OPENROUTER_VORGABE}).")
        paare = []
    neu = dict(umgebung)
    if weg == "openrouter":
        if not (umgebung.get(OPENROUTER_SCHLUESSEL) or "").strip():
            return None, (f"Ueber OpenRouter, aber {OPENROUTER_SCHLUESSEL} fehlt in "
                          f"der Umgebung — ohne Schluessel lehnte das Programm ab.")
        neu.update(paare)
    else:
        for name, _ in paare:
            neu.pop(name, None)
        neu.pop(OPENROUTER_SCHLUESSEL, None)
    return neu, None


def fern_belegt(commits, protokoll_modelle=()):
    """Was belegt, dass ein Lauf ueber OpenRouter ging: ein Trailer `*-USD:`
    oder ein Modell `openrouter/…` im Trailer oder im Protokoll. Leer, wenn
    nichts."""
    belege = []
    for _hash, _betreff, nachricht in commits:
        if TRAILER_USD.search(nachricht):
            belege.append("ein Trailer *-USD")
        m = TRAILER_MODELL.search(nachricht)
        if m and m.group(1).strip().startswith(FERN_PRAEFIX):
            belege.append(f"das Modell {m.group(1).strip()}")
    belege += [f"das Modell {m}" for m in protokoll_modelle
               if isinstance(m, str) and m.startswith(FERN_PRAEFIX)]
    return list(dict.fromkeys(belege))


def weg_gruende(weg, belege):
    """Der Grund, aus dem ein lokal bestellter Lauf nicht quittiert ist — oder
    keiner."""
    if weg == "lokal" and belege:
        return [f"Bestellt war lokal, das Programm lief aber ueber OpenRouter "
                f"({', '.join(belege[:3])}) — kein Weg wechselt von selbst "
                f"(Skizze H). Gewollt? Dann fuer einen Lauf --openrouter "
                f"zurufen."]
    return []


class _Abbruch(Exception):
    """Ein Signal von aussen (SIGTERM) — behandelt wie Strg+C."""


def _bei_signal(_signum, _rahmen):
    raise _Abbruch()


def _fehler(satz):
    print(f"programmstufe.py: {satz}", file=sys.stderr)
    return BEDIENFEHLER


def _git(*args, cwd="."):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def _jetzt():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _json_schreiben(pfad, daten):
    """Atomar: Ein Abbruch mitten im Schreiben laesst den Stub stehen, nie
    ein halbes Objekt."""
    tmp = f"{pfad}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(daten, fh, ensure_ascii=False)
    for versuch in range(100):
        try:
            os.replace(tmp, pfad)
            return
        except PermissionError:
            # Kit-BL-744: Unter Windows scheitert es, solange jemand das Log
            # gerade liest, etwa team-status im zweiten Terminal.
            if os.name != "nt" or versuch == 99:
                raise
        time.sleep(0.02)


# --- Pfade ---------------------------------------------------------------------

def plan_relativ(plan, wurzel):
    """Der Plan relativ zur Wurzel des Repos, mit `/` — so bekommt ihn das
    Programm, das in der Wurzel laeuft (die Werkbank nimmt auch `\\`)."""
    if os.name == "nt":
        plan = plan.replace("/", "\\")
    pfad = os.path.relpath(os.path.realpath(plan), os.path.realpath(wurzel))
    return pfad.replace("\\", "/")


def planstamm(plan_rel):
    """Der Pfad der Plandatei ohne `.md` — der Ordner der Abnahmequellen."""
    return plan_rel[:-3] if plan_rel.lower().endswith(".md") else plan_rel


def _fuer_die_zeile(pfad, betriebssystem=None):
    """Ein Pfad fuer die Befehlszeile, gequotet, wo er es braucht (dieselbe
    Regel wie gegenprobe.py)."""
    if (betriebssystem or os.name) == "nt":
        return f'"{pfad}"' if " " in pfad else pfad
    return shlex.quote(pfad)


def befehl_fuer(befehl, plan, stufe, betriebssystem=None):
    """Der Befehl mit `{plan}` und `{stufe}` ersetzt. Der Plan wird fuer die
    Shell gequotet, wo er es braucht (dieselbe Regel wie gegenprobe.py)."""
    zitiert = _fuer_die_zeile(plan, betriebssystem)
    return befehl.replace("{plan}", zitiert).replace("{stufe}", str(stufe))


def _fuer_die_shell(befehl):
    """Dieselbe Windows-Regel wie beim Smoke-Test (Kit-BL-345) — aus
    smoke_warten.py, damit es eine Fassung bleibt."""
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        from smoke_warten import _fuer_die_shell as regel
    except ImportError:
        return befehl
    return regel(befehl)


def quellen(wurzel, stamm, stufe, rev="HEAD"):
    """[(quelle, ziel)] der Abnahmequellen der Stufe im Stand `rev`."""
    ordner = f"{stamm}/stufe-{stufe}/"
    r = _git("ls-tree", "-r", "-z", "--name-only", rev, "--", ordner, cwd=wurzel)
    if r.returncode != 0:
        return []
    return [(n, n[len(ordner):]) for n in r.stdout.split("\0")
            if n.startswith(ordner) and len(n) > len(ordner)]


def schmutzige_pfade(wurzel, umgebung):
    """Was uncommittet im Baum liegt, ohne Laufzeitartefakte und Ignoriertes."""
    laufzeit = umgebung.get("TEAM_GUARD_LAUFZEIT") or LAUFZEIT_OHNE_BIBLIOTHEK
    ignoriert = umgebung.get("TEAM_GUARD_IGNORIERT") or ""
    r = _git("status", "--porcelain", "-z", cwd=wurzel)
    if r.returncode != 0:
        return [f"(git status scheiterte: {r.stderr.strip()[:120]})"]
    teile = r.stdout.split("\0")
    pfade = []
    i = 0
    while i < len(teile):
        eintrag = teile[i]
        i += 1
        if len(eintrag) < 4:
            continue
        art, pfad = eintrag[:2], eintrag[3:]
        if "R" in art or "C" in art:
            i += 1          # der alte Name folgt als eigenes Feld
        if re.search(laufzeit, pfad) or (ignoriert and re.search(ignoriert, pfad)):
            continue
        pfade.append(pfad)
    return pfade


# --- Der Lauf --------------------------------------------------------------------

def _weiterreichen(leser, konsole):
    stueck = leser.read()
    if not stueck:
        return
    ziel = getattr(konsole, "buffer", None)
    if ziel is not None:
        ziel.write(stueck)
    else:
        konsole.write(stueck.decode("utf-8", errors="replace"))
    konsole.flush()


def _abschiessen(proc, sanft):
    """Beendet die Prozessgruppe des Programms: erst sanft (SIGINT bzw.
    SIGTERM, unter Windows CTRL_BREAK), nach einer Nachfrist hart — unter
    Windows mit `taskkill /T`, sonst mit SIGKILL an die Gruppe. Hart
    abgeraeumt wird auch, wenn das Programm sanft endet: Ein Kind im
    Hintergrund ueberlebte sonst den Abbruch."""
    try:
        if proc.poll() is None:
            if os.name == "nt":
                proc.send_signal(signal.CTRL_BREAK_EVENT)
            else:
                os.killpg(proc.pid, signal.SIGINT if sanft else signal.SIGTERM)
            proc.wait(timeout=NACHFRIST_S)
    except (OSError, ValueError, subprocess.TimeoutExpired, KeyboardInterrupt,
            _Abbruch):
        pass
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       capture_output=True)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
    try:
        proc.wait(timeout=NACHFRIST_S)
    except subprocess.TimeoutExpired:
        pass


def programm_fahren(befehl, wurzel, frist, neben, konsole=None, env=None):
    """(exit oder None bei gerissener Frist, sekunden, abgebrochen).

    Die Ausgabe geht in eine Datei, nicht in eine Pipe: Ein Enkel, der den
    Abschuss ueberlebt, hielte eine Pipe offen (Kit-BL-347). Die Konsole
    bekommt sie, indem die Datei mitgelesen wird. `env` ist die Umgebung
    des Programms (Welle S3: der Weg); None heisst die eigene."""
    konsole = konsole or sys.stdout
    zusatz = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
              if os.name == "nt" else {"start_new_session": True})
    start = time.monotonic()
    with open(neben, "wb") as aus:
        try:
            proc = subprocess.Popen(_fuer_die_shell(befehl), shell=True,
                                    cwd=wurzel, stdin=subprocess.DEVNULL,
                                    stdout=aus, stderr=subprocess.STDOUT,
                                    env=env, **zusatz)
        except OSError as fehler:
            aus.write(f"[programmstufe] Start gescheitert: {fehler}\n".encode("utf-8"))
            return 127, time.monotonic() - start, False
    code, abgebrochen = None, False
    with open(neben, "rb") as leser:
        try:
            while True:
                _weiterreichen(leser, konsole)
                code = proc.poll()
                if code is not None:
                    break
                if time.monotonic() - start > frist:
                    _abschiessen(proc, sanft=False)
                    code = None
                    break
                time.sleep(0.2)
        except (KeyboardInterrupt, _Abbruch):
            abgebrochen = True
            _abschiessen(proc, sanft=True)
        _weiterreichen(leser, konsole)
    return code, time.monotonic() - start, abgebrochen


def letzte_zeilen(neben, anzahl=LETZTE_ZEILEN):
    try:
        with open(neben, "rb") as fh:
            text = fh.read().decode("utf-8", errors="replace")
    except OSError:
        return []
    return [z.rstrip() for z in text.splitlines() if z.strip()][-anzahl:]


def neue_commits(wurzel, vorher):
    """[(hash, betreff, nachricht)] von vorher..HEAD, aelteste zuerst."""
    r = _git("log", "--reverse", "--format=%H%x1f%s%x1f%B%x1e",
             f"{vorher}..HEAD", cwd=wurzel)
    commits = []
    for satz in r.stdout.split("\x1e"):
        felder = satz.strip("\n").split("\x1f")
        if len(felder) == 3 and felder[0].strip():
            commits.append((felder[0].strip(), felder[1], felder[2]))
    return commits


def trailer_lesen(commits):
    """(modelUsage, token, modelle, usd oder None) aus den Trailern der
    Commits. `token` ist {prompt, ausgabe, denken}, summiert ueber alle."""
    nutzung, modelle = {}, []
    token = {"prompt": 0, "ausgabe": 0, "denken": 0}
    gefunden, usd = False, None
    for _hash, _betreff, nachricht in commits:
        m_modell = TRAILER_MODELL.search(nachricht)
        modell = m_modell.group(1).strip() if m_modell else "unbekannt"
        m_token = TRAILER_TOKEN.search(nachricht)
        m_usd = TRAILER_USD.search(nachricht)
        betrag = None
        if m_usd:
            betrag = float(m_usd.group(1).replace(",", "."))
            usd = (usd or 0.0) + betrag
        if m_token:
            gefunden = True
            prompt, ausgabe = int(m_token.group(1)), int(m_token.group(2))
            denken = int(m_token.group(3) or 0)
            token["prompt"] += prompt
            token["ausgabe"] += ausgabe
            token["denken"] += denken
            eintrag = nutzung.setdefault(modell, {
                "inputTokens": 0, "outputTokens": 0,
                "cacheReadInputTokens": 0, "cacheCreationInputTokens": 0,
                "costUSD": 0.0})
            eintrag["inputTokens"] += prompt
            eintrag["outputTokens"] += ausgabe
            eintrag["costUSD"] = round(eintrag["costUSD"] + (betrag or 0.0), 6)
            if modell not in modelle:
                modelle.append(modell)
    return nutzung, (token if gefunden else None), modelle, usd


def quittung_pruefen(wurzel, vorher, stamm, stufe, ziele, umgebung):
    """Die Gruende, aus denen die Stufe NICHT quittiert ist — leer heisst
    quittiert. Geprueft wird nur nach Exit 0 (siehe fahren)."""
    gruende = []
    nachher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    if nachher == vorher:
        return ["Das Programm endete mit Exit 0, hat aber nichts committet — "
                "ohne Commit ist die Stufe nicht gebaut."]
    if _git("merge-base", "--is-ancestor", vorher, "HEAD",
            cwd=wurzel).returncode != 0:
        return [f"HEAD ({nachher[:12]}) steht nicht mehr auf dem Stand vor der "
                f"Stufe ({vorher[:12]}) auf — das Programm hat die Geschichte "
                f"umgeschrieben."]
    schmutz = schmutzige_pfade(wurzel, umgebung)
    if schmutz:
        gruende.append(f"Der Baum ist nach dem Programm nicht sauber ({len(schmutz)} "
                       f"Pfad(e)): " + ", ".join(schmutz[:5])
                       + (" …" if len(schmutz) > 5 else ""))
    ordner = f"{stamm}/stufe-{stufe}/"
    r = _git("log", "--format=", "--name-only", f"{vorher}..HEAD", "--", ordner,
             cwd=wurzel)
    angefasst = sorted({z.strip() for z in r.stdout.splitlines() if z.strip()})
    if angefasst:
        gruende.append("Ein neuer Commit aendert die Abnahmequellen: "
                       + ", ".join(angefasst[:5])
                       + (" …" if len(angefasst) > 5 else ""))
    for quelle, ziel in ziele:
        q = _git("rev-parse", "--verify", "--quiet", f"HEAD:{quelle}", cwd=wurzel)
        z = _git("rev-parse", "--verify", "--quiet", f"HEAD:{ziel}", cwd=wurzel)
        if z.returncode != 0:
            gruende.append(f"Das Abnahmeziel {ziel} fehlt im HEAD (Quelle {quelle}).")
        elif q.returncode != 0 or q.stdout.strip() != z.stdout.strip():
            gruende.append(f"Das Abnahmeziel {ziel} weicht im HEAD von seiner "
                           f"Quelle {quelle} ab — das Programm hat den "
                           f"Abnahmetest veraendert.")
    return gruende


def schon_gebaut(wurzel, plan_rel, stamm, stufe, ziele, umgebung):
    """Der Commit (hash, betreff, nachricht), der diese Stufe schon gebaut hat,
    sonst None (Kit-BL-744).

    Trifft Strg+C den Lauf nach dem Commit des Programms, aber vor der
    Quittung, steht `.ralph-state` noch auf dieser Stufe. Der naechste Start
    baute sie dann noch einmal, und die Werkbank lehnt das ab: Das Abnahmeziel
    gibt es schon. Bis S115 blieb die Kaskade dort stehen (Exit 47).

    Es zaehlt der Trailer `*-Plan: <plan>, Stufe <n>` eines Commits, der
    juenger ist als der Plan und die Abnahmequellen der Stufe. Quittiert wird
    danach wie nach jedem Lauf (quittung_pruefen); passt etwas nicht, baut das
    Programm wie bisher."""
    seit = _git("log", "-1", "--format=%H", "--", plan_rel,
                f"{stamm}/stufe-{stufe}", cwd=wurzel).stdout.strip()
    for commit in reversed(neue_commits(wurzel, seit) if seit else []):
        m = TRAILER_PLAN.search(commit[2])
        if m and (m.group(1), m.group(2)) == (plan_rel, str(stufe)):
            offen = quittung_pruefen(wurzel, f"{commit[0]}^", stamm, stufe,
                                     ziele, umgebung)
            return None if offen else commit
    return None


def fahren(plan, stufe, befehl, log, frist, umgebung=None, konsole=None,
           weg="lokal"):
    umgebung = os.environ if umgebung is None else umgebung
    if weg not in WEGE:
        return _fehler(f"--weg '{weg}' ist unbekannt — {', '.join(WEGE)}.")
    oben = _git("rev-parse", "--show-toplevel")
    if oben.returncode != 0:
        return _fehler(f"kein Git-Arbeitsbaum — die Stufe wird nicht gebaut ({MARKE}).")
    wurzel = oben.stdout.strip()
    if not befehl.strip():
        return _fehler(f"Der Befehl ist leer — TEAM_PROGRAMM_BAU eintragen; das "
                       f"Programm lief nicht ({MARKE}).")
    fehlt = [p for p in ("{plan}", "{stufe}") if p not in befehl]
    if fehlt:
        return _fehler(f"Der Befehl traegt {' und '.join(fehlt)} nicht — ohne "
                       f"Platzhalter baute das Programm eine andere Stufe als "
                       f"der Loop zaehlt. Das Programm lief nicht ({MARKE}).")
    programm_env, grund = programm_umgebung(weg, umgebung)
    if grund:
        return _fehler(f"{grund} Das Programm lief nicht ({MARKE}, Welle S3).")
    plan_rel = plan_relativ(plan, wurzel)
    stamm = planstamm(plan_rel)
    ziele = quellen(wurzel, stamm, stufe)
    if not ziele:
        return _fehler(
            f"Unter {stamm}/stufe-{stufe}/ liegt im HEAD keine Abnahmequelle — "
            f"die Abnahmetests der Stufe schreibt der Architekt VOR dem Bau "
            f"und committet sie mit dem Plan. Das Programm lief nicht ({MARKE}).")
    schmutz = schmutzige_pfade(wurzel, umgebung)
    if schmutz:
        print(f"programmstufe.py: Der Baum ist vor der Stufe nicht sauber "
              f"({len(schmutz)} Pfad(e)):", file=sys.stderr)
        for p in schmutz[:20]:
            print(f"    {p}", file=sys.stderr)
        print("  Das Programm setzt seinen Baum nach einem Fehlschlag zurueck "
              "(`reset --hard`) — diese Arbeit waere verloren. Erst committen "
              f"oder verwerfen, dann erneut starten. Das Programm lief nicht "
              f"({MARKE}).", file=sys.stderr)
        return BEDIENFEHLER
    vorher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    fertig = schon_gebaut(wurzel, plan_rel, stamm, stufe, ziele, umgebung)
    if fertig:
        vorher = _git("rev-parse", f"{fertig[0]}^", cwd=wurzel).stdout.strip()
        weg = "openrouter" if fern_belegt([fertig]) else "lokal"
    ausgefuellt = befehl_fuer(befehl, plan_rel, stufe)
    start_zeit = _jetzt()
    stub = {"is_error": True, "result": "", "total_cost_usd": None,
            "team_versuch": "abgebrochen", "team_rolle": "ralph",
            "team_start": start_zeit, "team_weg": weg,
            "team_programm": {"befehl": ausgefuellt, "stufe": stufe}}
    try:
        _json_schreiben(log, stub)
    except OSError as fehler:
        return _fehler(f"Der Stub liess sich nicht nach {log} schreiben ({fehler}) "
                       f"— ohne ihn faende ein Wiederanlauf einen Abbruch nicht. "
                       f"Das Programm lief nicht ({MARKE}).")
    neben = (log[:-5] if log.endswith(".json") else log) + ".ausgabe"
    if fertig:
        dauer = TRAILER_SEKUNDEN.search(fertig[2])
        code, abgebrochen = 0, False
        sekunden = float(dauer.group(1)) if dauer else 0.0
        satz = (f"Stufe {stufe} ist schon gebaut (Commit {fertig[0][:7]}): Der "
                f"letzte Lauf endete vor der Quittung, etwa mit Strg+C. Sie "
                f"wird nachgeholt, das Programm baut nicht noch einmal "
                f"(Kit-BL-744).")
        print(satz)
        with open(neben, "w", encoding="utf-8") as fh:
            fh.write(satz + "\n")
    else:
        if os.name != "nt":
            signal.signal(signal.SIGTERM, _bei_signal)
        try:
            code, sekunden, abgebrochen = programm_fahren(
                ausgefuellt, wurzel, frist, neben, konsole, env=programm_env)
        finally:
            if os.name != "nt":
                signal.signal(signal.SIGTERM, signal.SIG_DFL)
    if abgebrochen:
        print(f"programmstufe.py: abgebrochen — Stufe {stufe} ist nicht "
              f"quittiert. Der Stub bleibt in {log} (Kit-BL-326); der Baum "
              f"steht, wie das Programm ihn hinterlassen hat. Die Ausgabe: "
              f"{neben}", file=sys.stderr)
        return ABGEBROCHEN
    if code is None:
        gruende = [f"Das Programm riss die Frist von {frist} s "
                   f"(TEAM_PROGRAMM_BAU_FRIST) und wurde beendet."]
    elif code != 0:
        gruende = [f"Das Programm endete mit Exit {code}."]
    else:
        gruende = quittung_pruefen(wurzel, vorher, stamm, stufe, ziele, umgebung)
    nachher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    commits = [fertig] if fertig else (
        neue_commits(wurzel, vorher)
        if _git("merge-base", "--is-ancestor", vorher, "HEAD",
                cwd=wurzel).returncode == 0 else [])
    nutzung, token, modelle, usd = trailer_lesen(commits)
    # Welle S3: Der Weg ist der bestellte. Belegt ein Commit OpenRouter,
    # obwohl lokal bestellt war, ist die Stufe nicht quittiert.
    belege = fern_belegt(commits)
    gruende += weg_gruende(weg, belege)
    letzte = letzte_zeilen(neben)
    quittiert = not gruende
    ergebnis = {
        "type": "result",
        "subtype": "success" if quittiert else "error",
        "is_error": not quittiert,
        "total_cost_usd": round(usd, 6) if usd is not None else 0,
        "duration_ms": int(sekunden * 1000),
        "num_turns": 0,
        "result": "\n".join(letzte),
        "team_rolle": "ralph",
        "team_start": start_zeit,
        "team_weg": weg,
        "team_programm": {
            "befehl": ausgefuellt, "stufe": stufe, "plan": plan_rel,
            "exit": code, "frist_s": frist, "sekunden": round(sekunden, 1),
            "head_vorher": vorher, "head_nachher": nachher,
            "commits": [{"hash": h, "betreff": b} for h, b, _ in commits],
            "abnahme": [z for _, z in ziele],
            "quittiert": quittiert, "gruende": gruende,
            "modell": ", ".join(modelle) or None, "token": token,
            "ausgabe": os.path.basename(neben),
            "fern_belegt": belege,
            "usd_unbekannt": weg == "openrouter" and usd is None,
        },
    }
    if nutzung:
        ergebnis["modelUsage"] = nutzung
    _json_schreiben(log, ergebnis)
    if quittiert:
        betrag = (f", {usd:.4f} USD" if usd is not None
                  else ", Betrag unbekannt" if weg == "openrouter" else "")
        print(f"Programm-Stufe {stufe} quittiert ({weg}{betrag}, {sekunden:.0f} s): "
              f"{len(commits)} Commit(s), {len(ziele)} Abnahmeziel(e) "
              f"unveraendert ({MARKE}).")
        if weg == "openrouter" and not belege:
            print(f"programmstufe.py: Bestellt war OpenRouter, das Programm nennt "
                  f"aber keinen Lauf ueber OpenRouter (kein Trailer *-USD, kein "
                  f"Modell {FERN_PRAEFIX}…) — womoeglich lief es lokal (Welle "
                  f"S3).", file=sys.stderr)
        return QUITTIERT
    print(f"programmstufe.py: Stufe {stufe} ist NICHT quittiert ({MARKE}):",
          file=sys.stderr)
    for grund in gruende:
        print(f"  - {grund}", file=sys.stderr)
    if letzte:
        print(f"  Die letzten Zeilen des Programms ({neben}):", file=sys.stderr)
        for zeile in letzte:
            print(f"    | {zeile}", file=sys.stderr)
    return NICHT_QUITTIERT


# --- Der CHANGELOG-Eintrag -------------------------------------------------------

def eintragszeile(stufe, commits, weg, usd):
    """`- Stufe N (lokal gebaut, `abc1234`): <Betreff>` — der Betreff ohne
    das Praefix `<art>(stufe<N>): `."""
    titel = []
    for c in commits:
        betreff = re.sub(r"^\S+\(stufe\d+\):\s*", "", c.get("betreff") or "").strip()
        if betreff and betreff not in titel:
            titel.append(betreff)
    hashes = ", ".join(f"`{c['hash'][:7]}`" for c in commits if c.get("hash"))
    if weg == "openrouter":
        wie = (f"über OpenRouter gebaut, {usd:.4f} USD" if usd
               else "über OpenRouter gebaut")
    elif weg == "entfernt":
        # Ein Log aus S1/S2: Damals hiess ein Lauf ueber OpenRouter so.
        wie = f"entfernt gebaut, {usd:.4f} USD" if usd else "entfernt gebaut"
    else:
        wie = "lokal gebaut"
    return f"- Stufe {stufe} ({wie}{', ' + hashes if hashes else ''}): " \
           f"{'; '.join(titel) or 'Programm-Stufe'}"


def changelog(log, datei):
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        import changelog as cl
    except ImportError:
        print(f"programmstufe.py: changelog.py fehlt neben diesem Werkzeug — "
              f"kein Eintrag ({MARKE}).", file=sys.stderr)
        return CHANGELOG_NICHT
    try:
        with open(log, encoding="utf-8-sig") as fh:
            daten = json.load(fh)
    except (OSError, ValueError) as fehler:
        return _fehler(f"{log} ist nicht lesbar ({fehler}).")
    programm = daten.get("team_programm") if isinstance(daten, dict) else None
    if not isinstance(programm, dict) or not programm.get("quittiert"):
        print(f"programmstufe.py: {log} ist keine quittierte Programm-Stufe — "
              f"kein Eintrag ({MARKE}).", file=sys.stderr)
        return CHANGELOG_NICHT
    oben = _git("rev-parse", "--show-toplevel")
    if oben.returncode != 0:
        return _fehler("kein Git-Arbeitsbaum.")
    wurzel = oben.stdout.strip()
    datei = datei.replace("\\", "/")
    vorher = programm.get("head_vorher") or ""
    os.chdir(wurzel)
    if vorher and cl.im_block(vorher, datei):
        print(f"CHANGELOG: Seit dem Stand vor Stufe {programm.get('stufe')} steht "
              f"schon ein Eintrag im [Unreleased]-Block von {datei} — kein "
              f"zweiter ({MARKE}).")
        return 0
    zeile = eintragszeile(programm.get("stufe"), programm.get("commits") or [],
                          daten.get("team_weg"), daten.get("total_cost_usd") or 0)
    try:
        with open(datei, "rb") as fh:
            roh = fh.read()
    except FileNotFoundError:
        roh = b"# Changelog\n"
    except OSError as fehler:
        print(f"programmstufe.py: {datei} ist nicht lesbar ({fehler}) — kein "
              f"Eintrag ({MARKE}).", file=sys.stderr)
        return CHANGELOG_NICHT
    bom = roh.startswith(b"\xef\xbb\xbf")
    text = roh.decode("utf-8-sig", errors="replace")
    neu = cl.eintragen(text, "Added", zeile)
    with open(datei, "wb") as fh:
        fh.write((b"\xef\xbb\xbf" if bom else b"") + neu.encode("utf-8"))
    stufe = programm.get("stufe")
    nachricht = (f"docs(stufe{stufe}): CHANGELOG\n\n"
                 f"Der Eintrag der Programm-Stufe {stufe} im [Unreleased]-Block, "
                 f"geschrieben vom Loop nach der Quittung: Das Programm kennt den "
                 f"Block nicht ({MARKE}, Entscheid des Owners 2026-12-06).\n")
    add = _git("add", "--", datei)
    commit = _git("commit", "-q", "-m", nachricht, "--", datei) \
        if add.returncode == 0 else add
    if commit.returncode != 0:
        # Zurueck auf den Stand davor: Ein liegengebliebener Eintrag machte den
        # Baum schmutzig, und die naechste Stufe hielte vorab an.
        _git("reset", "-q", "--", datei)
        if _git("ls-files", "--error-unmatch", "--", datei).returncode == 0:
            _git("checkout", "-q", "--", datei)
        else:
            try:
                os.remove(datei)
            except OSError:
                pass
        grund = (commit.stderr or commit.stdout).strip().splitlines()
        print(f"programmstufe.py: Der Eintrag fuer Stufe {stufe} liess sich nicht "
              f"committen ({grund[-1] if grund else 'git commit scheiterte'}) — "
              f"{datei} steht wieder wie vorher. Von Hand nachtragen: {zeile} "
              f"({MARKE}).", file=sys.stderr)
        return CHANGELOG_NICHT
    print(f"CHANGELOG: Stufe {stufe} unter '### Added' im [Unreleased]-Block "
          f"eingetragen, Commit docs(stufe{stufe}): CHANGELOG ({MARKE}).")
    return 0


# --- Die Pruefrollen lokal (Verb `rolle`, Welle S2) ------------------------------

MARKE_ROLLEN = "Kit-BL-354"
ROLLEN = ("harry", "marv", "frank", "axel")
SWEEPS = ("harry", "marv")
NAME = {"harry": "Harry", "marv": "Marv", "frank": "Frank", "axel": "Axel",
        "architekt": "Architekt"}
PLATZHALTER = {"harry": ("{plan}", "{von}"), "marv": ("{plan}", "{von}"),
               "frank": ("{hm}",), "axel": ("{hm}",)}
# Die Ausgaenge der Rollen, wie ihre Einstiege und die Fix-Phase sie kennen.
ROLLE_OK, FEHLVERSUCH, UNBRAUCHBAR, PAUSE, AN_MENSCH = 0, 1, 5, 42, 46
HM_RE = re.compile(r"^HM-\d+$")
STATUS_AXEL = "an Axel übergeben"
STATUS_MENSCH = "an Mensch eskaliert"
PUNKT_RE = re.compile(r"^Punkt (\d+): (.*\S)\s*$")
ZAUN_AUF = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
FOKUS_KENNWORTE = ("naht:", "bewusst:", "marv:")
NOTIZEN_DEFAULT = "notizen"

# Die festen Pfade der Werkbank aus `Feld H` (Uebergabe, S2, "Fallen"): Sie
# liest die Ordner aus der Konfiguration des Kits nicht. Ein Projekt mit
# anderen Werten fuehre sie an der falschen Stelle — ein Sweep ueber `app/`
# meldete "nicht geprueft" fuer jeden Punkt und saehe aus wie ein Lauf. Bis
# S5 die Pfade aus der Konfiguration nimmt, lehnt das Kit den lokalen Weg
# dort ab. (Wert, erwartet, Rollen, was die Werkbank dort tut)
FESTE_PFADE = (
    ("TEAM_PRODUKTIVCODE", "src", ROLLEN, "sie prüft und fixt nur src/*.py"),
    ("TEAM_TEST_ORDNER", "tests", ROLLEN,
     "sie legt Reproducer unter tests/ an und fährt pytest auf tests"),
    ("TEAM_PLAN_ORDNER", "plans", ROLLEN,
     "sie legt Aufträge unter plans/frank/ und Akten unter "
     "plans/ermittlungsakten/ an"),
    ("TEAM_BEUTEBUCH", "plans/beutebuch.md", ROLLEN,
     "sie liest und schreibt nur plans/beutebuch.md"),
    ("TEAM_ERMITTLUNGSAKTEN", "plans/ermittlungsakten", ("frank", "axel"),
     "Akten liegen bei ihr unter plans/ermittlungsakten/"),
    ("TEAM_CHANGELOG", "CHANGELOG.md", ("frank",),
     "Frank trägt seinen Fix in CHANGELOG.md ein"),
    ("TEAM_FIX_PRAEFIX", "fix(uat)", ("frank",),
     "Franks Fix-Commit beginnt bei ihr mit fix(uat):"),
    # Welle S4: der Architekt ueber sein Programm (`plan`, `aushaertung`,
    # `abschluss` der Werkbank).
    ("TEAM_PLAN_ORDNER", "plans", ("architekt",),
     "sie liest den Auftrag nur unter plans/team-kaskade-<N>-<name>/ und "
     "schreibt Plan, Abnahmetests und Abschluss-Doc unter plans/"),
    ("TEAM_TEST_ORDNER", "tests", ("architekt",),
     "die Abnahmetests ihres Plans zielen auf tests/"),
    ("TEAM_PRODUKTIVCODE", "src", ("architekt",),
     "die Bauaufträge ihres Plans nennen Dateien unter src/"),
)


def _norm(wert):
    wert = (wert or "").strip().replace("\\", "/")
    while wert.startswith("./"):
        wert = wert[2:]
    return wert.rstrip("/")


def changelog_fixes_befund(pfad):
    """Ein Satz, wenn Frank lokal seinen Eintrag nicht schreiben kann — die
    Werkbank verlangt `### Fixes` im Block `## [Unreleased]` und bricht sonst
    jeden Fund mit Exit 3 ab; sonst None."""
    try:
        with open(pfad, encoding="utf-8-sig") as fh:
            text = fh.read()
    except OSError:
        return (f"{pfad} fehlt — Frank lokal trägt seinen Fix dort unter "
                f"'## [Unreleased]' / '### Fixes' ein.")
    zeilen = text.replace("\r\n", "\n").split("\n")
    start = next((i for i, z in enumerate(zeilen)
                  if z.startswith("## [Unreleased]")), None)
    if start is None:
        return (f"{pfad} hat keinen Block '## [Unreleased]' — Frank lokal (die "
                f"Werkbank) trägt seinen Fix nur dort unter '### Fixes' ein.")
    for zeile in zeilen[start + 1:]:
        if zeile.startswith("## "):
            break
        if zeile.strip() == "### Fixes":
            return None
    return (f"{pfad}: Unter '## [Unreleased]' fehlt '### Fixes' — Frank lokal "
            f"(die Werkbank) schreibt seinen Eintrag nur dorthin. Beim "
            f"Versionsschnitt bleiben die leeren Überschriften stehen "
            f"(Kit-BL-369).")


# Welle S5b: Die Werkbank des Kits (in einem Projekt team/werkbank/werkbank.py,
# im Kit geteilt/werkbank/werkbank.py) nimmt die Pfade aus der Konfiguration —
# fuer sie gelten die festen Pfade aus `Feld H` nicht. Erkannt am Befehl.
WERKBANK_DES_KITS = re.compile(
    r"(?:^|[\s\"'/\\])(?:team|geteilt)[/\\]werkbank[/\\]werkbank\.py(?=[\s\"']|$)")
PROGRAMM_DER_ROLLE = {"harry": "TEAM_PROGRAMM_HARRY", "marv": "TEAM_PROGRAMM_MARV",
                      "frank": "TEAM_PROGRAMM_FRANK", "axel": "TEAM_PROGRAMM_AXEL"}


def ist_werkbank_des_kits(befehl):
    """Ruft der Befehl die Werkbank des Kits (Welle S5)?"""
    return bool(WERKBANK_DES_KITS.search(befehl or ""))


def feste_pfade_befunde(rollen, umgebung, wurzel=".", befehle=None):
    """Je Befund ein Satz: was am Projekt nicht zu den festen Pfaden des
    Programms passt, fuer die lokalen Rollen in `rollen`. Ein Wert, den die
    Umgebung nicht oder leer traegt (Aufruf von Hand), bleibt ungeprueft.
    `architekt` (Welle S4) nimmt nur, wer ihn ausdruecklich nennt. Eine Rolle,
    deren Befehl (`befehle`, sonst TEAM_PROGRAMM_<ROLLE> aus der Umgebung) die
    Werkbank des Kits ruft, hat keine festen Pfade (Welle S5b) — der Notiz-
    ordner und Franks `### Fixes` gelten fuer sie weiter."""
    rollen = [r for r in rollen if r in ROLLEN or r == "architekt"]
    if not rollen:
        return []
    befehle = befehle if befehle is not None else {
        r: umgebung.get(PROGRAMM_DER_ROLLE[r]) for r in rollen if r in PROGRAMM_DER_ROLLE}
    fest = [r for r in rollen if not ist_werkbank_des_kits(befehle.get(r))]
    befunde = []
    for name, erwartet, fuer, was in FESTE_PFADE:
        if not any(r in fuer for r in fest):
            continue
        betroffen = [NAME[r] for r in fest if r in fuer]
        if not betroffen or not (umgebung.get(name) or "").strip():
            continue
        wert = umgebung.get(name) or ""
        vergleich = wert.strip() if name == "TEAM_FIX_PRAEFIX" else _norm(wert)
        if vergleich != erwartet:
            befunde.append(f"{name}='{wert}', die Werkbank erwartet '{erwartet}' "
                           f"— {was} (lokal: {', '.join(betroffen)}).")
    notizen = umgebung.get("WERKBANK_NOTIZEN") or NOTIZEN_DEFAULT
    if not os.path.isabs(notizen) and not _norm(notizen).startswith(".."):
        probe = f"{_norm(notizen)}/.kit-probe"
        r = _git("check-ignore", "-q", "--no-index", "--", probe, cwd=wurzel)
        if r.returncode == 1:
            befunde.append(
                f"{_norm(notizen)}/ steht nicht in der .gitignore — dort schreibt "
                f"die Werkbank Notizen und Protokoll, und ohne den Eintrag ist der "
                f"Baum nach ihrem Lauf schmutzig (in Feld H: /notizen/).")
    if "frank" in rollen:
        # Die Werkbank aus `Feld H` liest CHANGELOG.md in der Wurzel, gleich
        # was TEAM_CHANGELOG sagt (ein anderer Wert ist oben schon gemeldet);
        # die des Kits nimmt TEAM_CHANGELOG (Welle S5b).
        datei = "CHANGELOG.md"
        if "frank" not in fest:
            datei = (umgebung.get("TEAM_CHANGELOG") or "").strip() or datei
        grund = changelog_fixes_befund(os.path.join(wurzel, datei))
        if grund:
            befunde.append(grund.replace(os.path.join(wurzel, ""), ""))
    return befunde


def fokus_zaun(text):
    """(naht, bewusst, marv) aus dem einen `fokus`-Zaun des Plans — so, wie die
    Werkbank ihn liest (Entscheid des Owners 2026-12-06: ein lokaler Sweep
    nimmt seinen Fokus aus dem Plan). Sonst ValueError mit dem Grund."""
    zaeune, offen, zeichen, laenge, info, inhalt = [], False, "", 0, "", []
    for zeile in text.replace("\r\n", "\n").split("\n"):
        if not offen:
            m = ZAUN_AUF.match(zeile)
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                offen, zeichen, laenge = True, m.group(1)[0], len(m.group(1))
                info, inhalt = m.group(2).strip(), []
            continue
        schluss = zeile.strip()
        if (schluss and set(schluss) == {zeichen} and len(schluss) >= laenge
                and not zeile.startswith("    ")):
            if info == "fokus":
                zaeune.append(inhalt)
            offen = False
            continue
        inhalt.append(zeile)
    if offen and info == "fokus":
        raise ValueError("der fokus-Zaun ist nicht geschlossen")
    if len(zaeune) != 1:
        raise ValueError(f"genau ein fokus-Zaun erwartet, gefunden: {len(zaeune)}")
    listen = {k: [] for k in FOKUS_KENNWORTE}
    for zeile in zaeune[0]:
        kennwort = next((k for k in FOKUS_KENNWORTE if zeile.startswith(k)), None)
        if kennwort:
            listen[kennwort].append(zeile[len(kennwort):].strip())
        elif zeile.strip():
            raise ValueError(f"unbekannte Zeile im fokus-Zaun: {zeile.strip()[:80]}")
    if not listen["naht:"]:
        raise ValueError("der fokus-Zaun nennt keine Zeile naht:")
    return listen["naht:"], listen["bewusst:"], listen["marv:"]


def von_bestimmen(wurzel, stand_datei, plan_rel):
    """(commit, herkunft) fuer `{von}` — oder (None, grund). Der Stand gehoert
    dem Kit; ohne ihn beginnt der Sweep beim Commit, der den Plan anlegte (wie
    die Startsequenz in `Feld H`: der Commit vor dem Bau der Kaskade)."""
    try:
        with open(os.path.join(wurzel, stand_datei), encoding="utf-8-sig") as fh:
            letzter = fh.read().strip()
    except OSError:
        letzter = ""
    if letzter:
        r = _git("rev-parse", "--verify", "-q", f"{letzter}^{{commit}}", cwd=wurzel)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip(), f"Stand aus {stand_datei}"
        return None, (f"{stand_datei} nennt keinen Commit dieses Repos "
                      f"('{letzter[:40]}').")
    r = _git("log", "--diff-filter=A", "--format=%H", "--", plan_rel, cwd=wurzel)
    angelegt = [z for z in r.stdout.split() if z]
    if angelegt:
        return angelegt[-1], f"ohne {stand_datei}: ab dem Commit, der den Plan anlegte"
    r = _git("rev-list", "--max-parents=0", "HEAD", cwd=wurzel)
    erste = [z for z in r.stdout.split() if z]
    if erste:
        return erste[-1], f"ohne {stand_datei}: ab dem ersten Commit"
    return None, "das Repo hat keinen Commit."


def status_lesen(wurzel, beutebuch, hm):
    """Der Status von `hm` im Beutebuch (im Arbeitsbaum), oder None."""
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        import beutebuch as bb
        eintraege = bb.parse(os.path.join(wurzel, beutebuch))
    except Exception:  # noqa: BLE001 — ohne Beutebuch kein Status, kein Absturz
        return None
    return next((status for nummer, status, *_ in eintraege if nummer == hm), None)


def status_mensch_setzen(wurzel, beutebuch, hm, rolle, code):
    """Exit 7 bei Frank und Axel heisst im Kit: Der Fund geht an den Menschen
    (Entscheid des Owners 2026-12-06). Setzt den Status und committet ihn.
    (ok, Satz); scheitert es, steht das Beutebuch wie vorher."""
    werkzeug = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beutebuch.py")
    halbsatz = (f"{NAME[rolle]} lokal endete mit Exit {code}: Die Antwort des "
                f"Modells blieb auch in Teilen ohne Form, der Fund geht an den "
                f"Menschen ({MARKE_ROLLEN})")
    r = subprocess.run([sys.executable, werkzeug, "--pfad",
                        os.path.join(wurzel, beutebuch), "set", hm, STATUS_MENSCH,
                        "--stand", halbsatz], cwd=wurzel, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    commit = None
    if r.returncode == 0:
        _git("add", "--", beutebuch, cwd=wurzel)
        commit = _git("commit", "-q", "-m",
                      f"docs(beute): {hm} an Mensch eskaliert ({NAME[rolle]} lokal "
                      f"Exit {code}, {MARKE_ROLLEN})", "--", beutebuch, cwd=wurzel)
    if r.returncode != 0 or commit is None or commit.returncode != 0:
        _git("reset", "-q", "--", beutebuch, cwd=wurzel)
        _git("checkout", "-q", "--", beutebuch, cwd=wurzel)
        grund = ((r.stderr or r.stdout) if r.returncode != 0
                 else (commit.stderr or commit.stdout)).strip().splitlines()
        return False, (f"Der Status von {hm} liess sich nicht auf '{STATUS_MENSCH}' "
                       f"setzen ({grund[-1] if grund else 'unbekannt'}) — das "
                       f"Beutebuch steht wie vorher.")
    return True, f"{hm} steht jetzt auf '{STATUS_MENSCH}' (eigener Commit)."


def abnahme_pfade(wurzel, rev, plan_rel):
    """Quellen und Ziele der Abnahmetests des Plans im Stand `rev`, als Menge."""
    if not plan_rel:
        return set()
    stamm = planstamm(plan_rel)
    r = _git("ls-tree", "-r", "-z", "--name-only", rev, "--", f"{stamm}/", cwd=wurzel)
    pfade = set()
    for name in r.stdout.split("\0"):
        m = re.match(rf"^{re.escape(stamm)}/stufe-\d+/(.+)$", name)
        if m:
            pfade.update((name, m.group(1)))
    return pfade


def protokoll_groesse(pfad):
    try:
        return os.path.getsize(pfad)
    except OSError:
        return None


def protokoll_lesen(pfad, ab):
    """Die JSON-Zeilen, die seit Byte `ab` angehaengt wurden (ab None: alle)."""
    try:
        with open(pfad, "rb") as fh:
            groesse = os.fstat(fh.fileno()).st_size
            fh.seek(ab if ab is not None and ab <= groesse else 0)
            roh = fh.read()
    except OSError:
        return []
    zeilen = []
    for zeile in roh.decode("utf-8", errors="replace").splitlines():
        zeile = zeile.strip()
        if not zeile:
            continue
        try:
            daten = json.loads(zeile)
        except ValueError:
            continue
        if isinstance(daten, dict):
            zeilen.append(daten)
    return zeilen


def protokoll_token(zeilen):
    """(modelUsage, token oder None, modelle, entfernt) aus Protokollzeilen der
    Werkbank: je Zeile `modell`, `prompt_token`, `ausgabe_token`, `denk_token`
    — dieselben Messungen, die der Trailer `*-Token:` summiert; das Denken
    steckt in der Ausgabe schon drin."""
    nutzung, modelle, entfernt, gefunden = {}, [], False, False
    token = {"prompt": 0, "ausgabe": 0, "denken": 0}
    for daten in zeilen:
        modell = daten.get("modell")
        modell = modell if isinstance(modell, str) and modell.strip() else "unbekannt"
        if modell.startswith("openrouter/"):
            entfernt = True
        werte = []
        for feld in ("prompt_token", "ausgabe_token", "denk_token"):
            wert = daten.get(feld)
            werte.append(wert if isinstance(wert, int) and not isinstance(wert, bool)
                         and wert >= 0 else None)
        if all(w is None for w in werte):
            continue
        prompt, ausgabe, denken = (w or 0 for w in werte)
        gefunden = True
        token["prompt"] += prompt
        token["ausgabe"] += ausgabe
        token["denken"] += denken
        eintrag = nutzung.setdefault(modell, {
            "inputTokens": 0, "outputTokens": 0, "cacheReadInputTokens": 0,
            "cacheCreationInputTokens": 0, "costUSD": 0.0})
        eintrag["inputTokens"] += prompt
        eintrag["outputTokens"] += ausgabe
        if modell not in modelle:
            modelle.append(modell)
    return nutzung, (token if gefunden else None), modelle, entfernt


def abdeckung_aus_ausgabe(neben):
    """Die Zeilen `Punkt <i>: …` eines Sweeps als `ABDECKUNG <i>: …` — so
    liest sie der Abschlussbericht (kosten.py abdeckung, Kit-BL-299)."""
    try:
        with open(neben, "rb") as fh:
            text = fh.read().decode("utf-8", errors="replace")
    except OSError:
        return []
    return [f"ABDECKUNG {m.group(1)}: {m.group(2)}"
            for m in (PUNKT_RE.match(z.strip()) for z in text.splitlines()) if m]


def abbilden(rolle, code, status_nachher, weg="lokal"):
    """(Ausgang der Rolle, Satz) fuer den Exit des Programms — die Tabelle im
    Kopf. Gerufen nur, wenn der Lauf quittiert ist."""
    name = NAME[rolle]
    wie = weg_text(weg)
    if code == ABGEBROCHEN:
        return ABGEBROCHEN, "Das Programm wurde abgebrochen (Exit 130)."
    if code == 4:
        ziel = "OpenRouter" if weg == "openrouter" else "das lokale Modell"
        return PAUSE, (f"Das Programm erreichte {ziel} nicht (Exit 4) — "
                       "wie eine Pause: nichts zurückgerollt, der Stand bleibt.")
    if code == 3 and rolle == "frank":
        return UNBRAUCHBAR, ("Frank hat den Fund abgelehnt, der Grund steht darüber "
                             "(Exit 3): meist ein unbrauchbarer Auftrag "
                             "(Kit-BL-210), oder die Suite war schon vor dem Fix rot "
                             "(Kit-BL-697). Kein Fehlversuch, der Status bleibt.")
    if code in (2, 3):
        return BEDIENFEHLER, (f"Das Programm lehnte ab, bevor es das Modell fragte "
                              f"(Exit {code}, Grund darüber).")
    if rolle in SWEEPS:
        if code == 0:
            return ROLLE_OK, "Sweep gelaufen, der Stand ist gesetzt."
        if code == 7:
            return ROLLE_OK, ("Sweep gelaufen, der Stand ist gesetzt — ein Punkt "
                              "blieb auch in Teilen ohne Antwort; der "
                              "Abschlussbericht nennt ihn (Entscheid des Owners "
                              "2026-12-06).")
        return FEHLVERSUCH, f"{name} {wie} endete mit Exit {code}."
    if code == 7:
        return AN_MENSCH, (f"{name} {wie} endete mit Exit 7 (die Antwort passte "
                           f"auch in Teilen nicht) — der Fund geht an den "
                           f"Menschen (Entscheid des Owners 2026-12-06).")
    if code == 0:
        if status_nachher == STATUS_MENSCH:
            return AN_MENSCH, (f"{name} {wie} hat den Fund an den Menschen "
                               f"gegeben (Status '{STATUS_MENSCH}').")
        return ROLLE_OK, f"{name} {wie} endete mit Exit 0 (Status '{status_nachher}')."
    if code == 6:
        if status_nachher == STATUS_MENSCH:
            return AN_MENSCH, (f"{name} {wie} hat den Fund nicht behoben und an den "
                               f"Menschen gegeben (Status '{STATUS_MENSCH}').")
        if rolle == "frank":
            return FEHLVERSUCH, (f"Frank {wie} hat den Fund nicht behoben — das "
                                 f"Programm hat ihn selbst weitergegeben (Status "
                                 f"'{status_nachher}').")
        return FEHLVERSUCH, (f"Axel {wie} hat keine Akte geliefert — der Fall bleibt "
                             f"(Status '{status_nachher}').")
    return FEHLVERSUCH, f"{name} {wie} endete mit Exit {code}."


def _rolle_vorab(satz):
    print(f"programmstufe.py: {satz} Das Programm lief nicht ({MARKE_ROLLEN}).",
          file=sys.stderr)
    return BEDIENFEHLER


def rolle_fahren(rolle, befehl, log, frist, plan=None, stand_datei=None, hm=None,
                 zone=None, protokoll=None, umgebung=None, konsole=None,
                 weg="lokal"):
    """Eine Pruefrolle ueber ihr Programm (Welle S2), lokal oder ueber
    OpenRouter (Welle S3). Gibt den Ausgang der Rolle zurueck — die Tabelle
    im Kopf, 47 oder 2."""
    umgebung = os.environ if umgebung is None else umgebung
    if rolle not in ROLLEN:
        return _fehler(f"unbekannte Rolle '{rolle}' — bekannt sind "
                       f"{', '.join(ROLLEN)}.")
    if weg not in WEGE:
        return _fehler(f"--weg '{weg}' ist unbekannt — {', '.join(WEGE)}.")
    name = NAME[rolle]
    wie = weg_text(weg)
    oben = _git("rev-parse", "--show-toplevel")
    if oben.returncode != 0:
        return _rolle_vorab("kein Git-Arbeitsbaum.")
    wurzel = oben.stdout.strip()
    variable = f"TEAM_PROGRAMM_{rolle.upper()}"
    if not befehl.strip():
        return _rolle_vorab(f"Der Befehl ist leer — {variable} eintragen.")
    fehlt = [p for p in PLATZHALTER[rolle] if p not in befehl]
    if fehlt:
        return _rolle_vorab(f"{variable} traegt {' und '.join(fehlt)} nicht — ohne "
                            f"Platzhalter arbeitete das Programm an etwas anderem, "
                            f"als das Kit zaehlt.")
    plan_rel = None
    if rolle in SWEEPS:
        if not stand_datei:
            return _fehler(f"{rolle} braucht --stand-datei.")
        if not plan:
            return _rolle_vorab("Kein aktiver Plan (.ralph-plan) — der lokale Sweep "
                                "nimmt seinen Fokus aus dem fokus-Zaun des Plans.")
        plan_rel = plan_relativ(plan, wurzel)
        if not os.path.isfile(os.path.join(wurzel, plan_rel)):
            return _rolle_vorab(f"Der Plan {plan_rel} fehlt — der lokale Sweep nimmt "
                                f"seinen Fokus aus dem fokus-Zaun des aktiven Plans "
                                f"(.ralph-plan).")
    else:
        if not hm or not HM_RE.match(hm):
            return _fehler(f"{rolle} braucht --hm HM-<n>, nicht '{hm or ''}'.")
        try:
            with open(os.path.join(wurzel, ".ralph-plan"), encoding="utf-8-sig") as fh:
                aktiv = fh.read().strip()
            plan_rel = plan_relativ(aktiv, wurzel) if aktiv else None
        except OSError:
            plan_rel = None
    befunde = feste_pfade_befunde([rolle], umgebung, wurzel, befehle={rolle: befehl})
    if befunde:
        print(f"programmstufe.py: {name} {wie} passt nicht zu den festen Pfaden des "
              f"Programms (die Werkbank des Kits, install --lokal, nimmt sie aus "
              f"der Konfiguration; ein anderes Programm hat seine eigenen):",
              file=sys.stderr)
        for satz in befunde:
            print(f"  - {satz}", file=sys.stderr)
        return _rolle_vorab("Werte angleichen oder die Rolle ueber die "
                            f"Agenten-CLI fahren (TEAM_WEG_{rolle.upper()}="
                            f"entfernt, fuer einen Lauf --entfernt).")
    programm_env, grund = programm_umgebung(weg, umgebung)
    if grund:
        return _rolle_vorab(f"{grund} (Welle S3)")
    schmutz = schmutzige_pfade(wurzel, umgebung)
    if schmutz:
        print(f"programmstufe.py: Der Baum ist vor {name} {wie} nicht sauber "
              f"({len(schmutz)} Pfad(e)):", file=sys.stderr)
        for p in schmutz[:20]:
            print(f"    {p}", file=sys.stderr)
        return _rolle_vorab("Das Programm verlangt einen sauberen Baum und setzt "
                            "ihn nach einem Fehlschlag selbst zurueck — erst "
                            "committen oder verwerfen.")
    beutebuch = _norm(umgebung.get("TEAM_BEUTEBUCH") or "") or "plans/beutebuch.md"
    von, herkunft = None, None
    if rolle in SWEEPS:
        von, herkunft = von_bestimmen(wurzel, stand_datei, plan_rel)
        if von is None:
            return _rolle_vorab(herkunft)
    status_vorher = status_lesen(wurzel, beutebuch, hm) if hm else None
    vorher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    ausgefuellt = befehl
    if plan_rel and "{plan}" in befehl:
        ausgefuellt = befehl_fuer(ausgefuellt, plan_rel, 0)
    ausgefuellt = ausgefuellt.replace("{von}", von or "").replace("{hm}", hm or "")
    start_zeit = _jetzt()
    stub = {"is_error": True, "result": "", "total_cost_usd": None,
            "team_versuch": "abgebrochen", "team_rolle": rolle,
            "team_start": start_zeit, "team_weg": weg,
            "team_programm": {"befehl": ausgefuellt, "rolle": rolle}}
    try:
        _json_schreiben(log, stub)
    except OSError as fehler:
        return _rolle_vorab(f"Der Stub liess sich nicht nach {log} schreiben "
                            f"({fehler}).")
    neben = (log[:-5] if log.endswith(".json") else log) + ".ausgabe"
    protokoll_pfad = os.path.join(wurzel, protokoll) if protokoll else None
    protokoll_ab = protokoll_groesse(protokoll_pfad) if protokoll_pfad else None
    if rolle in SWEEPS:
        print(f"{name} {wie}: Sweep über {von[:7]}..{vorher[:7]} ({herkunft}), "
              f"Fokus aus dem fokus-Zaun von {plan_rel}.", flush=True)
    else:
        print(f"{name} {wie}: {hm} (Status '{status_vorher}').", flush=True)
    if os.name != "nt":
        signal.signal(signal.SIGTERM, _bei_signal)
    try:
        code, sekunden, abgebrochen = programm_fahren(ausgefuellt, wurzel, frist,
                                                      neben, konsole,
                                                      env=programm_env)
    finally:
        if os.name != "nt":
            signal.signal(signal.SIGTERM, signal.SIG_DFL)
    if abgebrochen:
        print(f"programmstufe.py: abgebrochen — {name} {wie} ist nicht quittiert. "
              f"Der Stub bleibt in {log} (Kit-BL-326); der Baum steht, wie das "
              f"Programm ihn hinterlassen hat. Die Ausgabe: {neben}", file=sys.stderr)
        return ABGEBROCHEN
    gruende = []
    if code is None:
        gruende.append(f"Das Programm riss die Frist von {frist} s "
                       f"(TEAM_PROGRAMM_ROLLEN_FRIST) und wurde beendet.")
    nachher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    auf_vorher = _git("merge-base", "--is-ancestor", vorher, "HEAD",
                      cwd=wurzel).returncode == 0
    if not auf_vorher:
        gruende.append(f"HEAD ({nachher[:12]}) steht nicht mehr auf dem Stand vor "
                       f"dem Lauf ({vorher[:12]}) auf — das Programm hat die "
                       f"Geschichte umgeschrieben.")
    else:
        schmutz = schmutzige_pfade(wurzel, umgebung)
        if schmutz:
            notizen = _norm(umgebung.get("WERKBANK_NOTIZEN") or NOTIZEN_DEFAULT)
            hinweis = (f" — {notizen}/ gehört in die .gitignore (die Notizen der "
                       f"Werkbank)" if any(p.startswith(notizen + "/") for p in schmutz)
                       else "")
            gruende.append(f"Der Baum ist nach dem Programm nicht sauber "
                           f"({len(schmutz)} Pfad(e)): " + ", ".join(schmutz[:5])
                           + (" …" if len(schmutz) > 5 else "") + hinweis)
        r = _git("diff", "--name-only", vorher, "HEAD", cwd=wurzel)
        geaendert = [z.strip() for z in r.stdout.splitlines() if z.strip()]
        if zone:
            ausserhalb = [p for p in geaendert if not re.search(zone, p)]
            if ausserhalb:
                gruende.append(f"{name} {wie} hat ausserhalb seiner Zone committet "
                               f"({zone}): " + ", ".join(ausserhalb[:5])
                               + (" …" if len(ausserhalb) > 5 else "")
                               + " — nichts zurückgerollt, der Mensch entscheidet.")
        angefasst = sorted(abnahme_pfade(wurzel, vorher, plan_rel) & set(geaendert))
        if angefasst:
            gruende.append("Ein Commit des Programms ändert Abnahmetests des "
                           "Architekten (Quelle oder Ziel): "
                           + ", ".join(angefasst[:5])
                           + (" …" if len(angefasst) > 5 else ""))
        if code == 0 and rolle in ("frank", "axel") and nachher == vorher:
            gruende.append(f"Das Programm endete mit Exit 0, hat aber nichts "
                           f"committet — ohne Commit hat {name} kein Ergebnis.")
    # Welle S3: Was das Programm in diesem Lauf committet und protokolliert
    # hat — davor, damit ein lokal bestellter Lauf ueber OpenRouter nicht
    # quittiert (kein Weg wechselt von selbst).
    programm_commits = neue_commits(wurzel, vorher) if auf_vorher else []
    zeilen = protokoll_lesen(protokoll_pfad, protokoll_ab) if protokoll_pfad else []
    belege = fern_belegt(programm_commits, [d.get("modell") for d in zeilen])
    gruende += weg_gruende(weg, belege)
    status_nachher = status_lesen(wurzel, beutebuch, hm) if hm else None
    if (not gruende and code == 0 and rolle == "axel"
            and status_nachher == STATUS_AXEL):
        gruende.append("Das Programm endete mit Exit 0, der Fall steht aber weiter "
                       f"auf '{STATUS_AXEL}' — ohne Statuswechsel keine Akte.")
    satz = ""
    if gruende:
        ausgang = NICHT_QUITTIERT
    else:
        ausgang, satz = abbilden(rolle, code, status_nachher, weg)
        if (ausgang == AN_MENSCH and code == 7 and rolle in ("frank", "axel")
                and status_nachher != STATUS_MENSCH):
            ok, meldung = status_mensch_setzen(wurzel, beutebuch, hm, rolle, code)
            if ok:
                status_nachher = STATUS_MENSCH
                satz += " " + meldung
            else:
                ausgang = NICHT_QUITTIERT
                gruende.append(meldung)
    nachher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    commits = neue_commits(wurzel, vorher) if auf_vorher else []
    stand_gesetzt = False
    if rolle in SWEEPS and ausgang == ROLLE_OK:
        with open(os.path.join(wurzel, stand_datei), "w", encoding="utf-8",
                  newline="\n") as fh:
            fh.write(vorher + "\n")
        stand_gesetzt = True
    nutzung_t, token_t, modelle_t, usd = trailer_lesen(commits)
    nutzung_p, token_p, modelle_p, _fern_p = protokoll_token(zeilen)
    if token_p is not None:
        nutzung, token, modelle, quelle = nutzung_p, token_p, modelle_p, "protokoll"
        for modell, eintrag in nutzung.items():
            if modell in nutzung_t:
                eintrag["costUSD"] = nutzung_t[modell].get("costUSD", 0.0)
    else:
        nutzung, token, modelle = nutzung_t, token_t, modelle_t
        quelle = "trailer" if token_t is not None else None
    abdeckung = abdeckung_aus_ausgabe(neben) if rolle in SWEEPS else []
    an_max = [z for z in abdeckung if re.match(r"ABDECKUNG \d+: an Max\b", z)]
    letzte = letzte_zeilen(neben)
    erfolg = ausgang in (ROLLE_OK, AN_MENSCH)
    ergebnis = {
        "type": "result",
        "subtype": "success" if erfolg else "error",
        "is_error": not erfolg,
        "total_cost_usd": round(usd, 6) if usd is not None else 0,
        "duration_ms": int(sekunden * 1000),
        "num_turns": 0,
        "result": "\n".join(abdeckung + ([""] if abdeckung else []) + letzte),
        "team_rolle": rolle,
        "team_start": start_zeit,
        "team_weg": weg,
        "team_programm": {
            "befehl": ausgefuellt, "rolle": rolle, "plan": plan_rel,
            "von": von, "von_herkunft": herkunft, "hm": hm,
            "exit": code, "ausgang": ausgang, "frist_s": frist,
            "sekunden": round(sekunden, 1),
            "head_vorher": vorher, "head_nachher": nachher,
            "commits": [{"hash": h, "betreff": b} for h, b, _ in commits],
            "status_vorher": status_vorher, "status_nachher": status_nachher,
            "stand_gesetzt": stand_gesetzt, "an_max": an_max,
            "quittiert": not gruende, "gruende": gruende,
            "modell": ", ".join(modelle) or None, "token": token,
            "token_quelle": quelle, "ausgabe": os.path.basename(neben),
            "fern_belegt": belege,
            "usd_unbekannt": weg == "openrouter" and usd is None,
        },
    }
    if nutzung:
        ergebnis["modelUsage"] = nutzung
    _json_schreiben(log, ergebnis)
    if ausgang == NICHT_QUITTIERT:
        print(f"programmstufe.py: {name} {wie} ist NICHT quittiert ({MARKE_ROLLEN}) "
              f"— nichts zurückgerollt:", file=sys.stderr)
        for grund in gruende:
            print(f"  - {grund}", file=sys.stderr)
        if letzte:
            print(f"  Die letzten Zeilen des Programms ({neben}):", file=sys.stderr)
            for zeile in letzte:
                print(f"    | {zeile}", file=sys.stderr)
        return NICHT_QUITTIERT
    betrag = (f", {usd:.4f} USD" if usd is not None
              else ", Betrag unbekannt" if weg == "openrouter" else "")
    zeile = (f"{name} {wie}: Exit {code} des Programms, Ausgang {ausgang} — {satz} "
             f"({sekunden:.0f} s, {weg}{betrag}, {len(commits)} Commit(s); "
             f"{MARKE_ROLLEN})")
    print(zeile, file=sys.stdout if erfolg else sys.stderr)
    return ausgang


# --- Der Architekt ueber sein Programm (Verb `architekt`, Welle S4) --------------

VERBEN_ARCHITEKT = ("plan", "aushaertung", "abschluss")
PLATZ_ARCHITEKT = {"plan": "{auftrag}", "aushaertung": "{plan}", "abschluss": "{plan}"}
def auftrag_muster(plan_ordner="plans"):
    """<Plan-Ordner>/team-kaskade-<N>-<name>/auftrag.md — der Plan-Ordner aus
    TEAM_PLAN_ORDNER (Welle S5c; die Werkbank des Kits liest ihn dort)."""
    ordner = _norm(plan_ordner) or "plans"
    return re.compile(rf"^{re.escape(ordner)}/team-kaskade-(\d+)-[A-Za-z0-9-]+/auftrag\.md$")


AUFTRAG_RE = auftrag_muster()
PLAN_NUMMER_RE = re.compile(r"(?:^|/)(?:team|ralph)-kaskade-(\d+)-[^/]*\.md$")


def _pruefsumme(pfad):
    try:
        with open(pfad, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


def baum_abbild(wurzel, umgebung):
    """{pfad: Pruefsumme, oder None fuer geloescht} fuer alles, was git im
    Arbeitsbaum als geaendert oder neu sieht — ohne Laufzeitartefakte und
    Ignoriertes. Zwei Abbilder um einen Lauf herum zeigen, was das Programm
    geschrieben hat, auch in einem Baum, der vorher nicht sauber war (der
    Plan liegt nach `plan` uncommittet, bis ihn jemand gegengelesen hat)."""
    laufzeit = umgebung.get("TEAM_GUARD_LAUFZEIT") or LAUFZEIT_OHNE_BIBLIOTHEK
    ignoriert = umgebung.get("TEAM_GUARD_IGNORIERT") or ""
    r = _git("status", "--porcelain", "-z", "--untracked-files=all", cwd=wurzel)
    abbild = {}
    if r.returncode != 0:
        return abbild
    teile = r.stdout.split("\0")
    i = 0
    while i < len(teile):
        eintrag = teile[i]
        i += 1
        if len(eintrag) < 4:
            continue
        art, pfad = eintrag[:2], eintrag[3:]
        if "R" in art or "C" in art:
            i += 1          # der alte Name folgt als eigenes Feld
        if re.search(laufzeit, pfad) or (ignoriert and re.search(ignoriert, pfad)):
            continue
        abbild[pfad] = _pruefsumme(os.path.join(wurzel, pfad))
    return abbild


def geschrieben_zwischen(vorher, nachher):
    """Die Pfade, die zwischen zwei Abbildern anders stehen — ein Pfad, der
    in einem fehlt, steht dort wie im HEAD."""
    fehlt = object()
    return sorted(p for p in set(vorher) | set(nachher)
                  if vorher.get(p, fehlt) != nachher.get(p, fehlt))


def architekt_zone(verb, geschrieben, plan_rel, kaskade, lag_schon):
    """Die Gruende, aus denen das, was das Programm geschrieben hat, nicht zu
    seinem Verb passt. `lag_schon(pfad)` sagt, ob ein Pfad vor dem Lauf da
    war. Die Werkbank schreibt bei `plan` den Plan und die Abnahmequellen
    (`<planstamm>/stufe-<N>/`), bei `aushaertung` die Startsequenz
    (`<planstamm>/sequenz.md`, seit Welle S33 daneben ihr Skript
    `sequenz.sh` oder `sequenz.ps1`, Kit-BL-460) und fehlende
    Abnahmequellen, bei `abschluss` das Abschluss-Doc und seine Fragen."""
    stamm = planstamm(plan_rel)
    stufen = re.compile(rf"^{re.escape(stamm)}/stufe-\d+/.")
    gruende = []
    if verb == "plan":
        zone = f"{plan_rel} und {stamm}/stufe-<N>/"
        aussen = [p for p in geschrieben if p != plan_rel and not stufen.match(p)]
    elif verb == "aushaertung":
        zone = (f"{stamm}/sequenz.md, ihr Skript (sequenz.sh, sequenz.ps1) und neue Abnahmequellen "
                f"unter {stamm}/stufe-<N>/")
        if plan_rel in geschrieben:
            gruende.append(f"Das Programm hat den Plan geändert ({plan_rel}) — die "
                           f"Aushärtung prüft ihn und ergänzt Abnahmetests; den "
                           f"Plan schreibt der Architekt.")
        quellen = [p for p in geschrieben if stufen.match(p) and lag_schon(p)]
        if quellen:
            gruende.append("Das Programm hat eine Abnahmequelle geändert, die schon "
                           "lag: " + ", ".join(quellen[:5])
                           + (" …" if len(quellen) > 5 else "")
                           + " — eine fehlende darf die Aushärtung schreiben, eine "
                           "vorhandene ist die Abnahme des Architekten.")
        sequenzen = tuple(f"{stamm}/{name}" for name in ("sequenz.md", "sequenz.sh", "sequenz.ps1"))
        aussen = [p for p in geschrieben if p != plan_rel and p not in sequenzen
                  and not stufen.match(p)]
    else:
        ordner = os.path.dirname(plan_rel)
        vorn = f"{ordner}/" if ordner else ""
        erlaubt = (f"{vorn}kaskade-{kaskade}-abschluss.md",
                   f"{vorn}kaskade-{kaskade}-abschluss-fragen.md")
        zone = " und ".join(erlaubt)
        aussen = [p for p in geschrieben if p not in erlaubt]
    if aussen:
        gruende.append(f"Das Programm hat ausserhalb seiner Zone geschrieben ({zone}): "
                       + ", ".join(aussen[:5]) + (" …" if len(aussen) > 5 else ""))
    return gruende


# Welle S98 (Kit-BL-691): Im Feld legte VSCodium 30 s nach dem Start von `plan`
# eine Datei mit seinen Einstellungen in die Wurzel. Der Plan endete gut, der
# Einstieg aber mit 47, und die Kaskade stand. Die Werkbank des Kits schreibt
# nur in ihre Zone, und die Tests laufen in Kopien; eine neue Datei an einem
# Ort, den kein Lauf und kein Test liest, stammt darum von einem anderen
# Programm oder vom Menschen. Was einen Bau oder einen Test aendern koennte
# (Code, Einstellungen, die Ordner des Projekts und des Kits), haelt wie bisher
# an, ebenso jede Aenderung an einer Datei, die schon da war.
WIRKT_AUF_LAEUFE = re.compile(
    r"\.(?:py|pyi|pth|sh|bash|ps1|psm1|cmd|bat|js|mjs|cjs|ts|html?|css|php|dart|sql|toml|ini|cfg|env|lock)$"
    r"|(?:^|/)(?:AGENTS\.md|CLAUDE[^/]*\.md|CHANGELOG\.md|\.git[^/]*|\.env[^/]*|\.mcp\.json|package(?:-lock)?\.json"
    r"|composer\.json|pubspec\.yaml|analysis_options\.yaml|\.ralph[^/]*|\.budget-ledger)$"
    r"|^(?:team|bash|pwsh|\.claude|\.cline[^/]*|\.github|android|web|lib|src|tests?)/", re.IGNORECASE)


def nebenher_entstanden(geschrieben, abbild, umgebung, plan_rel, lag_schon):
    """Die Pfade aus `geschrieben`, die neben dem Lauf entstanden und ihn nicht
    beruehren (Kit-BL-691): neu, noch da, ausserhalb der Ordner fuer Code, Tests
    und Plaene, und keine Datei, die ein Bau oder ein Test liest."""
    ordner = [os.path.dirname(plan_rel)] + [
        _norm(teil) for name in ("TEAM_PRODUKTIVCODE", "TEAM_TEST_ORDNER", "TEAM_PLAN_ORDNER")
        for teil in (umgebung.get(name) or "").split()]
    return [p for p in geschrieben
            if not lag_schon(p) and abbild.get(p) and not WIRKT_AUF_LAEUFE.search(p)
            and not any(o and p.startswith(f"{o}/") for o in ordner)]


def architekt_abbilden(verb, code, weg="lokal"):
    """(Ausgang, Satz) fuer den Exit des Programms — die Tabelle im Kopf.
    Gerufen nur, wenn der Lauf quittiert ist."""
    if code == 0:
        return ROLLE_OK, ""
    if code == ABGEBROCHEN:
        return ABGEBROCHEN, "Das Programm wurde abgebrochen (Exit 130)."
    if code == 4:
        ziel = "OpenRouter" if weg == "openrouter" else "das lokale Modell"
        return PAUSE, (f"Das Programm erreichte {ziel} nicht (Exit 4) — wie eine "
                       f"Pause: nichts zurückgerollt, der Stand bleibt.")
    if code in (2, 3):
        return BEDIENFEHLER, (f"Das Programm lehnte ab, bevor es das Modell fragte "
                              f"(Exit {code}, Grund darüber).")
    if code == 7:
        satz = {
            "plan": "Der Plan ist offen (Exit 7, die Meldung steht darüber) — an "
                    "den Menschen.",
            "aushaertung": "Die Aushärtung ist offen (Exit 7, ihre Meldung steht "
                           "darüber) — an den Menschen. Die Werkbank aus `Feld H` "
                           "verlangt dabei auch den Plan-Ordner in "
                           "TEAM_PLAN_ORDNER_BESTAND; die des Kits nicht (Welle S5c).",
            "abschluss": "Fragen offen (Exit 7, die Datei steht darüber) — an den "
                         "Menschen: beantworten, dann abschluss noch einmal.",
        }[verb]
        return AN_MENSCH, satz
    if code == 6:
        return FEHLVERSUCH, ("Die Antwort des Modells kam auch nach allen Versuchen "
                             "nicht in Form (Exit 6) — nichts zurückgerollt.")
    return FEHLVERSUCH, f"Das Programm endete mit Exit {code}."


def architekt_tokens(nutzung):
    """Token je Modell in der Form des Quellenfelds (`input`, `output`, ohne
    Nullen) — wie kosten.py tokens_kompakt sie aus `modelUsage` macht."""
    kompakt = {}
    for modell, eintrag in sorted(nutzung.items()):
        werte = {art: eintrag.get(feld, 0) for art, feld in
                 (("input", "inputTokens"), ("output", "outputTokens"))}
        werte = {art: n for art, n in werte.items() if n}
        if werte:
            kompakt[modell] = werte
    return kompakt


def architekt_buchen(ledger, kaskade, verb, weg, sekunden, tokens, notiz):
    """Bucht den Lauf sofort unter Kaskade N als Architektenzeile (Entscheid
    des Owners 2026-12-07): `auth` `lokal` mit 0 USD, ueber OpenRouter `api`
    mit unbekanntem Betrag; Weg, Sekunden und Token im Quellenfeld. Steht
    unter N schon eine Architektenzeile (die Sitzung von Claude), kommt der
    Lauf hinzu, mit ihrer Domaene. (ok, Satz)."""
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        import kosten
    except Exception as fehler:  # noqa: BLE001 — ohne kosten.py keine Buchung
        return False, f"kosten.py liess sich nicht laden ({fehler})"
    lauf = {"rolle": "architekt", "verb": verb, "weg": weg,
            "sekunden": round(sekunden, 1)}
    if weg == "openrouter":
        lauf["usd_unbekannt"] = True
    if tokens:
        lauf["tokens"] = tokens
    quelle = {"logs": 1, "laeufe": [lauf]}
    if tokens:
        quelle["tokens"] = tokens
    auth = "api" if weg == "openrouter" else "lokal"
    domaene = None
    # Alles, was den Ledger liest oder schreibt, steht im try: Das Programm ist
    # schon gelaufen, eine misslungene Buchung darf das Ergebnis nicht kosten.
    try:
        if os.path.exists(ledger):
            domaene = next((z["domaene"] for z in kosten.ledger_zeilen(ledger)
                            if z.get("kaskade") == kaskade
                            and z.get("rolle") == "architekt"), None)
        domaene = domaene or kosten.erlaubte_domaenen()[0]
        kosten.akteur_abschluss(0.0, domaene, kaskade, "architekt", auth,
                                notiz=notiz, pfad=ledger, bestand="addieren",
                                quelle=quelle)
    except Exception as fehler:  # noqa: BLE001 — der Ausgang bleibt, die Meldung sagt's
        return False, (str(fehler).splitlines() or [type(fehler).__name__])[0]
    summe = sum(sum(t.values()) for t in tokens.values())
    betrag = "0 USD, Betrag unbekannt" if weg == "openrouter" else "0 USD"
    return True, (f"Gebucht: Kaskade {kaskade}, Architektenzeile ({auth}, {betrag}, "
                  f"{sekunden:.0f} s, {summe} Token; Domäne {domaene}) in "
                  f"{os.path.basename(ledger)} — nicht committet: Die Buchung der "
                  f"Sitzung nimmt sie mit.")


def architekt_fahren(verb, befehl, log, frist, ziel=None, protokoll=None,
                     ledger=".budget-ledger", umgebung=None, konsole=None,
                     weg="lokal"):
    """Der Architekt ueber sein Programm (Welle S4): `plan`, `aushaertung`
    oder `abschluss`. Gibt den Ausgang zurueck — die Tabelle im Kopf, 47 oder
    2."""
    umgebung = os.environ if umgebung is None else umgebung
    if verb not in VERBEN_ARCHITEKT:
        return _fehler(f"architekt: unbekanntes Verb '{verb}' — bekannt sind "
                       f"{', '.join(VERBEN_ARCHITEKT)}.")
    if weg == "entfernt":
        return _fehler("--weg 'entfernt' ist beim Architekten Claude in der Sitzung "
                       "des Menschen — dieses Werkzeug faehrt nur sein Programm: "
                       f"{', '.join(WEGE)}.")
    if weg not in WEGE:
        return _fehler(f"--weg '{weg}' ist unbekannt — {', '.join(WEGE)}.")
    wie = weg_text(weg)
    oben = _git("rev-parse", "--show-toplevel")
    if oben.returncode != 0:
        return _rolle_vorab("kein Git-Arbeitsbaum.")
    wurzel = oben.stdout.strip()
    variable = f"TEAM_PROGRAMM_{verb.upper()}"
    platz = PLATZ_ARCHITEKT[verb]
    if not befehl.strip():
        return _rolle_vorab(f"Der Befehl ist leer — {variable} eintragen.")
    if platz not in befehl:
        return _rolle_vorab(f"{variable} traegt {platz} nicht — ohne Platzhalter "
                            f"arbeitete das Programm an etwas anderem, als das Kit "
                            f"bucht.")
    if not ziel:
        return _fehler(f"architekt {verb} braucht "
                       f"{'--auftrag' if verb == 'plan' else '--plan'}.")
    ziel_rel = plan_relativ(ziel, wurzel)
    if not os.path.isfile(os.path.join(wurzel, ziel_rel)):
        return _rolle_vorab(f"{'Der Auftrag' if verb == 'plan' else 'Der Plan'} "
                            f"{ziel_rel} fehlt.")
    if verb == "plan":
        # Die Werkbank des Kits liest den Plan-Ordner aus TEAM_PLAN_ORDNER (Welle
        # S5c); ein anderes Programm hat seine festen Pfade — fuer die Werkbank
        # aus `Feld H` plans/, und ein anderer Wert meldet sich unten.
        plaene = ((_norm(umgebung.get("TEAM_PLAN_ORDNER") or "") or "plans")
                  if ist_werkbank_des_kits(befehl) else "plans")
        treffer = auftrag_muster(plaene).match(ziel_rel)
        if not treffer:
            return _rolle_vorab(f"Der Auftrag {ziel_rel} liegt nicht unter "
                                f"{plaene}/team-kaskade-<N>-<name>/auftrag.md — nur dort "
                                f"liest ihn das Programm, und daneben schreibt es "
                                f"Plan und Abnahmetests.")
        plan_rel = ziel_rel[:-len("/auftrag.md")] + ".md"
    else:
        treffer = PLAN_NUMMER_RE.search(ziel_rel)
        if not treffer:
            return _rolle_vorab(f"Der Plan {ziel_rel} heisst nicht "
                                f"team-kaskade-<N>-<name>.md — ohne die Nummer wuesste "
                                f"das Kit nicht, unter welcher Kaskade es den Lauf "
                                f"bucht.")
        plan_rel = ziel_rel
    kaskade = treffer.group(1)
    befunde = feste_pfade_befunde(["architekt"], umgebung, wurzel,
                                  befehle={"architekt": befehl})
    if befunde:
        print(f"programmstufe.py: Der Architekt {wie} passt nicht zu den festen "
              f"Pfaden des Programms (die Werkbank des Kits, install --lokal, nimmt "
              f"sie aus der Konfiguration; ein anderes Programm hat seine "
              f"eigenen):", file=sys.stderr)
        for satz in befunde:
            print(f"  - {satz}", file=sys.stderr)
        return _rolle_vorab("Werte angleichen oder in der Sitzung von Claude planen "
                            "(TEAM_WEG_ARCHITEKT=entfernt).")
    programm_env, grund = programm_umgebung(weg, umgebung)
    if grund:
        return _rolle_vorab(f"{grund} (Welle S3)")
    ledger_pfad = ledger if os.path.isabs(ledger) else os.path.join(wurzel, ledger)
    vorher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    abbild_vorher = baum_abbild(wurzel, umgebung)
    ausgefuellt = befehl.replace(platz, _fuer_die_zeile(ziel_rel))
    start_zeit = _jetzt()
    stub = {"is_error": True, "result": "", "total_cost_usd": None,
            "team_versuch": "abgebrochen", "team_rolle": "architekt",
            "team_start": start_zeit, "team_weg": weg,
            "team_programm": {"befehl": ausgefuellt, "rolle": "architekt",
                              "verb": verb, "kaskade": kaskade}}
    try:
        os.makedirs(os.path.dirname(log) or ".", exist_ok=True)
        _json_schreiben(log, stub)
    except OSError as fehler:
        return _rolle_vorab(f"Der Stub liess sich nicht nach {log} schreiben "
                            f"({fehler}).")
    neben = (log[:-5] if log.endswith(".json") else log) + ".ausgabe"
    protokoll_pfad = os.path.join(wurzel, protokoll) if protokoll else None
    protokoll_ab = protokoll_groesse(protokoll_pfad) if protokoll_pfad else None
    print(f"Architekt {wie}: {verb} {ziel_rel} (Kaskade {kaskade}).", flush=True)
    if os.name != "nt":
        signal.signal(signal.SIGTERM, _bei_signal)
    try:
        code, sekunden, abgebrochen = programm_fahren(ausgefuellt, wurzel, frist,
                                                      neben, konsole,
                                                      env=programm_env)
    finally:
        if os.name != "nt":
            signal.signal(signal.SIGTERM, signal.SIG_DFL)
    zeilen = protokoll_lesen(protokoll_pfad, protokoll_ab) if protokoll_pfad else []
    nutzung, token, modelle, _fern = protokoll_token(zeilen)
    tokens = architekt_tokens(nutzung)
    notiz = f"Architekt {wie}: {verb} {ziel_rel}"
    if abgebrochen:
        # Auch ein abgebrochener Lauf hat das Modell beschaeftigt: gebucht wird
        # er trotzdem; das Log bleibt der Stub (Kit-BL-326).
        _ok, buchung = architekt_buchen(ledger_pfad, kaskade, verb, weg, sekunden,
                                        tokens, f"{notiz}, abgebrochen")
        print(f"programmstufe.py: abgebrochen — der Architekt {wie} ist nicht "
              f"quittiert. Der Stub bleibt in {log} (Kit-BL-326); der Baum steht, "
              f"wie das Programm ihn hinterlassen hat. Die Ausgabe: {neben}",
              file=sys.stderr)
        print(f"  {buchung}", file=sys.stderr)
        return ABGEBROCHEN
    gruende = []
    if code is None:
        gruende.append(f"Das Programm riss die Frist von {frist} s "
                       f"(TEAM_PROGRAMM_ROLLEN_FRIST) und wurde beendet.")
    nachher = _git("rev-parse", "HEAD", cwd=wurzel).stdout.strip()
    auf_vorher = _git("merge-base", "--is-ancestor", vorher, "HEAD",
                      cwd=wurzel).returncode == 0
    abbild_nachher = baum_abbild(wurzel, umgebung)
    geschrieben = geschrieben_zwischen(abbild_vorher, abbild_nachher)
    programm_commits = []
    if nachher != vorher:
        gruende.append(f"Das Programm hat committet ({vorher[:7]} → {nachher[:7]}) — "
                       f"die Programme des Architekten committen nicht: Was sie "
                       f"schreiben, liest erst Claude oder der Mensch gegen.")
        if auf_vorher:
            programm_commits = neue_commits(wurzel, vorher)
            r = _git("diff", "--name-only", vorher, "HEAD", cwd=wurzel)
            geschrieben = sorted(set(geschrieben)
                                 | {z.strip() for z in r.stdout.splitlines() if z.strip()})

    def lag_schon(pfad):
        if pfad in abbild_vorher:
            return abbild_vorher[pfad] is not None
        return bool(vorher) and _git("cat-file", "-e", f"{vorher}:{pfad}",
                                     cwd=wurzel).returncode == 0

    nebenher = (nebenher_entstanden(geschrieben, abbild_nachher, umgebung, plan_rel, lag_schon)
                if ist_werkbank_des_kits(befehl) else [])
    geschrieben = [p for p in geschrieben if p not in nebenher]
    gruende += architekt_zone(verb, geschrieben, plan_rel, kaskade, lag_schon)
    if code == 0 and verb == "plan" and plan_rel not in geschrieben:
        gruende.append(f"Das Programm endete mit Exit 0, aber unter {plan_rel} liegt "
                       f"kein Plan aus diesem Lauf.")
    belege = fern_belegt(programm_commits, [d.get("modell") for d in zeilen])
    gruende += weg_gruende(weg, belege)
    satz = ""
    if gruende:
        ausgang = NICHT_QUITTIERT
    else:
        ausgang, satz = architekt_abbilden(verb, code, weg)
    gebucht, buchung = architekt_buchen(
        ledger_pfad, kaskade, verb, weg, sekunden, tokens,
        f"{notiz}, Exit {code if code is not None else 'Frist'}")
    letzte = letzte_zeilen(neben)
    erfolg = ausgang in (ROLLE_OK, AN_MENSCH)
    ergebnis = {
        "type": "result",
        "subtype": "success" if erfolg else "error",
        "is_error": not erfolg,
        "total_cost_usd": 0,
        "duration_ms": int(sekunden * 1000),
        "num_turns": 0,
        "result": "\n".join(letzte),
        "team_rolle": "architekt",
        "team_start": start_zeit,
        "team_weg": weg,
        "team_programm": {
            "befehl": ausgefuellt, "rolle": "architekt", "verb": verb,
            "kaskade": kaskade, "ziel": ziel_rel, "plan": plan_rel,
            "exit": code, "ausgang": ausgang, "frist_s": frist,
            "sekunden": round(sekunden, 1),
            "head_vorher": vorher, "head_nachher": nachher,
            "geschrieben": geschrieben, "nebenher": nebenher,
            "quittiert": not gruende, "gruende": gruende,
            "modell": ", ".join(modelle) or None, "token": token,
            "token_quelle": "protokoll" if token is not None else None,
            "ausgabe": os.path.basename(neben), "fern_belegt": belege,
            "usd_unbekannt": weg == "openrouter",
            "gebucht": gebucht,
        },
    }
    if nutzung:
        ergebnis["modelUsage"] = nutzung
    _json_schreiben(log, ergebnis)
    buchungszeile = (buchung if gebucht else
                     f"NICHT gebucht ({buchung}) — von Hand nachtragen: team-status "
                     f"--akteur-abschluss architekt {'api' if weg == 'openrouter' else 'lokal'} "
                     f"0 <domaene> \"{notiz}\" --kaskade {kaskade} --addieren")
    # Bestellt OpenRouter, ohne dass das Programm es belegt: nur ein Hinweis,
    # wie beim Bau (Welle S3). Ein Befehl mit `--lokal` etwa bleibt lokal —
    # in `Feld H` kennt `abschluss` keinen Weg ueber OpenRouter.
    fern_hinweis = (f"programmstufe.py: Bestellt war OpenRouter, das Programm nennt "
                    f"aber keinen Lauf über OpenRouter (kein Modell {FERN_PRAEFIX}… "
                    f"im Protokoll) — womöglich lief es lokal; gebucht ist der Lauf "
                    f"unter api, Betrag unbekannt (Welle S4)."
                    if weg == "openrouter" and not belege else "")
    if nebenher:
        print(f"Während des Laufs neu im Projekt, aber nicht von ihm: {', '.join(nebenher[:5])}"
              f"{' …' if len(nebenher) > 5 else ''}. Das war ein anderes Programm, etwa der "
              f"Editor, oder ein Mensch. Den Lauf hält es nicht an; vor dem Bau committen "
              f"oder in die .gitignore eintragen (Kit-BL-691).")
    if ausgang == NICHT_QUITTIERT:
        print(f"programmstufe.py: Der Architekt {wie} ({verb}) ist NICHT quittiert "
              f"({MARKE_ROLLEN}) — nichts zurückgerollt, der Mensch entscheidet:",
              file=sys.stderr)
        for grund in gruende:
            print(f"  - {grund}", file=sys.stderr)
        if letzte:
            print(f"  Die letzten Zeilen des Programms ({neben}):", file=sys.stderr)
            for zeile in letzte:
                print(f"    | {zeile}", file=sys.stderr)
        print(f"  {buchungszeile}", file=sys.stderr)
        return NICHT_QUITTIERT
    if ausgang == ROLLE_OK:
        neu = [p for p in geschrieben if p != plan_rel]
        if verb == "plan":
            print(f"Architekt {wie}: Plan geschrieben — {plan_rel} und "
                  f"{len(neu)} Abnahmequelle(n); nicht committet ({sekunden:.0f} s; "
                  f"{MARKE_ROLLEN}).")
            print("  Jetzt gegenlesen: je Stufe genau ein bauauftrag-Zaun, ein "
                  "fokus-Zaun, die Abnahmetests — dann architekt aushaertung "
                  f"{plan_rel}.")
        elif verb == "aushaertung":
            print(f"Architekt {wie}: Aushärtung fertig — geschrieben: "
                  f"{', '.join(geschrieben) or 'nichts'}; nicht committet "
                  f"({sekunden:.0f} s; {MARKE_ROLLEN}).")
            print("  Gegenlesen, dann Plan, Abnahmetests und Startsequenz "
                  "committen und die Planungssitzung buchen.")
        else:
            print(f"Architekt {wie}: Abschluss geschrieben — "
                  f"{', '.join(geschrieben) or 'nichts'}; nicht committet "
                  f"({sekunden:.0f} s; {MARKE_ROLLEN}).")
            print("  Gegenlesen und committen, dann die Sitzung buchen.")
        if fern_hinweis:
            print(fern_hinweis, file=sys.stderr)
        print(f"  {buchungszeile}", file=sys.stdout if gebucht else sys.stderr)
        return ausgang
    print(f"Architekt {wie} ({verb}): Exit {code} des Programms, Ausgang {ausgang} — "
          f"{satz} ({sekunden:.0f} s, {weg}; {MARKE_ROLLEN})", file=sys.stderr)
    if fern_hinweis:
        print(fern_hinweis, file=sys.stderr)
    print(f"  {buchungszeile}", file=sys.stderr)
    return ausgang


# --- Aufruf ----------------------------------------------------------------------

def _werte(rest, erlaubt):
    werte = dict(erlaubt)
    i = 0
    while i < len(rest):
        a = rest[i]
        if a not in werte:
            return None, _fehler(f"unbekannte Angabe '{a}' (--hilfe zeigt den Kopf).")
        if i + 1 >= len(rest):
            return None, _fehler(f"{a} braucht einen Wert.")
        werte[a] = rest[i + 1]
        i += 2
    return werte, None


def main(argv):
    if any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    if not argv:
        return _fehler("Aufruf: programmstufe.py fahren --plan P --stufe N "
                       "--befehl B --log DATEI [--frist S] (--hilfe zeigt den Kopf).")
    verb, rest = argv[0], argv[1:]
    if verb == "changelog":
        werte, rc = _werte(rest, {"--log": None, "--datei": None})
        if werte is None:
            return rc
        if not werte["--log"]:
            return _fehler("changelog braucht --log DATEI.")
        datei = werte["--datei"] or os.environ.get("TEAM_CHANGELOG") or "CHANGELOG.md"
        return changelog(werte["--log"], datei)
    if verb == "rolle":
        werte, rc = _werte(rest, {"--rolle": None, "--befehl": None, "--log": None,
                                  "--frist": str(FRIST_DEFAULT), "--plan": None,
                                  "--stand-datei": None, "--hm": None,
                                  "--zone": None, "--protokoll": None,
                                  "--weg": "lokal"})
        if werte is None:
            return rc
        fehlt = [k for k in ("--rolle", "--log") if not werte[k]]
        if werte["--befehl"] is None:
            fehlt.append("--befehl")
        if fehlt:
            return _fehler(f"rolle braucht {', '.join(fehlt)}.")
        try:
            frist = int(werte["--frist"] or FRIST_DEFAULT)
        except ValueError:
            return _fehler(f"--frist braucht eine Zahl in Sekunden, nicht "
                           f"'{werte['--frist']}'.")
        return rolle_fahren(werte["--rolle"], werte["--befehl"], werte["--log"],
                            max(frist, 1), plan=werte["--plan"],
                            stand_datei=werte["--stand-datei"], hm=werte["--hm"],
                            zone=werte["--zone"] or None,
                            protokoll=werte["--protokoll"] or None,
                            weg=werte["--weg"] or "lokal")
    if verb == "architekt":
        werte, rc = _werte(rest, {"--verb": None, "--befehl": None, "--log": None,
                                  "--frist": str(FRIST_DEFAULT), "--auftrag": None,
                                  "--plan": None, "--protokoll": None,
                                  "--ledger": None, "--weg": "lokal"})
        if werte is None:
            return rc
        fehlt = [k for k in ("--verb", "--log") if not werte[k]]
        if werte["--befehl"] is None:
            fehlt.append("--befehl")
        if fehlt:
            return _fehler(f"architekt braucht {', '.join(fehlt)}.")
        art = "--auftrag" if werte["--verb"] == "plan" else "--plan"
        falsch = "--plan" if art == "--auftrag" else "--auftrag"
        if werte["--verb"] in VERBEN_ARCHITEKT and werte[falsch]:
            return _fehler(f"architekt {werte['--verb']} nimmt {art}, nicht {falsch}.")
        try:
            frist = int(werte["--frist"] or FRIST_DEFAULT)
        except ValueError:
            return _fehler(f"--frist braucht eine Zahl in Sekunden, nicht "
                           f"'{werte['--frist']}'.")
        ledger = (werte["--ledger"] or os.environ.get("TEAM_LEDGER")
                  or ".budget-ledger")
        return architekt_fahren(werte["--verb"], werte["--befehl"], werte["--log"],
                                max(frist, 1), ziel=werte[art] or None,
                                protokoll=werte["--protokoll"] or None,
                                ledger=ledger, weg=werte["--weg"] or "lokal")
    if verb != "fahren":
        return _fehler(f"unbekanntes Verb '{verb}' — bekannt sind 'fahren', "
                       f"'changelog', 'rolle' und 'architekt' (--hilfe zeigt den "
                       f"Kopf).")
    werte, rc = _werte(rest, {"--plan": None, "--stufe": None, "--befehl": None,
                              "--log": None, "--frist": str(FRIST_DEFAULT),
                              "--weg": "lokal"})
    if werte is None:
        return rc
    fehlt = [k for k in ("--plan", "--stufe", "--log") if not werte[k]]
    if werte["--befehl"] is None:
        fehlt.append("--befehl")
    if fehlt:
        return _fehler(f"fahren braucht {', '.join(fehlt)}.")
    try:
        stufe = int(werte["--stufe"])
    except ValueError:
        return _fehler(f"--stufe braucht eine Zahl, nicht '{werte['--stufe']}'.")
    try:
        frist = int(werte["--frist"] or FRIST_DEFAULT)
    except ValueError:
        return _fehler(f"--frist braucht eine Zahl in Sekunden, nicht "
                       f"'{werte['--frist']}'.")
    return fahren(werte["--plan"], stufe, werte["--befehl"], werte["--log"],
                  max(frist, 1), weg=werte["--weg"] or "lokal")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
