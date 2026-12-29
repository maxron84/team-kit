#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteilter Zustandscode, bewusst nicht portiert)
"""Zentrale Kosten-Summierung fuer die T.E.A.M.-Skripte (siehe CLAUDE.md,
Anhang A). Wird von team/lib.sh (team_kosten_summe/team_kosten_split/
team_ledger_summe) aufgerufen, um die frueher doppelt/dreifach gepflegte
Python-Summierung aus vollautomatik.sh und team-status.sh zu buendeln.

Nutzung:
    kosten.py summe [--split] [--since EPOCH] DIR...
                                        Summe total_cost_usd ueber *.json in
                                        den angegebenen Log-Ordnern. Mit
                                        --split getrennt nach "abo<TAB>api"
                                        (api = Dateiname enthaelt
                                        "-api-fallback", siehe team_claude
                                        in team/lib.sh). Mit --since EPOCH nur
                                        Logs, deren mtime >= EPOCH ist (Kosten
                                        EINES Laufs statt lebenslang — Basis der
                                        Pro-Lauf-Deckel-Durchsetzung, BL-18).
    kosten.py ledger [PFAD] [--domaene <domaene>] [--rolle ROLLE]
              [--kaskade N] [--split] [--anzahl]
                                        Summe der usd-Spalte aus der
                                        committeten .budget-ledger (Default
                                        ".budget-ledger"; Kommentarzeilen "#"
                                        und Leerzeilen werden ignoriert).
                                        Zeilen im erweiterten 7-Feld-Schema
                                        (datum|kaskade|usd|auth|domaene|rolle|
                                        notiz, BL-29) koennen mit --domaene/
                                        --rolle gefiltert werden. Altzeilen im
                                        5-Feld-Schema (ohne domaene/rolle)
                                        zaehlen bei einem gesetzten Filter
                                        NIE mit — sie sind "unzugeordnet".
                                        --kaskade filtert zusaetzlich auf eine
                                        einzelne Kaskaden-Nummer (Feld 2, in
                                        JEDEM Schema vorhanden) — genutzt von
                                        team-status.sh, um zu erkennen, ob fuer
                                        die aktive Kaskade bereits eine echte
                                        Architekt-Zeile (Stufe 43) vorliegt.
                                        --split gibt statt der Summe die
                                        usd-Spalte nach auth-Bucket getrennt
                                        aus: "abo<TAB>api<TAB>gemischt"
                                        (BL-17-Restpunkt/BL-29-"1b", Kaskade
                                        16/Stufe 53). Bucket-Regel: auth=="abo"
                                        -> abo, auth=="api" -> api, JEDER
                                        andere Wert (v. a. "abo/api", aber
                                        auch unbekannte/leere/Altzeilen-Werte)
                                        -> gemischt. Es gilt immer
                                        abo+api+gemischt == Summe ohne --split
                                        (kein geratener Split). Kombinierbar
                                        mit --domaene/--rolle/--kaskade.
                                        --anzahl gibt statt der Summe die
                                        ANZAHL der (gefilterten) Treffer aus
                                        (HM-46): eine echte Zeile mit usd=0
                                        ist am Summenwert "0.0000" NICHT von
                                        "kein Treffer" zu unterscheiden — nur
                                        die Trefferanzahl beantwortet
                                        "existiert eine Zeile?" zuverlaessig.
    kosten.py verweigert LOG --ordner ORDNER...
                                        BL-292: abgelehnte Schreibversuche
                                        IM erlaubten Bereich aus dem Log
                                        einer Rolle (permission_denials).
                                        Exit 3 = es gibt welche.
    kosten.py lesen-verweigert LOG      BL-319: die uebrigen abgelehnten
                                        Aufrufe (Lesebefehle in der Shell,
                                        Read, Grep, Glob) — ein Hinweis zum
                                        Gegenlesen der Abdeckung. Exit 0.
    kosten.py abdeckung [DIR...] [--since EPOCH]
                                        BL-299: die Abdeckungszeilen
                                        (`ABDECKUNG <Nr>: …`) aus dem result
                                        der Sweep-Logs, fuer den Bericht.
                                        BL-319: „nicht"/„teilweise geprueft"
                                        hervorgehoben, abgelehnte Lesebefehle
                                        daneben.
    kosten.py fallbacks [DIR...] [--since EPOCH]
                                        BL-316: je API-Fallback eines Laufs
                                        Aufruf, Grund und API-Betrag — fuer
                                        den Abschlussbericht.
    kosten.py fehlergrund LOG           BL-316: "anmeldung",
                                        "schutzregeln[ <kategorie>]" oder
                                        nichts — der Grund eines
                                        gescheiterten Aufrufs (fuer lib.sh).
    kosten.py normalisieren ROHSTROM LOG [--rolle R]
                                        BL-337: der Abschlussschritt des
                                        CLI-Aufrufs — aus der Ausgabe der CLI
                                        (stream-json, Array oder Einzelobjekt)
                                        das EINE Ergebnisobjekt nach LOG:
                                        kumulative Felder aus dem letzten
                                        Ergebnis, Turns summiert, jedes
                                        Ergebnis in `team_ergebnisse`. Exit 3 =
                                        kein Ergebnis (LOG geleert).
    kosten.py modelle [DIR...] [--cli BEFEHL]
                                        BL-264: je Rolle das Modell, das
                                        die Logs in DIR tragen (Default
                                        .ralph-logs .team-logs), und eine
                                        WARNUNG, wenn die Preistabelle eine
                                        neuere Version derselben Familie
                                        kennt. Mit --cli die Version der
                                        CLI des Loops neben der IDE-
                                        gebuendelten. Exit 3 = Warnung.
    kosten.py turns [DIR...]            Turn-Profil der Laeufe in DIR
                                        (Default ".ralph-logs"): Anzahl,
                                        Schnitt und je Lauf Turns plus Kosten
                                        (BL-37c). Die Diagnose, ob der
                                        Stufenschnitt stimmte — viele kurze
                                        Turns heissen Nacharbeit, wenige lange
                                        Urteilsarbeit.
    kosten.py ledger-pruefen [--pfad P] [--kaskade N]
                                        Haelt den committeten Ledger gegen die
                                        Rohlogs und meldet, was sich nicht
                                        deckt. Die Gegenprobe VOR dem Buchen —
                                        ohne Rohlog schweigt sie (BL-13). Mit
                                        --kaskade N prueft sie die
                                        Vollstaendigkeit nur dieser Kaskade
                                        (BL-380).
    kosten.py sitzung-messen (--projekt PFAD [--alle] | TRANSKRIPT...)
                                        Misst die Kosten EINER interaktiven
                                        Sitzung aus ihrem Transkript (BL-141) —
                                        der Weg, den das Architekten-Briefing
                                        verlangt. Eicht sich vorher an den
                                        abgerechneten Laeufen des Projekts und
                                        sagt es, wenn die Preistabelle nicht
                                        mehr traegt. --projekt waehlt das
                                        zuletzt geaenderte Transkript der
                                        Ablage und warnt, wenn das ein
                                        ROLLEN-Lauf ist (BL-251). Die
                                        Transkripte der Subagenten einer
                                        Sitzung zaehlen mit (BL-305).
                                        --von/--bis messen ein Zeitfenster
                                        (BL-279). Steht aus dem Transkript
                                        schon etwas im Ledger, nennt es das
                                        und druckt nur den ZUWACHS seither
                                        als Buchungszeile (BL-252, BL-298).
                                        Exit 2 = nicht buchen (ungeeicht,
                                        oder Token eines Modells ohne
                                        Preis); dann steht keine
                                        Buchungszeile da (BL-334, BL-371).
                                        Hilfe je Verb: kosten.py <verb>
                                        --hilfe (BL-329).
    kosten.py sitzungen-pruefen [--projekt PFAD] [--ledger P] [--seit ZEIT]
              [--kaskade N]
                                        BL-279/BL-193: haelt jede Sitzung der
                                        Transkript-Ablage (Rollen-Laeufe
                                        ausgenommen) gegen das Ledger —
                                        NICHT gebucht, nach der Buchung
                                        weitergelaufen (Zuwachs), gebucht.
                                        Fenster: ab dem Tag vor der aeltesten
                                        Ledger-Zeile. Exit 3 = Luecke.
                                        "Laeuft noch" ist nur die Sitzung,
                                        deren Kennung in
                                        CLAUDE_CODE_SESSION_ID steht (ohne
                                        sie: die juengste, 15 Minuten, nur
                                        bei CLAUDECODE=1; BL-332). Mit
                                        --kaskade N: Steht die JUENGSTE
                                        Sitzung in einer Architekten-Zeile
                                        fuer Kaskade N? Ohne Ausnahme, ein
                                        Zuwachs zaehlt nicht — der Riegel
                                        vor dem Commit der
                                        Scharfschalt-Sequenz.
    kosten.py architekt-schaetzung --since REF [--repo DIR] [PFAD...]
                                        A2-Live-Schaetzung (BL-28, Kaskade 13/
                                        Stufe 42) fuer die Architekt-Rolle, die
                                        (anders als Ralph/Frank/Axel/Harry/Marv)
                                        nicht ueber team_claude laeuft und daher
                                        keine total_cost_usd-JSONs schreibt.
                                        Proxy: Zeilen-Churn (git diff --numstat
                                        REF..HEAD) ueber PFAD... (Default
                                        "plans" "CLAUDE.md") mal Eichfaktor
                                        ARCHITEKT_USD_PRO_CHURN_ZEILE. Bewusst
                                        eine GROBE Groessenordnung, kein exakter
                                        Wert (siehe Stufe 43: A1 ersetzt sie
                                        beim Kaskaden-Abschluss durch den
                                        echten Konsolenwert). --repo zeigt auf
                                        ein anderes Arbeitsverzeichnis (Tests).
    kosten.py architekt-abschluss --usd USD --domaene <domaene>
              [--auth abo|api] [--kaskade N] [--notiz TEXT] [--pfad PFAD]
              [--repo DIR]
                                        A1-Ersetzung (BL-28, Kaskade 13/
                                        Stufe 43): haengt die ECHTE
                                        Architekt-Ledger-Zeile an
                                        (rolle=architekt, auth VORBELEGT mit
                                        abo — BL-143) fuer die Kaskade, die
                                        der Stakeholder aus der Anthropic-
                                        Konsole abliest. Ohne --kaskade wird
                                        die Nummer aus .ralph-plan abgeleitet
                                        (Muster "ralph-kaskade-<N>-..."). Ein
                                        zweiter Aufruf fuer dieselbe Kaskade
                                        ERSETZT die vorhandene Architekt-Zeile
                                        dieser Kaskade statt sie zu
                                        verdoppeln — Schaetzung (A2, nie
                                        persistiert) und echter Wert zaehlen
                                        so nie doppelt. USD wird validiert
                                        (endliche, nicht-negative Zahl); bei
                                        ungueltiger Eingabe bricht das Tool
                                        sauber ab, OHNE die Ledger zu
                                        veraendern (Lehre aus BL-23/HM-17:
                                        keine rohe Interpolation). Duenner
                                        Alias auf akteur-abschluss mit
                                        --rolle architekt vorbelegt (BL-33,
                                        Stufe 50).

                                        BL-143: --auth war hier FEST "api"
                                        und buchte damit gegen die eigene
                                        Regel ("keine Rolle ist mehr fest
                                        api"); im Feld landeten 16,3990 USD
                                        Abo-Gegenwert in der Zeile "real via
                                        API abgerechnet". Jetzt vorbelegt mit
                                        "abo" und ueberschreibbar, fuer den
                                        Architekten, der wirklich ueber einen
                                        API-Key gearbeitet hat. Die
                                        Erfolgsmeldung NENNT die Achse —
                                        ohne sie liest sich ein Fehlgriff
                                        nicht.
    kosten.py akteur-abschluss --usd USD --domaene <domaene>
              --rolle ROLLE --auth abo|api
              [--kaskade N] [--notiz TEXT] [--pfad PFAD] [--repo DIR]
              [--transkript KENNUNG|PFAD [--von ZEIT] [--bis ZEIT]]
                                        BL-247/BL-252: Mit --transkript misst
                                        die Buchung das Fenster nach und legt
                                        Kennung, Fenster und Token je Modell
                                        im achten Feld der Zeile ab; ein
                                        Fenster, das sich mit einer frueheren
                                        Buchung desselben Transkripts
                                        ueberschneidet, bricht ab (BL-116).
                                        Rollen-agnostische A1-Ersetzung
                                        (BL-33, Kaskade 15/Stufe 50): wie
                                        architekt-abschluss, aber fuer JEDE
                                        interaktiv (ausserhalb team_claude)
                                        arbeitende Rolle, die selbst keine
                                        total_cost_usd-JSONs schreibt (z. B.
                                        Frank im Abomodus). --rolle und
                                        --auth sind Pflicht. Ersetzt bei
                                        einem zweiten Aufruf NUR die Zeile
                                        DERSELBEN Rolle DERSELBEN Kaskade —
                                        Zeilen anderer Rollen der gleichen
                                        Kaskade (z. B. Architekt) bleiben
                                        unangetastet. A2-Live-Schaetzung
                                        bleibt bewusst architekt-spezifisch.
    kosten.py rollen-abschluss --kaskade N --domaene <domaene>
              [--notiz TEXT] [--logs DIR...] [--pfad PFAD] [--repo DIR]
              [--archivieren] [--trotzdem] [--auch-aeltere]
              [--auch-neuere]
                                        Kaskadenscharfe Rollenkosten
                                        (BL-17-Restpunkt/BL-29-"1b", Kaskade
                                        16/Stufe 54): summiert die .team-logs
                                        (Default; --logs uebersteuerbar fuer
                                        Tests) abo/api-getrennt und haengt
                                        EINE rolle=roles-Zeile fuer die
                                        angegebene Kaskade an (usd=abo+api,
                                        auth="abo"/"api"/"abo/api" je nach
                                        Split; Kaskadenschaerfe schlaegt
                                        Abo/API-Schaerfe je Rollenzeile,
                                        Stakeholder-Entscheid). Steht fuer
                                        die Kaskade schon eine roles-Zeile,
                                        BRICHT der Aufruf AB und nennt Alt-,
                                        Neu- und Summenwert (BL-5) —
                                        --addieren bucht den Nachlauf dazu,
                                        --ersetzen korrigiert eine falsche
                                        Altzeile. Zeilen anderer Rollen
                                        (ralph/architekt/…) bleiben immer
                                        unangetastet. Mit --archivieren
                                        verschiebt rollen-abschluss NACH
                                        erfolgreicher Ledgerzeile EXAKT die
                                        gezaehlten .team-logs/*.json nach
                                        .team-logs/archiv/ — atomar im selben
                                        Prozess, kein Zwei-Schritt-Race mehr
                                        zwischen Zaehlung und Archivierung
                                        (HM-39/AX-4). Ohne das Flag (Default,
                                        z. B. reine Test-/Auswertungslaeufe)
                                        wird nichts verschoben. Nur die
                                        team-status.sh-Oberflaeche
                                        (--rollen-abschluss) setzt das Flag.
                                        Nur manueller Kaskaden-Abschluss,
                                        laeuft NICHT in vollautomatik.sh.

                                        ZWEI RIEGEL VOR DEM BUCHEN, beide mit
                                        benannter Uebersteuerung, beide mit
                                        Exit 1 statt einer stillen Zeile:
                                        --kaskade N wird gegen die Nummer aus
                                        .ralph-plan gehalten (BL-220,
                                        Uebersteuerung --trotzdem; benannte
                                        Kaskaden wie `vor-10` sind davon nie
                                        betroffen), und Logs, die AELTER sind
                                        als der Beginn der Kaskade, brechen
                                        den Aufruf ab, statt still fremde
                                        Kosten unter dieser Nummer zu buchen
                                        und die Belege wegzuarchivieren
                                        (BL-221, Uebersteuerung
                                        --auch-aeltere). Dazu die
                                        Spiegelregel: Logs, die JUENGER sind
                                        als das Ende des Fensters, brechen den
                                        Aufruf ebenso ab (BL-266,
                                        Uebersteuerung --auch-neuere). Das
                                        Ende ist bei `vor-N` der Beginn der
                                        Kaskade N, bei einer Kaskade N der
                                        Beginn von N+1 — ohne den Riegel
                                        buchte `vor-N` immer den GESAMTEN
                                        unarchivierten Bestand, und ein
                                        nachgeholter Closeout die Logs der
                                        naechsten Kaskade gleich mit.
    kosten.py ralph-abschluss  … (Argumente wie rollen-abschluss)
                                        BL-4: identischer Mechanismus fuer
                                        Ralphs BAUKOSTEN — Quelle .ralph-logs
                                        statt .team-logs, Zielzeile
                                        rolle=ralph statt roles. Bis dahin
                                        landeten Ralphs Kosten in KEINER
                                        Ledger-Zeile: --rollen-abschluss
                                        ledgert per Definition nur .team-logs,
                                        und der Bash-Helfer
                                        team_logs_archivieren() hatte im
                                        ganzen Kit keinen Aufrufer. Weil
                                        .ralph-logs/ per .gitignore nicht ins
                                        Git geht, verlor ein frischer Clone
                                        die gesamte Bau-Kostenhistorie —
                                        genau das, wogegen die Ledger gebaut
                                        wurde (im Feld: 2,1621 von 9,4204
                                        USD). Bewusst ein eigener Verb mit
                                        eigener Zeile statt einer Sammelzeile:
                                        Die Trennung Bau <-> Sweep/Fix ist die
                                        Kennzahl, an der das Fehlen ueberhaupt
                                        auffiel. Die EINE Bedienhandlung
                                        stellt team-status.sh
                                        --rollen-abschluss her, das beide
                                        Verben nacheinander aufruft.
"""
import contextlib
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date, datetime, timedelta, timezone

# BL-133: Die AUSGABE dieses Werkzeugs ist UTF-8 — unabhaengig von der Locale
# des Wirts.
#
# Gelesen und geschrieben wird hier ueberall mit ausdruecklichem
# `encoding="utf-8"` (BL-113, BL-129). Fuer stdout/stderr galt weiter Pythons
# Default, und der ist unter Windows die ANSI-Codepage der Maschine — auf einem
# deutschen System cp1252. Ein "an Frank uebergeben" verliess das Werkzeug
# damit als cp1252-Bytes; jeder Aufrufer im Kit liest UTF-8 und bekam an der
# Stelle des Umlauts ein Ersatzzeichen. Der Vergleich mit dem Statuswert aus
# dem Beutebuch schlug dann fehl, und `frank.sh` meldete "Kein Fund mit Status
# 'an Frank uebergeben'" — vor einem Beutebuch, in dem genau der stand.
#
# Warum hier und nicht per PYTHONIOENCODING: Das muesste jeder Aufrufer setzen
# (lib.sh, lib.psm1, die Entrypoints, der Harnisch, der Mensch auf der
# Kommandozeile). Eine Zusicherung, die an fuenf Stellen wiederholt werden
# muss, ist eine, die eine Stelle vergisst.
for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        # Ein umgelenkter Strom (pytest-capture) ist kein TextIOWrapper. Er
        # ist dann auch nicht das Problem, gegen das dieser Block steht.
        pass

# Dateisperren sind das EINZIGE plattformabhaengige Stueck dieser Datei
# (BL-125). `fcntl` gibt es unter Windows nicht, `msvcrt` nicht unter Linux.
# Ein UNGESCHUETZTES `import fcntl` auf Modulebene macht dabei nicht nur die
# Sperre unbrauchbar, sondern die GANZE Datei: Unter Windows scheiterte damit
# jeder Import von kosten.py — also jeder Kostenpfad der pwsh-Bahn
# (--akteur-abschluss, --rollen-abschluss, --ralph-abschluss) und die
# Sammlung von 21 Testdateien, die kosten.py importieren. Ein Modul, das ein
# Betriebssystem nicht laden kann, faellt am lautesten und an der am
# wenigsten aussagekraeftigen Stelle: beim Programmstart.
#
# Deshalb werden beide Module WEICH geladen, und die Entscheidung faellt
# erst dort, wo wirklich gesperrt wird (_lock_belegen). Fehlt beides, ist
# das ein benannter Fehler an der richtigen Stelle — und es wird bewusst
# NICHTS ungesichert geschrieben (HM-48).
try:
    import fcntl  # POSIX
except ModuleNotFoundError:  # pragma: no cover - plattformabhaengig
    fcntl = None
try:
    import msvcrt  # Windows
except ModuleNotFoundError:  # pragma: no cover - plattformabhaengig
    msvcrt = None

# Eichfaktor (BL-28, Kaskade 13/Stufe 42). Grundlage: die Architekten-Session
# vom 2026-07-12 (Kaskade-12-Aushaertung + Budget-Modell-Doku +
# Kaskade-13-Aushaertung, Commits 06c2fe9..0c842fb) kostete laut
# Anthropic-Konsole ~16 USD. Der Zeilen-Churn derselben Commits ueber
# plans/** + CLAUDE.md (git diff --numstat 06c2fe9^..0c842fb -- plans/
# CLAUDE.md) ergab 1045 Zeilen (74+18 CLAUDE.md, 4+3 plans/backlog.md, 77+0
# plans/beutebuch.md, 292+0 plans/ermittlungsakten/AX-3.md, 212+0
# plans/ralph-kaskade-12-auth-startwarnung.md, 199+0
# plans/ralph-kaskade-13-architekt-kosten.md, 166+0 plans/roadmap-skizzen.md).
# Faktor = 16 USD / 1045 Zeilen. Bewusst grobe Groessenordnung, keine exakte
# Abrechnung (siehe Stufe 42/43 in plans/ralph-kaskade-13-architekt-kosten.md).
# --- Domaenen (projektdefiniert, T.E.A.M.-Starterkit) -------------------------
# Die Domaene trennt Produktarbeit von Team-Infrastrukturarbeit im Ledger.
# WELCHE Namen gelten, bestimmt das Projekt ueber TEAM_DOMAENEN in
# team.config.sh (Leer- oder Kommaliste) — das Werkzeug schreibt keine vor.
# Ohne Konfiguration gilt der neutrale Default unten. Bestehende Ledger-Zeilen
# mit anderen Domaenen bleiben LESBAR (die Validierung greift nur beim
# SCHREIBEN); wer sie weiter beschreiben will, traegt sie in TEAM_DOMAENEN ein.
DEFAULT_DOMAENEN = ("produkt", "team")


def erlaubte_domaenen():
    roh = os.environ.get("TEAM_DOMAENEN", "").replace(",", " ").split()
    return tuple(roh) if roh else DEFAULT_DOMAENEN


# --- Wo die Plandateien liegen und wie sie heissen (BL-209) -----------------
# Beides war hier verdrahtet: der Ordner als Literal "plans" und der Dateiname
# als Literal "ralph-kaskade-". Der Ordner ist aber ueber TEAM_PLAN_ORDNER
# konfigurierbar — in einem Projekt, das im Interview etwas anderes geantwortet
# hat, fand `kaskade_beginn` deshalb NIE eine Plandatei und gab None zurueck.
# Und None ist hier kein Fehler, sondern Schweigen: Der Zeitraum-Abgleich aus
# BL-45 und die P1b-Pruefung aus BL-27 haengen daran und hoeren beide still auf
# zu arbeiten. Ein Waechter, der nichts mehr sagt, ist von einem, der nichts
# findet, nicht zu unterscheiden.
#
# Der Praefix ist die zweite Haelfte: BL-202 will die Plandateien kuenftig
# `team-kaskade-N-<thema>.md` nennen, weil sie das ganze Team binden. Der
# Eintrag nimmt an, es haenge keine Mechanik daran — hier haengt welche. Beide
# Formen duerfen deshalb NEBENEINANDER bestehen; Bestandsprojekte behalten ihre
# Namen, neue bekommen den neuen, und dieses Werkzeug findet beide.
PLAN_PRAEFIXE = ("team-kaskade-", "ralph-kaskade-")


def plan_ordner():
    """Der konfigurierte Planordner, mit `plans` als Auslieferungswert.

    Gelesen aus der Umgebung, wie TEAM_DOMAENEN daneben — beide
    `team.config.*` exportieren ihn dafuer ausdruecklich.
    """
    roh = os.environ.get("TEAM_PLAN_ORDNER", "").strip().rstrip("/")
    return roh or "plans"


def pruefe_domaene(domaene):
    """Wirft ValueError, wenn die Domaene nicht konfiguriert ist."""
    erlaubt = erlaubte_domaenen()
    if domaene not in erlaubt:
        raise ValueError(
            f"domaene muss eine von {'/'.join(erlaubt)} sein, nicht "
            f"'{domaene}' (konfigurierbar ueber TEAM_DOMAENEN in team.config.sh)")


def domaenen_hinweis():
    return "|".join(erlaubte_domaenen())


ARCHITEKT_USD_PRO_CHURN_ZEILE = 16.0 / 1045
# Dateien, in die anderswo geloeschte Zeilen nur UMZIEHEN (BL-32).
_IST_ARCHIVDATEI = re.compile(r"(^|/)[^/]*archiv[^/]*\.md$", re.I)


def team_log_dateien(dirs, since=None):
    """Liefert die *.json-Kandidatendateien aus dirs EINMAL als Liste (nicht-
    rekursiver glob, wie log_kosten() es bisher inline machte). Basis fuer den
    HM-39/AX-4-Fix: Zaehlen und Archivieren muessen dieselbe, einmal
    geglobbte Liste S1 verwenden statt zweier getrennter Snapshots zu
    unterschiedlichen Zeitpunkten (Race, siehe rollen-abschluss unten)."""
    files = []
    for d in dirs:
        for datei in glob.glob(os.path.join(d, "*.json")):
            if since is not None:
                try:
                    if os.path.getmtime(datei) < since:
                        continue
                except OSError:
                    continue
            files.append(datei)
    return files


# Zettel, die einen bezahlten Aufruf belegen, aber keine Kosten: der
# Ersatzzettel nach einem unlesbaren Log (BL-46) und der Stub, den der
# CLI-Aufruf VOR dem Start schreibt und erst sein Ende ersetzt (BL-326). Steht
# der Stub noch, kam der Aufruf nicht zu Ende. Fuer beide gilt: Kosten
# UNBEKANNT, nie 0.0 -- nicht schaetzen, sichtbar machen.
VERSUCH_OHNE_BELEG = ("verworfen", "abgebrochen")


def _datei_kosten(datei):
    """Liest total_cost_usd aus EINER Datei. Gibt (kosten, ok) zurueck --
    ok=False bei jedem Parse-Fehler (abgeschnittenes/kaputtes JSON, leere
    Datei, defektes Encoding, unerwartetes Schema). HM-41: vorher trug eine
    nicht-parsebare Datei STILL 0.0 zur Summe bei und war von einer echten
    $0-Datei nicht mehr unterscheidbar -- Aufrufer, die wissen muessen,
    WELCHE Dateien tatsaechlich gezaehlt wurden (z. B. um nur diese zu
    archivieren), brauchen dafuer dieses ok-Flag.
    HM-44: ein negativer oder nicht-endlicher Wert (NaN/Infinity -- JSON
    erlaubt beides ueber Pythons json-Modul) gilt EBENFALLS als ok=False,
    genau wie ein Parse-Fehler -- sonst saldiert eine einzelne manipulierte
    oder korrumpierte Datei echte Kosten aus anderen Dateien unbemerkt weg,
    solange die GESAMTSUMME am Ende nicht-negativ bleibt. Die Pruefung
    gehoert auf die Ebene der einzelnen Datei, nicht erst auf die fertige
    Summe (dort wird sie in rollen_abschluss()/akteur_abschluss() geprueft,
    aber die ungeprueften Aufrufer team_kosten_summe/-split/-seit sehen sie
    nie).
    BL-46: Ein ERSATZZETTEL (team_versuch == "verworfen", geschrieben von
    team_versuch_sichern in lib.sh, wenn ein Aufruf ein 0-Byte-Log
    hinterlaesst) traegt total_cost_usd = null. Er zaehlt NICHT als 0.0 mit --
    genau diese stille Null war der Fund: 47 Minuten Laufzeit fielen aus
    jeder Summe heraus und die Stufe erschien als die billigste der Kaskade,
    obwohl sie als teuerste angesetzt war. ok=False heisst hier "Kosten
    unbekannt", nicht "kaputt"; wer beides unterscheiden muss, fragt
    _ist_verworfener_versuch().
    BL-326: Der STUB, den der CLI-Aufruf vor dem Start schreibt
    (team_versuch == "abgebrochen"), zaehlt genauso -- es entscheidet die
    Marke, nicht die Zahl darin."""
    try:
        data = json.load(open(datei, encoding="utf-8-sig"))
        if isinstance(data, dict) and \
                data.get("team_versuch") in VERSUCH_OHNE_BELEG:
            return 0.0, False
        kosten = data.get("total_cost_usd", 0)
        if kosten is None:
            return 0.0, False
        kosten = kosten or 0
        if not math.isfinite(kosten) or kosten < 0:
            return 0.0, False
        return kosten, True
    except Exception:
        return 0.0, False


def _versuch_daten(datei):
    """Das JSON eines Zettels ohne Kostenbeleg (siehe VERSUCH_OHNE_BELEG) --
    sonst None."""
    try:
        with open(datei, encoding="utf-8-sig") as fh:
            data = json.load(fh)
    except Exception:
        return None
    if isinstance(data, dict) and data.get("team_versuch") in VERSUCH_OHNE_BELEG:
        return data
    return None


def _ist_verworfener_versuch(datei):
    """True, wenn die Datei ein Ersatzzettel ueber einen verworfenen Versuch
    ist (BL-46) -- oder der Stub eines abgebrochenen Aufrufs (BL-326). Beide
    sind KEIN Kostenbeleg: Sie halten fest, dass ein bezahlter Anlauf
    stattfand, dessen Kosten niemand kennt. Wer die Art braucht, fragt
    _versuch_daten()."""
    return _versuch_daten(datei) is not None


def _ist_abgebrochen(datei):
    return (_versuch_daten(datei) or {}).get("team_versuch") == "abgebrochen"


# --- BL-352: das Ergebnis einer Programm-Stufe --------------------------------
#
# Baut ein Programm statt der CLI (`TEAM_WEG_RALPH=lokal`), schreibt
# programmstufe.py sein Ergebnis im Format eines CLI-Ergebnisses: dieselben
# Felder, `num_turns` 0, dazu `team_weg` und `team_programm`. Jeder Leser
# hier nimmt es damit wie ein CLI-Log — mit drei Ausnahmen, die an ihrer
# Stelle stehen: Es ist kein Eichpunkt der Preistabelle (`_eichpunkt`), sein
# Modell ist keine CLI-Frage (`veraltete_modelle`), und es hat kein
# Turn-Profil (`turns`). Ein Lauf des Programms ueber OpenRouter ist
# abgerechnetes Geld und zaehlt im Split unter `api` (`log_kosten`). Der Stub
# vor dem Lauf traegt die Marke `abgebrochen` und zaehlt wie jeder Stub nicht
# (BL-326).
#
# `team_weg`: "lokal", "openrouter" (Welle S3, der bestellte Weg ueber
# OpenRouter) oder "entfernt" (Logs aus S1 und S2, als derselbe Lauf ueber
# OpenRouter noch so hiess). `FERN_WEGE` sind die abgerechneten.
PROGRAMM_WEGE = ("lokal", "openrouter", "entfernt")
FERN_WEGE = ("openrouter", "entfernt")


def programm_daten(daten):
    """(weg, team_programm) eines Ergebnisses von programmstufe.py — sonst
    None."""
    if (isinstance(daten, dict) and daten.get("team_weg") in PROGRAMM_WEGE
            and isinstance(daten.get("team_programm"), dict)
            and daten.get("team_versuch") not in VERSUCH_OHNE_BELEG):
        return daten["team_weg"], daten["team_programm"]
    return None


def _programm_entfernt(datei):
    """Ob ein Programm-Lauf abgerechnet ist (ueber OpenRouter)."""
    return (programm_daten(_json_oder_none(datei)) or ("",))[0] in FERN_WEGE


def programm_stufen(files):
    """[(datei, weg, sekunden, usd, stufe, rolle)] der Programm-Laeufe unter
    files, nach Dateiname — die Stufen des Baus (`stufe` gesetzt, BL-352) und
    die Laeufe der Pruefrollen (`stufe` None, `rolle` harry, marv, frank oder
    axel; BL-354, Welle S2)."""
    treffer = []
    for datei in sorted(files):
        daten = _json_oder_none(datei)
        prog = programm_daten(daten)
        if not prog:
            continue
        weg, programm = prog
        dauer = daten.get("duration_ms")
        sekunden = (round(dauer / 1000, 1) if isinstance(dauer, (int, float))
                    else programm.get("sekunden"))
        kosten, ok = _datei_kosten(datei)
        rolle = programm.get("rolle") or daten.get("team_rolle") or "ralph"
        treffer.append((datei, weg, sekunden, kosten if ok else None,
                        programm.get("stufe"), rolle))
    return treffer


def programm_quellen(files):
    """BL-247 (4): je Programm-Lauf {stufe | rolle, weg, sekunden, tokens}
    fuer das Quellenfeld der Zeile — die Token wie im Feld `tokens`, je
    Modell. Eine Stufe des Baus traegt `stufe`, ein Lauf einer Pruefrolle
    `rolle` (BL-354). Kennt ein Lauf ueber OpenRouter seinen Betrag nicht,
    steht `usd_unbekannt` dabei (Welle S3)."""
    stufen = []
    for datei, weg, sekunden, _usd, stufe, rolle in programm_stufen(files):
        eintrag = ({"stufe": stufe} if stufe is not None else {"rolle": rolle})
        eintrag.update({"weg": weg, "sekunden": sekunden})
        programm = (programm_daten(_json_oder_none(datei)) or (None, {}))[1]
        if weg in FERN_WEGE and programm.get("usd_unbekannt"):
            eintrag["usd_unbekannt"] = True
        je_modell, _ohne = log_tokens([datei])
        if je_modell:
            eintrag["tokens"] = tokens_kompakt(je_modell)
        stufen.append(eintrag)
    return stufen


def verworfene_versuche(dirs=None, files=None, since=None):
    """Liste (datei, dauer_s) der Ersatzzettel unter dirs bzw. in files.
    dauer_s ist None, wenn der Zettel keine Dauer traegt -- geschaetzt wird
    NICHTS, sichtbar gemacht schon (BL-46). Der Stub eines abgebrochenen
    Aufrufs (BL-326) gehoert dazu; er traegt nie eine Dauer."""
    kandidaten = files if files is not None \
        else team_log_dateien(dirs or [], since=since)
    treffer = []
    for datei in kandidaten:
        if not _ist_verworfener_versuch(datei):
            continue
        try:
            with open(datei, encoding="utf-8-sig") as fh:
                dauer = json.load(fh).get("team_dauer_s")
        except Exception:
            dauer = None
        treffer.append((datei, dauer))
    return treffer


def verworfen_hinweis(treffer):
    """Hinweis ueber Versuche ohne Kostenbeleg -- eine Zeile je Art
    (verworfen, abgebrochen), oder None, wenn es keine gibt."""
    if not treffer:
        return None
    abgebrochen = [f for f, _ in treffer if _ist_abgebrochen(f)]
    verworfen = [(f, d) for f, d in treffer if f not in abgebrochen]
    zeilen = []
    if verworfen:
        dauern = [d for _, d in verworfen if isinstance(d, (int, float))]
        zeit = f", zusammen {sum(dauern) // 60} min" if dauern else ""
        zeilen.append(
            f"Hinweis: {len(verworfen)} verworfener Versuch(e){zeit}, Kosten "
            f"UNBEKANNT -- nicht in dieser Summe enthalten und bewusst nicht "
            f"geschaetzt (Kit-BL-46): "
            + ", ".join(os.path.basename(f) for f, _ in verworfen))
    if abgebrochen:
        zeilen.append(abgebrochen_hinweis(abgebrochen))
    return "\n".join(zeilen)


def _abgebrochen_angabe(stub):
    """'<rolle>, gestartet <zeit>, Sitzung <kennung>' aus einem Stub."""
    return (f"{stub.get('team_rolle') or '?'}, gestartet "
            f"{stub.get('team_start') or '?'}, Sitzung "
            f"{stub.get('session_id') or 'unbekannt'}")


def _messweg(sitzung):
    """Der Befehl, mit dem sich ein abgebrochener Aufruf nachmessen laesst
    (BL-326): Die CLI fuehrt das Transkript der Sitzung unter ihrer
    Kennung. Liegt es in der Ablage dieses Projekts, steht sein Pfad da."""
    pfad = transkript_finden(sitzung) if sitzung else None
    if pfad:
        return f'`kosten.py sitzung-messen "{pfad}"`'
    return (f"`kosten.py sitzung-messen <transkript>` -- das Transkript heisst "
            f"{sitzung or '<kennung>'}.jsonl und liegt in der Ablage der CLI "
            f"(~/.claude/projects/<projekt>/)")


def abgebrochen_hinweis(dateien):
    """BL-326: Einzeiler ueber Rollenaufrufe, deren Stub noch steht. Der Stub
    sagt "abgebrochen", solange der Aufruf nicht zu Ende kam -- liest ein
    Werkzeug ihn WAEHREND des Aufrufs, laeuft der noch. Die Zeile sagt
    beides, statt einen laufenden Aufruf fuer tot zu erklaeren."""
    angaben = []
    for datei in dateien:
        stub = _versuch_daten(datei) or {}
        angaben.append(f"{os.path.basename(datei)} ({_abgebrochen_angabe(stub)}; "
                       f"nachmessen mit {_messweg(stub.get('session_id'))})")
    return (f"Hinweis: {len(dateien)} Rollenaufruf(e) ohne Ergebnis -- "
            f"abgebrochen oder noch laufend --, Kosten UNBEKANNT, nicht in "
            f"dieser Summe enthalten und bewusst nicht geschaetzt "
            f"(Kit-BL-326): " + ", ".join(angaben))


def log_kosten(dirs, split=False, since=None, files=None, return_geparst=False):
    """Summiert total_cost_usd. Ohne files: globbt dirs selbst (bisheriges
    Verhalten, unveraendert fuer summe/--budget/since-Aufrufer). Mit files:
    rechnet NUR ueber die uebergebene Liste, ohne erneut zu globben — der
    HM-39-Fix uebergibt hier die bei T1 einmal gefasste Liste, damit Zaehlen
    und spaeteres Archivieren garantiert dieselbe Dateimenge sehen.
    return_geparst=True (HM-41) liefert zusaetzlich die Teilmenge der
    Kandidaten, die tatsaechlich erfolgreich als JSON gelesen werden konnte
    -- NUR diese Teilmenge darf ein Aufrufer archivieren, sonst verschwindet
    eine nicht-parsebare, aber bereits bezahlte Datei spurlos im Archiv."""
    abo = 0.0
    api = 0.0
    geparst = []
    kandidaten = files if files is not None else team_log_dateien(dirs, since=since)
    for datei in kandidaten:
        kosten, ok = _datei_kosten(datei)
        if not ok:
            continue
        geparst.append(datei)
        # BL-352: Ein Programm, das entfernt baute, hat abgerechnetes Geld
        # ausgegeben — kein Abo-Gegenwert. Gelesen wird nur bei einem Betrag:
        # Ein lokaler Lauf traegt 0, und ein CLI-Log bliebe sonst ungeprueft.
        if "-api-fallback" in os.path.basename(datei) or (
                kosten and _programm_entfernt(datei)):
            api += kosten
        else:
            abo += kosten
    ergebnis = (abo, api) if split else (abo + api)
    if return_geparst:
        return ergebnis, geparst
    return ergebnis


# --- BL-316: Warum lief ein Aufruf ueber die API? -----------------------------
#
# Jeder Fehler eines Abo-Aufrufs hiess "Timeout/Limit/429?" und lief in den
# einmaligen API-Fallback. Zwei Ursachen sehen im Log genauso aus und verlangen
# etwas anderes: eine ABGELAUFENE ANMELDUNG (geht nicht vorueber — die
# Bibliotheken halten den Lauf seither an, Exit 42) und eine ABLEHNUNG DURCH
# DIE SCHUTZREGELN des Modells (der Fallback bleibt, aber benannt). Die Kosten
# solcher Fallbacks stehen danach unter `api`, und der Abschlussbericht nannte
# keinen Grund — die Kostenachse verrutschte still.
#
# Geprueft wird nur ein Log mit is_error und nur der ANFANG von `result`: Ein
# Erklaertext des Modells, der eine solche Meldung zitiert, faellt heraus
# (dieselbe Vorsicht wie beim 429-Muster, HM-21). Die pwsh-Bahn traegt dieselbe
# Regel in PowerShell (team_abo_fehlergrund); test_bl316 haelt beide gegen
# dieselben Faelle.
#
# BL-687: `Not logged in` gehoert dazu. Weist der Dienst eine abgelaufene
# Anmeldung ab, loescht die CLI sie; ab dem NAECHSTEN Aufruf meldet sie „Not
# logged in · Please run /login" (Doku der CLI, Seite „errors", 2026-12-28).
# Wer nach der Pause ohne neue Anmeldung neu startete, fuhr damit den ganzen
# Lauf ueber die API.
ANMELDUNG_MUSTER = re.compile(
    r"(Failed to authenticate|API Error:\s*401\b|Invalid API key"
    r"|Not logged in\b|OAuth (session|token)\b[^\n]*expired)", re.I)
SCHUTZREGEL_MUSTER = re.compile(
    r"API Error:.*\b(safeguards flagged|Usage Policy)", re.I | re.S)


def abo_fehlergrund(daten):
    """'anmeldung', 'schutzregeln[ <kategorie>]' oder '' fuer das geparste
    Ergebnis-JSON eines Aufrufs."""
    if not isinstance(daten, dict) or not daten.get("is_error"):
        return ""
    text = str(daten.get("result") or "").strip()
    if daten.get("api_error_status") == 401 or ANMELDUNG_MUSTER.match(text):
        return "anmeldung"
    if SCHUTZREGEL_MUSTER.match(text):
        kategorie = re.search(r"\[([A-Za-z][\w-]*)\]", text)
        return "schutzregeln" + (" " + kategorie.group(1) if kategorie else "")
    return ""


def _json_oder_none(datei):
    try:
        with open(datei, encoding="utf-8-sig") as fh:
            return json.load(fh)
    except Exception:
        return None


# --- BL-337: mehrere Ergebnisse einer Sitzung ---------------------------------
#
# WAS IM FELD PASSIERT IST (`Feld G`, 2026-10-17; `Feld H`, 2026-10-29). Ralph
# baute eine Stufe fertig, committete und quittierte. Ein Skript, das er per
# Heredoc gestartet hatte, kam nicht zurueck; das Bash-Werkzeug der CLI schob
# es in den Hintergrund. Headless hielt die CLI die Sitzung danach bis zu zehn
# Minuten fuer diesen Task offen, stoppte ihn und weckte die Sitzung mit
# seiner Meldung — die Rolle antwortete ein zweites Mal. `--output-format
# json` gibt nur das LETZTE Ergebnisobjekt aus (`"result_index": 1`,
# `"num_turns": 1`): Das Promise stand im ersten, der Bericht fuehrte die
# Stufe mit "1 Turns", und eine spaete Fehlerantwort (etwa ein 429) haette die
# fertige Stufe ueber den API-Fallback ein zweites Mal bauen lassen.
#
# Seit BL-337 ruft das Kit `--output-format stream-json --verbose`; der
# Rohstrom liegt als `.jsonl` neben dem Log (nie als `*.json` — kosten.py liest
# jedes `*.json` der Log-Ordner, und der Strom traegt jede Werkzeug-Ein- und
# -Ausgabe). Dieser Normalisierer macht daraus das EINE Objekt, das alle Leser
# kennen (Entscheid des Owners, 2026-12-04):
#   - die kumulativen Felder aus dem letzten Ergebnis: `total_cost_usd`,
#     `modelUsage`, `duration_api_ms`, `session_id`. NIE summieren — sonst
#     verdoppelt sich TEAM_LAST_COST, der Stufendeckel greift falsch und das
#     Ledger zaehlt doppelt;
#   - `num_turns`, `duration_ms` und `usage` gelten je Ergebnis und werden
#     summiert, `permission_denials` vereinigt;
#   - `result`, `is_error`, `subtype` bleiben die des letzten Ergebnisses —
#     die Fehlerpruefungen (429, Anmeldung, Fehlergrund) lesen genau das, wie
#     bisher;
#   - `team_ergebnisse`: jedes Ergebnis mit Index, subtype, is_error, Turns
#     und VOLLEM Text — dort suchen team_promise_in und `abdeckung` mit;
#   - `team_spaete_antwort`: der Merker fuer den Bericht.
# Drei Eingabeformen: JSONL (stream-json), das Array (json mit --verbose) und
# das Einzelobjekt (die alte Form, Attrappen). Ein Strom mit genau einem
# Ergebnis wird zu diesem Objekt, unveraendert; das Einzelobjekt geht
# unveraendert durch, und die Nebendatei verschwindet wie bisher (BL-326).
def _ergebnisse_lesen(text):
    """(form, [ergebnisobjekte]) aus der Ausgabe der CLI.

    form ist 'objekt' (das Einzelobjekt — ein dict ohne `type` oder mit
    `type: result`), 'strom' (JSONL oder Array, auch ohne Ergebnis) oder None
    (nichts Lesbares)."""
    text = (text or "").lstrip("\ufeff")
    try:
        ganz = json.loads(text)
    except ValueError:
        ganz = None
    if isinstance(ganz, dict):
        if ganz.get("type", "result") == "result":
            return "objekt", [ganz]
        return "strom", []
    if isinstance(ganz, list):
        return "strom", [o for o in ganz
                         if isinstance(o, dict) and o.get("type") == "result"]
    ergebnisse, gelesen = [], False
    for zeile in text.splitlines():
        zeile = zeile.strip()
        if not zeile:
            continue
        try:
            obj = json.loads(zeile)
        except ValueError:
            continue
        gelesen = True
        if isinstance(obj, dict) and obj.get("type") == "result":
            ergebnisse.append(obj)
    return ("strom" if gelesen else None), ergebnisse


def _zahl(wert):
    return isinstance(wert, (int, float)) and not isinstance(wert, bool)


def _tief_summieren(werte):
    """Summe je Blatt ueber gleich gebaute dicts (`usage`): Zahlen addiert,
    alles andere aus dem letzten. None, wenn keins ein dict ist."""
    dicts = [w for w in werte if isinstance(w, dict)]
    if not dicts:
        return None
    summe = {}
    for d in dicts:
        for schluessel, wert in d.items():
            alt = summe.get(schluessel)
            if _zahl(wert) and (alt is None or _zahl(alt)):
                summe[schluessel] = (alt or 0) + wert
            elif isinstance(wert, dict) and (alt is None or isinstance(alt, dict)):
                summe[schluessel] = _tief_summieren([alt, wert])
            else:
                summe[schluessel] = wert
    return summe


def ergebnisse_zusammenfassen(ergebnisse):
    """Das EINE Objekt aus mehreren Ergebnisobjekten einer Sitzung (BL-337)."""
    if len(ergebnisse) == 1:
        return dict(ergebnisse[0])
    obj = dict(ergebnisse[-1])
    for feld in ("num_turns", "duration_ms"):
        werte = [e.get(feld) for e in ergebnisse if _zahl(e.get(feld))]
        if werte:
            obj[feld] = sum(werte)
    usage = _tief_summieren([e.get("usage") for e in ergebnisse])
    if usage is not None:
        obj["usage"] = usage
    ablehnungen, gesehen = [], set()
    for e in ergebnisse:
        for eintrag in e.get("permission_denials") or []:
            schluessel = json.dumps(eintrag, sort_keys=True)
            if schluessel not in gesehen:
                gesehen.add(schluessel)
                ablehnungen.append(eintrag)
    if ablehnungen or "permission_denials" in obj:
        obj["permission_denials"] = ablehnungen
    obj["team_ergebnisse"] = [
        {"index": i, "subtype": e.get("subtype"),
         "is_error": bool(e.get("is_error")), "num_turns": e.get("num_turns"),
         "result": str(e.get("result") or "")}
        for i, e in enumerate(ergebnisse)]
    obj["team_spaete_antwort"] = True
    return obj


def ergebnis_texte(daten):
    """Alle Ergebnistexte eines Logs, in ihrer Reihenfolge (BL-337) — fuer
    die Leser, die in JEDEM Ergebnis suchen (Promise, Abdeckungszeilen)."""
    if not isinstance(daten, dict):
        return []
    liste = daten.get("team_ergebnisse")
    if isinstance(liste, list) and liste:
        return [str(e.get("result") or "") for e in liste if isinstance(e, dict)]
    return [str(daten.get("result") or "")]


def spaete_antworten(daten):
    """Wie oft hat die Sitzung nach ihrem ersten Ergebnis noch geantwortet?"""
    liste = daten.get("team_ergebnisse") if isinstance(daten, dict) else None
    return max(len(liste) - 1, 0) if isinstance(liste, list) else 0


def ergebnis_normalisieren(roh, log, rolle="team"):
    """Schreibt aus der Ausgabe der CLI (`roh`) das EINE Ergebnisobjekt nach
    `log`. Rueckgabe 0 = geschrieben, 3 = kein Ergebnis in der Ausgabe.

    Ohne Ergebnis wird `log` GELEERT, nicht stehen gelassen: Dort steht noch
    der Stub aus BL-326, und ein stehender Stub hiesse "abgebrochen". Leer
    schreibt team_versuch_melden danach den Ersatzzettel (BL-46) — Dauer
    belegt, Kosten unbekannt, der Aufruf gilt als Fehler, wie bisher bei
    einer unlesbaren Ausgabe. Der Rohstrom bleibt dann als Beleg liegen."""
    try:
        with open(roh, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        text = ""
    form, ergebnisse = _ergebnisse_lesen(text)
    if form == "objekt":
        # Die alte Form: genau das, was das Umbenennen bisher tat.
        os.replace(roh, log)
        return 0
    if not ergebnisse:
        with open(log, "w", encoding="utf-8"):
            pass
        return 3
    obj = ergebnisse_zusammenfassen(ergebnisse)
    with open(log, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)
    spaet = spaete_antworten(obj)
    if spaet:
        print(f"[{rolle}] Späte Antwort (Kit-BL-337): Die Sitzung hat nach "
              f"ihrem ersten Ergebnis noch {spaet}-mal geantwortet — meist auf "
              f"die Meldung eines Hintergrund-Tasks, den die CLI bis zu zehn "
              f"Minuten offen hält.", file=sys.stderr)
        print(f"  Gewertet werden alle {spaet + 1} Ergebnisse; Turns summiert, "
              f"Kosten aus dem letzten (kumulativ). Rohstrom: {roh}",
              file=sys.stderr)
    return 0


def fallback_bericht(dirs, since=None):
    """Je API-Fallback dieses Laufs eine Zeile: welcher Aufruf, warum, und was
    er ueber die API gekostet hat (BL-316). Leer, wenn keiner lief."""
    zeilen = []
    for datei in sorted(team_log_dateien(dirs, since=since)):
        name = os.path.basename(datei)
        if "-api-fallback" not in name:
            continue
        abo = os.path.join(os.path.dirname(datei),
                           name.replace("-api-fallback", "", 1))
        daten = _json_oder_none(abo)
        grund = abo_fehlergrund(daten) if daten is not None else None
        if grund is None:
            text = "Abo-Log fehlt"
        elif grund.startswith("schutzregeln"):
            kategorie = grund[len("schutzregeln"):].strip()
            text = ("Ablehnung durch die Schutzregeln des Modells"
                    + (f" ({kategorie})" if kategorie else ""))
        elif grund == "anmeldung":
            text = "Abo-Anmeldung abgelaufen"
        else:
            roh = " ".join(str((daten or {}).get("result") or "").split())
            text = f"Abo-Fehler: {roh[:100]}" if roh else "Abo-Fehler ohne Grund im Log"
        kosten, ok = _datei_kosten(datei)
        betrag = f"{kosten:.4f} USD" if ok else "Kosten unbekannt"
        zeilen.append(f"{os.path.basename(abo)}: {text} — über die API {betrag}")
    return zeilen


def _archiviere_dateien(files):
    """Verschiebt GENAU die uebergebene Dateiliste nach <verzeichnis>/archiv/
    (nicht den Ordnerinhalt zum Aufrufzeitpunkt — das war der HM-39/AX-4-Race:
    ein zwischen Zaehlung und Archivierung neu entstandenes File landete
    bisher ungezaehlt trotzdem im Archiv und war fortan aus jeder Summe
    verschwunden). os.replace() ist atomar innerhalb desselben Dateisystems;
    bereits verschwundene/parallel bewegte Dateien werden toleriert."""
    verschoben = []
    for f in files:
        archiv = os.path.join(os.path.dirname(f), "archiv")
        os.makedirs(archiv, exist_ok=True)
        ziel = os.path.join(archiv, os.path.basename(f))
        try:
            os.replace(f, ziel)
            verschoben.append(ziel)
        except OSError:
            continue
        # BL-337: Der Rohstrom des Aufrufs zieht mit — sonst bliebe er nach
        # jedem Abschluss im Log-Ordner liegen, ohne sein Log.
        if f.endswith(".json"):
            strom = f + "l"
            if os.path.isfile(strom):
                try:
                    os.replace(strom, ziel + "l")
                except OSError:
                    pass
    return verschoben


def ledger_zeilen(pfad=".budget-ledger"):
    """Liest .budget-ledger zeilenweise ein und liefert Dicts mit usd/auth/
    domaene/rolle/notiz. Altzeilen im urspruenglichen 5-Feld-Schema (datum |
    kaskade | usd | auth | notiz) haben domaene=None und rolle=None -- sie
    werden bei einem Domaenen-/Rollen-Filter NIE mitgezaehlt (BL-29:
    "unzugeordnet" statt stillschweigend zugeschlagen). Seit BL-247 kann
    eine Zeile ein achtes Feld tragen; `meta` ist dann dessen Inhalt (siehe
    _meta_lesen), sonst None."""
    if not os.path.isfile(pfad):
        return
    with open(pfad, encoding="utf-8") as fh:
        for zeile in fh:
            zeile = zeile.strip()
            if not zeile or zeile.startswith("#"):
                continue
            felder = [f.strip() for f in zeile.split("|")]
            if len(felder) < 3:
                continue
            try:
                usd = float(felder[2])
            except ValueError:
                continue
            if len(felder) >= 7:
                domaene, rolle, notiz = felder[4], felder[5], felder[6]
            else:
                domaene, rolle = None, None
                notiz = felder[4] if len(felder) > 4 else ""
            yield {
                "usd": usd,
                "auth": felder[3] if len(felder) > 3 else "",
                "domaene": domaene,
                "rolle": rolle,
                "kaskade": felder[1],
                "notiz": notiz,
                "datum": felder[0],
                "meta": _meta_lesen(felder),
            }


# --- Das achte Feld (BL-247, BL-252, BL-298) ---------------------------------
# Das Ledger buchte EINE Zahl je Zeile: Dollar. Gemessen werden aber Token, je
# Modell und je Sorte — und die Umrechnung ist unumkehrbar. Stand ein Preis
# falsch (BL-166), ist jede vorher gebuchte Zeile dauerhaft falsch und nicht
# nachrechenbar. Zwei weitere Luecken hatten dieselbe Ursache: WELCHE Sitzung
# eine Zeile traegt, stand nur in der Prosa der Notiz — der Zuwachs einer
# weitergelaufenen Sitzung war so nicht zu finden (BL-252), eine nie gebuchte
# Sitzung auch nicht (BL-193, BL-279); und eine addierte Zeile trug nur ihre
# Summe, die Rueckrechnung "minus bereits gebucht" zog im Feld den Betrag
# ZWEIER Transkripte ab (BL-298).
#
# Deshalb ein optionales ACHTES Feld, kompaktes JSON: {"v":2,"quellen":[…]}.
# Je Buchung EINE Quelle — Betrag und Datum, dazu wo bekannt die
# Transkript-Kennung samt gemessenem Zeitfenster und die Token je Modell und
# Sorte (eine fehlende Sorte zaehlt 0). Die Dollarspalte bleibt, was sie war,
# und `--budget` summiert weiter nur sie: erst SCHREIBEN, dann RECHNEN — die
# Reihenfolge der Meldung. Nach diesem Schritt existiert die Basis, und ein
# spaeteres Nachrechnen ist gegen die Dollarspalte pruefbar.
#
# Die Kennung, die die Meldung zur einzigen harten Auflage macht: Eine Zeile
# OHNE dieses Feld ist dollargeboren, eine mit Token in jeder Quelle
# tokengeboren — `zeilen_basis()` sagt es. Bestandszeilen werden nicht
# nachgeruestet; ihre Token sind nicht mehr zu beschaffen, und eine Migration
# wuerde Zahlen erfinden.
#
# Geschrieben wird das Feld nur, wenn es etwas traegt, das die sieben Felder
# nicht tragen: Token, eine Transkript-Kennung oder eine zweite Quelle. Eine
# einfache Buchung von Hand bleibt die Sieben-Feld-Zeile von gestern.
LEDGER_META_VERSION = 2


def _meta_lesen(felder):
    """Das achte Feld einer Ledger-Zeile als Dict — oder None.

    Es gilt nur, was als JSON-Objekt mit `v` == 2 und einer Liste `quellen`
    lesbar ist. Ein von Hand in die Notiz getipptes `|` ergibt ein weiteres
    Feld, aber kein Meta-Feld, und aendert an der Zeile nichts."""
    if len(felder) < 8 or not felder[-1].startswith("{"):
        return None
    try:
        meta = json.loads(felder[-1])
    except ValueError:
        return None
    if (not isinstance(meta, dict) or meta.get("v") != LEDGER_META_VERSION
            or not isinstance(meta.get("quellen"), list)):
        return None
    meta["quellen"] = [q for q in meta["quellen"] if isinstance(q, dict)]
    return meta


def _quelle_usd(quelle):
    try:
        wert = float(quelle.get("usd", 0) or 0)
    except (TypeError, ValueError):
        return 0.0
    return wert if math.isfinite(wert) else 0.0


def _meta_noetig(quellen):
    """Traegt die Quellenliste etwas, das die sieben Felder nicht tragen? Die
    Programm-Stufen (`stufen`, BL-352) und die Programm-Laeufe der
    Pruefrollen (`laeufe`, BL-354) gehoeren dazu: Weg und Sekunden stehen
    sonst nirgends."""
    return len(quellen) > 1 or any(q.get("tokens") or q.get("transkript")
                                   or q.get("stufen") or q.get("laeufe")
                                   for q in quellen)


def _ledger_zeile(kaskade, usd, auth, domaene, rolle, notiz, quellen=None):
    """Eine fertige Ledger-Zeile — mit achtem Feld nur, wenn es etwas traegt.

    Ein `|` kann im JSON nur ueber einen Wert hereinkommen (Modellname,
    Pfad); es wird wie in jedem anderen Feld zu `/` (HM-36). Zeilenumbrueche
    schreibt json.dumps ohnehin nur maskiert."""
    zeile = (f"{date.today().isoformat()} | {kaskade} | {usd:.4f} | {auth} | "
             f"{domaene} | {rolle} | {notiz}")
    if quellen and _meta_noetig(quellen):
        feld = json.dumps({"v": LEDGER_META_VERSION, "quellen": quellen},
                          ensure_ascii=False, separators=(",", ":"))
        zeile += " | " + feld.replace("|", "/")
    return zeile + "\n"


def _quellen_fortschreiben(felder, alt, neu):
    """Die Quellen einer Summenzeile (`--addieren`): die der Altzeile plus die
    neue (BL-298).

    Was die Quellen der Altzeile nicht erklaeren — eine Zeile ohne achtes
    Feld, oder eine, deren Dollarspalte von Hand korrigiert wurde —, bekommt
    eine eigene Quelle `ohne_beleg`. So ergeben die Quellen immer die Zeile,
    und der Zuwachs JEDER Buchung bleibt einzeln lesbar."""
    meta = _meta_lesen(felder)
    quellen = [dict(q) for q in meta["quellen"]] if meta else []
    rest = alt - sum(_quelle_usd(q) for q in quellen)
    if abs(rest) >= 0.0001 * (len(quellen) + 1):
        quellen.append({"usd": round(rest, 4), "datum": felder[0],
                        "ohne_beleg": True})
    quellen.append(neu)
    return quellen


def zeilen_basis(meta):
    """"token", "dollar" oder "gemischt": woraus eine Zeile geboren ist
    (BL-247). Die harte Auflage der Meldung — solange beide Sorten im Feld
    nebeneinander stehen, muss jedes Werkzeug sie auseinanderhalten koennen,
    statt zwei Datenformate zu einer Zahl zu summieren."""
    arten = set()
    for q in (meta or {}).get("quellen") or []:
        if not q.get("tokens"):
            arten.add("dollar")
        elif q.get("ohne_tokens"):
            arten.add("gemischt")     # Logs ohne `modelUsage` darunter
        else:
            arten.add("token")
    if not arten or arten == {"dollar"}:
        return "dollar"
    return "token" if arten == {"token"} else "gemischt"


def gebuchte_quellen(pfad, transkript):
    """[(zeile, quelle)]: alles, was aus diesem Transkript gebucht ist
    (BL-252). `transkript` ist die Kennung — der Dateiname ohne .jsonl."""
    treffer = []
    for zeile in ledger_zeilen(pfad):
        for quelle in (zeile["meta"] or {}).get("quellen", []):
            if quelle.get("transkript") == transkript:
                treffer.append((zeile, quelle))
    return treffer


def _zeit_oder_none(text):
    try:
        return zeitpunkt_lesen(text) if text else None
    except ValueError:
        return None


def fenster_ueberschneidung(pfad, quelle, ausser=None):
    """[(zeile, quelle)]: gebuchte Quellen desselben Transkripts, deren
    Fenster sich mit dem der neuen ueberschneidet (BL-116).

    Fenster sind halboffen, [von, bis); ein fehlendes Ende ist offen. Zwei
    aneinanderstossende Fenster ueberschneiden sich also nicht — genau so
    bucht sich ein Zuwachs an eine fruehere Buchung an. `ausser(zeile)`
    nimmt Zeilen aus, etwa die, die eine Korrektur gerade ersetzt."""
    von = _zeit_oder_none(quelle.get("von"))
    bis = _zeit_oder_none(quelle.get("bis"))
    treffer = []
    for zeile, alt in gebuchte_quellen(pfad, quelle.get("transkript")):
        if ausser is not None and ausser(zeile):
            continue
        alt_von = _zeit_oder_none(alt.get("von"))
        alt_bis = _zeit_oder_none(alt.get("bis"))
        if ((von is None or alt_bis is None or von < alt_bis)
                and (alt_von is None or bis is None or alt_von < bis)):
            treffer.append((zeile, alt))
    return treffer


def ledger_summe(pfad=".budget-ledger", domaene=None, rolle=None, kaskade=None):
    total = 0.0
    for zeile in ledger_zeilen(pfad):
        if domaene is not None and zeile["domaene"] != domaene:
            continue
        if rolle is not None and zeile["rolle"] != rolle:
            continue
        if kaskade is not None and zeile["kaskade"] != str(kaskade):
            continue
        total += zeile["usd"]
    return total


def ledger_anzahl(pfad=".budget-ledger", domaene=None, rolle=None, kaskade=None):
    """Wie ledger_summe(), aber liefert die ANZAHL der gefilterten Treffer
    statt ihrer usd-Summe (HM-46): eine echte, per akteur_abschluss()
    gebuchte Zeile mit usd=0.0000 ist am Summenwert "0.0000" nicht von "kein
    Treffer fuer diesen Filter" zu unterscheiden -- nur die Trefferanzahl
    beantwortet die Existenzfrage zuverlaessig."""
    anzahl = 0
    for zeile in ledger_zeilen(pfad):
        if domaene is not None and zeile["domaene"] != domaene:
            continue
        if rolle is not None and zeile["rolle"] != rolle:
            continue
        if kaskade is not None and zeile["kaskade"] != str(kaskade):
            continue
        anzahl += 1
    return anzahl


def ledger_split(pfad=".budget-ledger", domaene=None, rolle=None, kaskade=None):
    """Wie ledger_summe(), aber die usd-Spalte nach auth-Bucket getrennt
    (BL-17-Restpunkt/BL-29-"1b", Stufe 53): (abo, api, gemischt). Eine Zeile
    zaehlt NUR bei auth=="abo" zu abo, NUR bei auth=="api" zu api, sonst
    (v. a. "abo/api", aber auch jeder unbekannte/leere Wert und Altzeilen)
    zu gemischt -- damit gilt immer abo+api+gemischt == ledger_summe(...) mit
    denselben Filtern (kein geratener Split, keine verlorenen Betraege)."""
    abo = 0.0
    api = 0.0
    gemischt = 0.0
    for zeile in ledger_zeilen(pfad):
        if domaene is not None and zeile["domaene"] != domaene:
            continue
        if rolle is not None and zeile["rolle"] != rolle:
            continue
        if kaskade is not None and zeile["kaskade"] != str(kaskade):
            continue
        if zeile["auth"] == "abo":
            abo += zeile["usd"]
        elif zeile["auth"] == "api":
            api += zeile["usd"]
        else:
            gemischt += zeile["usd"]
    return abo, api, gemischt


# --- Ledger-Konsistenz (Roadmap-Skizze D) ------------------------------------
# WARUM es das gibt: Die Kostenmechanik ist die einzige Stelle im Kit, deren
# Fehler STILL sind. Einen Code-Fehler zeigt der Smoke-Test; eine fehlende
# Ledger-Zeile zeigt niemand. BL-1, BL-4 und BL-5 sind alle drei NICHT durch
# ein Werkzeug aufgefallen, sondern dadurch, dass ein Mensch den gedruckten
# Bericht neben das Ledger hielt -- dreimal dasselbe Muster: Ein Bericht, der
# seine Kennzahl aus derselben Quelle zieht wie das, was er pruefen soll,
# bestaetigt einen Fehler, statt ihn zu zeigen. Er zieht seine Gegenkennzahl
# deshalb aus einer ANDEREN Quelle als das Ledger: aus den archivierten
# Rohlogs.
#
# WAS ES BEWUSST NICHT TUT -- und warum: Die Skizze sah den Vergleich "Zeile
# gegen ihre archivierten Rohlogs" JE KASKADE vor. Das ist mit der heutigen
# Ablage nicht ehrlich beantwortbar: Die Log-Dateinamen tragen keine
# Kaskadennummer (stufe-<n>-<ts>.json, harry-<ts>.json,
# frank-<HM>-v<n>-<ts>.json), und das Archiv ist EIN flacher Ordner je Quelle.
# Eine Zuordnung liesse sich nur ueber mtime-Fenster raten -- und geraten wird
# in der Kostenmechanik nichts. Ein Archiv je Kaskade (archiv/kaskade-<n>/)
# waere der saubere Weg, haette aber lauf_kosten() in vollautomatik.sh
# gebrochen: Das globbt .ralph-logs/archiv NICHT-rekursiv und misst den
# Pro-Lauf-Deckel damit auch gegen Geld, das eine Abschluss-Stufe INNERHALB
# des Laufs schon weggeraeumt hat (BL-55). Der Rohlog-Vergleich laeuft
# deshalb je QUELLE statt je Kaskade -- Archivordner und Ledger-Rolle
# entsprechen einander eindeutig, ohne dass irgendetwas zugeordnet werden
# muss. BL-4 (ralph-Zeile fehlte ganz) und BL-5 (Altwert ueberschrieben)
# haette beides genau so angeschlagen.

# Rollen OHNE Rohlog. Die architekt-Zeile ist eine gemessene Schaetzung aus
# dem Sitzungstranskript, ihr entspricht keine Log-Datei. Sie darf deshalb in
# KEINEN Rohlog-Topf wandern: Im Ursprungsprojekt traegt sie 275 USD und haette
# jede echte Untergebuchung maskiert.
LEDGER_OHNE_ROHLOG = ("architekt",)

# Log-Ordner-Attribut -> die Ledger-Rollen, die daraus gespeist werden.
# None bedeutet "alle uebrigen Rollen des Ledgers" (ausser denen anderer
# Ordner und ausser LEDGER_OHNE_ROHLOG).
#
# BL-13: Hier stand eine 1:1-Abbildung roles <-> .team-logs. Die ist falsch,
# sobald ein Projekt eine weitere Rolle SEPARAT bucht — und genau dafuer
# existiert `akteur-abschluss --rolle <X>`. Real: redteam.sh, frank.sh,
# axel.sh und vollautomatik.sh setzen ALLE LOG_DIR=".team-logs", waehrend das
# Ursprungsprojekt Franks Out-of-Loop-Arbeit als eigene `frank`-Zeile bucht
# (17,00 USD). P3 meldete dieses Geld als "archiviert, aber nie gebucht" —
# eine strukturell unaufloesbare Warnung, denn nachbuchen kann man nichts, was
# bereits gebucht IST. Die Rollenmenge wird deshalb aus dem Ledger abgeleitet
# statt festverdrahtet.
LEDGER_ROHQUELLEN = (("ralph_logs", ("ralph",)), ("team_logs", None))
LEDGER_QUELLEN = ("ralph", "roles", "architekt")

# BL-19: Vorspann der Notiz je Zielrolle von `rollen-abschluss`. EIN
# Bedienaufruf (team-status.sh --rollen-abschluss) schreibt zwei Zeilen mit
# demselben Notiztext; der Vorspann sagt, WELCHE Kosten die jeweilige Zeile
# traegt, auch wenn der Text nur zur anderen passt. Unbekannte Rollen
# bekommen ihren eigenen Namen als Vorspann — die Zuordnung fehlt nie.
ROLLEN_VORSPANN = {
    "roles": "Rollen",   # .team-logs: Harry/Marv/Frank/Axel (Sweeps + Fixe)
    "ralph": "Bau",      # .ralph-logs: Ralphs Baustufen
}

# Toleranz des Rohlog-Vergleichs: Jede Ledger-Zeile ist auf 4 Stellen
# gerundet, ueber viele Kaskaden summiert sich das. Absolut 0.01 USD plus 1 %
# haelt Rundung und von Hand auf glatte Werte nachgetragene Altzeilen
# draussen, ohne einen echten Verlust zu verstecken (im Feld: 2.1621 USD).
LEDGER_TOLERANZ_ABS = 0.01
LEDGER_TOLERANZ_REL = 0.01


def _kaskade_key(kaskade):
    """Sortierschluessel: numerische Kaskaden numerisch (sonst steht 10 vor 2),
    benannte danach alphabetisch -- kaskade_aus_plan() laesst beides zu."""
    return (0, int(kaskade), "") if kaskade.isdigit() else (1, 0, kaskade)


def _befund(code, schwere, text):
    return {"code": code, "schwere": schwere, "text": text}


def ledger_pruefen(pfad=".budget-ledger", ralph_logs=".ralph-logs",
                    team_logs=".team-logs", aktuelle_kaskade=None, repo=".",
                    nur_kaskade=None):
    """Prueft das Ledger auf Vollstaendigkeit und liefert eine Liste von
    Befunden (Dicts mit code/schwere/text). schwere ist "warnung" (sehr
    wahrscheinlich verlorenes Geld -- der Aufrufer sollte Exit != 0 setzen)
    oder "hinweis" (kann legitim sein, wird nur gezeigt).

    Drei Pruefungen:

    P1 Vollstaendigkeit je Kaskade -- traegt jede Kaskade eine Zeile je
       Quelle (ralph/roles/architekt)? Eine Kaskade MIT roles-, aber OHNE
       ralph-Zeile ist der BL-4-Fall und damit eine Warnung: Gebaut wurde
       immer, wenn gesweept wurde. Umgekehrt ist eine fehlende roles- oder
       architekt-Zeile nur ein Hinweis -- ein Lauf ohne Red Team und eine
       Kaskade, in der der Architekt nichts abzurechnen hatte, sind moeglich.
       Kaskaden mit AUSSCHLIESSLICH einer architekt-Zeile bleiben ganz
       aussen vor: Das ist eine geplante, noch nicht gelaufene Kaskade.
       Altzeilen im 5-Feld-Schema (rolle=None, BL-29) haben keine Quelle und
       werden nicht bewertet, sondern gezaehlt gemeldet.
       `nur_kaskade` (BL-380): Wer `--kaskade N` ausdruecklich angibt, will
       DIESE Kaskade pruefen — P1 sieht dann nur sie an. Ohne die Angabe
       (`--budget`, die Bahnen) bleibt P1 beim ganzen Ledger: Dort traegt die
       Warnung jede Altlast weiter, bis sie nachgetragen ist.

    P2 Abgeschlossen, aber unarchiviert -- liegen in .ralph-logs/.team-logs
       noch *.json, obwohl die aktuelle Kaskade bereits gebucht ist? Genau
       die Lage, in der ein zweiter --rollen-abschluss den Altwert
       ueberschrieben hat (BL-5). Unarchivierte Logs waehrend einer OFFENEN
       Kaskade sind dagegen der Normalzustand und ergeben keinen Befund.

    P3 Rohlog-Gegenprobe je Log-Ordner -- ist die Summe der archivierten
       Rohlogs GROESSER als die Summe der zugehoerigen Ledger-Zeilen? Dann ist
       bezahlte Arbeit archiviert, aber nie (oder zu klein) gebucht worden.
       Nur diese Richtung ist ein Befund: Fehlt umgekehrt das Archiv
       (frischer Clone -- die Log-Ordner sind gitignoriert), ist das Ledger
       erwartungsgemaess groesser, und genau dafuer existiert es.
       Ein Ordner kann MEHRERE Ledger-Rollen speisen (BL-13): .ralph-logs
       gehoert Ralph allein, .team-logs dagegen jeder Rolle mit Rohlog --
       redteam.sh, frank.sh, axel.sh und vollautomatik.sh protokollieren alle
       dorthin. Welche Rollen gezaehlt wurden, nennt der Befund ausdruecklich.
    """
    befunde = []
    if not os.path.isfile(pfad):
        return [_befund("kein-ledger", "hinweis",
                         f"Kein Ledger unter '{pfad}' -- es wurde noch nie "
                         f"ein Abschluss gebucht.")]

    zeilen = list(ledger_zeilen(pfad))
    ordner = {"ralph_logs": ralph_logs, "team_logs": team_logs}

    # --- P1 -----------------------------------------------------------------
    je_kaskade = {}
    ohne_quelle = 0
    for zeile in zeilen:
        if zeile["rolle"] is None:
            ohne_quelle += 1
            continue
        je_kaskade.setdefault(zeile["kaskade"], set()).add(zeile["rolle"])
    if ohne_quelle:
        befunde.append(_befund(
            "altzeilen", "hinweis",
            f"{ohne_quelle} Ledger-Zeile(n) im alten 5-Feld-Schema ohne "
            f"Domaene/Rolle -- sie zaehlen als 'unzugeordnet' und koennen "
            f"nicht auf Vollstaendigkeit geprueft werden (Kit-BL-29)."))
    architekt_fehlt = []          # BL-197: gesammelt, EINE Warnung daraus
    for kaskade in sorted(je_kaskade, key=_kaskade_key):
        if nur_kaskade is not None and kaskade != str(nur_kaskade):
            continue    # BL-380: ausdruecklich eine Kaskade gefragt
        vorhanden = je_kaskade[kaskade]
        if not vorhanden & {"ralph", "roles"}:
            continue    # geplant, aber nie gelaufen -- nichts zu erwarten
        fehlend = [q for q in LEDGER_QUELLEN if q not in vorhanden]
        if "ralph" in fehlend:
            # BL-14: Nur bei NUMMERIERTEN Kaskaden ist die fehlende
            # ralph-Zeile eine Warnung -- dort gilt "wo gesweept wurde, wurde
            # auch gebaut". Benannte Kaskaden (`post-20`, `roles-post-k13`)
            # sind per Konvention Out-of-Loop-Buchungen: eine Fixserie NACH
            # dem Lauf, in der Ralph gar nicht gebaut hat. Dort ist das Fehlen
            # korrekt, die Warnung dauerhaft unaufloesbar, und sie erscheint
            # bei JEDEM --budget. Genau das erzieht zum Wegsehen, gegen das
            # die zwei Schweregrade ueberhaupt gebaut wurden.
            nummeriert = kaskade.isdigit()
            befunde.append(_befund(
                "ralph-fehlt", "warnung" if nummeriert else "hinweis",
                f"Kaskade {kaskade}: keine ralph-Zeile, obwohl eine "
                f"roles-Zeile steht. " + (
                    f"Die Baukosten des Loops sind nicht gebucht "
                    f"(Kit-BL-4-Muster) -- nachtragen mit `./team-status.sh "
                    f"--rollen-abschluss {kaskade} <domaene>`; lokal und ohne "
                    f"Rohlog gebaut: `./team-status.sh --akteur-abschluss "
                    f"ralph lokal 0 <domaene> --kaskade {kaskade}` "
                    f"(Kit-BL-380)."
                    if nummeriert else
                    "Benannte Kaskade -- bei einer Out-of-Loop-Fixserie hat "
                    "Ralph nicht gebaut, dann ist das korrekt.")))
        for quelle in fehlend:
            if quelle == "ralph":
                continue
            # BL-197: Dieselbe Unterscheidung wie bei `ralph-fehlt` eine
            # Ebene darueber, mit demselben Argument. Dort traegt sie
            # "gebaut wurde immer, wenn gesweept wurde"; hier "geplant wurde
            # immer, wenn gebaut wurde" -- ohne Aushaertung gaebe es nichts
            # zu bauen. Eine NUMMERIERTE Kaskade mit ralph-Zeile und ohne
            # architekt-Zeile ist deshalb kein Hinweis mehr, sondern geht in
            # die gebuendelte Warnung unter der Schleife.
            #
            # BENANNTE Kaskaden bleiben Hinweis (`post-20`, `roles-post-k13`
            # sind Out-of-Loop-Fixserien ohne Aushaertung) -- dieselbe
            # Unterscheidung, derselbe Grund wie in BL-14.
            if (quelle == "architekt" and kaskade.isdigit()
                    and "ralph" in vorhanden):
                architekt_fehlt.append(kaskade)
                continue
            befunde.append(_befund(
                f"{quelle}-fehlt", "hinweis",
                f"Kaskade {kaskade}: keine {quelle}-Zeile. Legitim, wenn "
                + ("kein Red Team lief" if quelle == "roles" else
                    "der Architekt fuer diese Kaskade nichts abzurechnen "
                    "hatte") + " -- sonst fehlt der Abschluss."))

    # BL-197: EINE gebuendelte Warnung, nicht eine je Kaskade. Die Falle
    # gehoert von Anfang an mitgebaut: Ein unter einer aelteren Kit-Fassung
    # gewachsenes Ledger, in dem der Architekt nie gebucht hat, wuerde sonst
    # auf einen Schlag N Warnungen erzeugen -- dauerhaft unaufloesbar, weil
    # die Transkripte laengst weg sind. Das ist der Fehlermodus aus BL-14
    # selbst: Eine Warnung, die immer erscheint, ist keine.
    #
    # Gemessen im Feld (Feld E, 2026-08-26): 43,90 USD Abo-Gegenwert aus zwei
    # Sitzungen EINES Tages, die nie im Ledger standen. Der Fund war bis
    # hierher baulich unsichtbar -- als "hinweis" erschien er in keinem
    # --budget, denn der Kontostand zeigt ausschliesslich [WARNUNG]-Zeilen.
    if architekt_fehlt:
        genannt = ", ".join(architekt_fehlt)
        befunde.append(_befund(
            "architekt-fehlt", "warnung",
            f"{len(architekt_fehlt)} nummerierte Kaskade(n) mit ralph-Zeile "
            f"und ohne architekt-Zeile: {genannt}. Die Aushaertung ist nicht "
            f"gebucht -- ohne sie gaebe es nichts zu bauen. Nachtragen mit "
            f"`kosten.py sitzung-messen`, dann `--architekt-abschluss <USD> "
            f"<domaene> \"Kaskade N geplant\" --kaskade <N>` je Kaskade "
            f"(Kit-BL-197)."))

    # --- P1b (BL-27) --------------------------------------------------------
    # P1 winkt jede Kaskade ohne ralph/roles-Zeile als "geplant, aber nie
    # gelaufen" durch. Eine GEBAUTE Kaskade mit vergessenem Rollenabschluss
    # sieht genauso aus — im Feld lagen so 33,89 USD ungebucht in den
    # gitignorierten Logordnern, und der Waechter meldete null Warnungen.
    # Das Unterscheidungsmerkmal lag daneben: Eine geplante Kaskade hat KEINE
    # unarchivierten Rohlogs, eine vergessene hat welche.
    #
    # Das ALTER der Logs ist das Merkmal, nicht ihre blosse Anwesenheit:
    # Unarchivierte Logs waehrend eines laufenden Baus sind der Normalzustand
    # (dafuer steht die Gegenprobe in test_bl13) — eine Warnung darauf waere
    # die Falle aus BL-14 und erschiene bei jedem --budget mitten im Lauf.
    # Ein Log, das AELTER ist als der Beginn der aktuellen Kaskade, kann
    # dagegen nicht zu ihr gehoeren: Es stammt aus einem Durchgang, den
    # niemand abgeschlossen hat. Genau so lag der Feldfall — beim Closeout der
    # Kaskade 13 lagen die Logs der Kaskade 12 noch da.
    #
    # Ist der Beginn nicht ermittelbar (keine Plandatei, kein Git), wird NICHT
    # geraten: kein Befund. Ersatzzettel und unlesbare Dateien zaehlen nicht
    # mit (BL-46) — sonst kehrt der Dauer-Fehlalarm durch die Hintertuer
    # zurueck, den P2 dort abgestellt hat.
    if aktuelle_kaskade is not None and \
            not je_kaskade.get(aktuelle_kaskade, set()) & {"ralph", "roles"}:
        beleg_offen = [f for f in team_log_dateien([ralph_logs, team_logs])
                       if not _ist_verworfener_versuch(f)
                       and _datei_kosten(f)[1]]
        _, zu_alt = logs_vor_kaskadenbeginn(beleg_offen, aktuelle_kaskade, repo)
        if zu_alt:
            summe_offen = sum(_datei_kosten(f)[0] for f, _ in zu_alt)
            befunde.append(_befund(
                "abschluss-fehlt", "warnung",
                f"{len(zu_alt)} unarchivierte(s) Log(s) ueber "
                f"{summe_offen:.4f} USD in {ralph_logs}/{team_logs} sind "
                f"AELTER als der Beginn der Kaskade {aktuelle_kaskade} — sie "
                f"gehoeren zu einem frueheren Durchgang, fuer den kein "
                f"Rollenabschluss gebucht ist. Eine geplante Kaskade hat keine "
                f"Rohlogs; hier wurde gebaut und nicht abgeschlossen "
                f"(Kit-BL-27-Muster). Nachtragen mit `./team-status.sh "
                f"--rollen-abschluss <jene Kaskade> <domaene>`."))

    # --- P2 -----------------------------------------------------------------
    # BL-295: "Bereits gebucht" heisst: eine Zeile, die Rohlogs abgerechnet
    # hat — `ralph` oder `roles`. Eine `architekt`-Zeile hat keinen Rohlog
    # (LEDGER_OHNE_ROHLOG). Ohne die Verengung genuegte die gebuchte
    # AUSHAERTUNG, und P2 meldete bei jedem Closeout "bereits gebucht … lief
    # danach noch eine Rolle?" — mit einer Abhilfe (`--ersetzen`), die beim
    # Befolgen Geld aus dem Ledger loescht. P1 und P1b machen diese Ausnahme
    # seit jeher; P2 fehlte sie.
    if aktuelle_kaskade is not None and \
            je_kaskade.get(aktuelle_kaskade, set()) & {"ralph", "roles"}:
        alle_offen = team_log_dateien([ralph_logs, team_logs])
        # BL-46: Ein unarchiviertes Log, das gar kein Kostenbeleg IST
        # (Ersatzzettel ueber einen verworfenen Versuch, oder eine kaputte
        # Datei), begruendet keinen Verdacht auf verlorenes Geld. Im Feld
        # meldete P2 danach DAUERHAFT falschen Alarm und schlug zwei Ursachen
        # vor, von denen keine zutraf -- samt der Abhilfe `--ersetzen`, die
        # nach BL-5 den Altwert vernichtet. Ein Waechter, der beim ersten
        # Befolgen Geld kostet und sich nie abstellen laesst, erzieht zum
        # Wegsehen (dieselbe Falle wie BL-14). Deshalb getrennt bewerten.
        rest_offen = [f for f in alle_offen if _ist_verworfener_versuch(f)
                      or not _datei_kosten(f)[1]]
        offen = [f for f in alle_offen if f not in rest_offen]
        if rest_offen:
            verworfen = [f for f in rest_offen if _ist_verworfener_versuch(f)]
            # BL-326: Ein Stub ist lesbar -- ihn "nicht lesbar" zu nennen,
            # schickte den Menschen an die falsche Datei.
            abgebrochen = [f for f in verworfen if _ist_abgebrochen(f)]
            befunde.append(_befund(
                "unarchiviert-ohne-beleg", "hinweis",
                f"{len(rest_offen)} unarchivierte(s) Log(s) in "
                f"{ralph_logs}/{team_logs} sind KEIN Kostenbeleg "
                f"({len(verworfen) - len(abgebrochen)} verworfene(r) "
                f"Versuch(e), {len(abgebrochen)} abgebrochene(r) "
                f"Rollenaufruf(e), "
                f"{len(rest_offen) - len(verworfen)} nicht lesbar) -- kein "
                f"Hinweis auf verlorenes Geld, kein Grund fuer einen zweiten "
                f"Abschluss. Ein Ersatzzettel wird beim naechsten "
                f"`--rollen-abschluss --archivieren` mit weggeraeumt; eine "
                f"nicht lesbare Datei bleibt liegen und gehoert von Hand "
                f"angesehen (Kit-BL-46)."))
        if offen:
            befunde.append(_befund(
                "unarchiviert", "warnung",
                f"Kaskade {aktuelle_kaskade} ist bereits gebucht "
                f"({len(je_kaskade[aktuelle_kaskade])} Zeile(n)), aber es "
                f"liegen {len(offen)} unarchivierte Log(s) in "
                f"{ralph_logs}/{team_logs}. Entweder lief danach noch eine "
                f"Rolle (dann `--rollen-abschluss ... --addieren`), oder der "
                f"Abschluss lief ohne --archivieren (dann zaehlt dieselbe "
                f"Arbeit doppelt). Nicht einfach erneut abschliessen: Der "
                f"Default ueberschreibt nicht, aber ein --ersetzen hier "
                f"verliert den Altwert (Kit-BL-5)."))

    # --- P3 -----------------------------------------------------------------
    # BL-13: Die Rollenmenge je Ordner wird aus dem Ledger abgeleitet, nicht
    # festverdrahtet. Fest zugeordnete Rollen (ralph) gehoeren ihrem Ordner,
    # LEDGER_OHNE_ROHLOG (architekt) gehoert keinem, alles Uebrige faellt in
    # den Rest-Topf (.team-logs) -- denn dorthin protokollieren redteam.sh,
    # frank.sh, axel.sh und vollautomatik.sh gleichermassen.
    vorhandene_rollen = {z["rolle"] for z in zeilen if z["rolle"]}
    fest_zugeordnet = {r for _, rollen in LEDGER_ROHQUELLEN if rollen
                       for r in rollen}
    for ordner_attr, rollen in LEDGER_ROHQUELLEN:
        if rollen is None:
            rollen = tuple(sorted(vorhandene_rollen - fest_zugeordnet
                                  - set(LEDGER_OHNE_ROHLOG)))
        if not rollen:
            continue
        archiv = os.path.join(ordner[ordner_attr], "archiv")
        if not os.path.isdir(archiv):
            continue
        roh = log_kosten([archiv])
        gebucht = sum(ledger_summe(pfad, rolle=r) for r in rollen)
        differenz = roh - gebucht
        toleranz = max(LEDGER_TOLERANZ_ABS, roh * LEDGER_TOLERANZ_REL)
        if differenz > toleranz:
            # Der Befund nennt die gezaehlten Rollen ausdruecklich: Ein Mensch
            # muss die Zahl nachrechnen koennen, und genau dieses Nachrechnen
            # hat BL-1, BL-4 und BL-5 ueberhaupt erst gefunden.
            benannt = "/".join(rollen)
            befunde.append(_befund(
                f"{rollen[0]}-untergebucht", "warnung",
                f"Quelle '{benannt}': archivierte Rohlogs in {archiv} ergeben "
                f"{roh:.4f} USD, die Ledger-Zeilen der Rolle(n) {benannt} nur "
                f"{gebucht:.4f} USD -- {differenz:.4f} USD sind archiviert, "
                f"aber nie gebucht. So sahen Kit-BL-4 (Zeile fehlte ganz) und "
                f"Kit-BL-5 (Altwert ueberschrieben) im Feld aus."))

    # --- P4 (BL-280) ----------------------------------------------------------
    befunde.extend(kaskaden_ohne_abschluss(
        je_kaskade, aktuelle_kaskade, repo,
        [ralph_logs, team_logs]))

    # --- P5 (BL-247) ----------------------------------------------------------
    # Die Quellen im achten Feld ergeben die Dollarspalte — es sei denn, die
    # Zeile wurde von Hand korrigiert (der dokumentierte Ausweg aus HM-47).
    # Dann sagen zwei Teile derselben Zeile Verschiedenes, und die Token
    # gehoeren nicht mehr sicher zum Betrag. Ein Hinweis, kein Verlust: Die
    # naechste Addition nimmt die Differenz als eigene Quelle auf.
    for zeile in zeilen:
        quellen = (zeile["meta"] or {}).get("quellen") or []
        if not quellen:
            continue
        summe = sum(_quelle_usd(q) for q in quellen)
        if abs(summe - zeile["usd"]) >= 0.0001 * (len(quellen) + 1):
            befunde.append(_befund(
                "quellen-weichen-ab", "hinweis",
                f"Kaskade {zeile['kaskade']} {zeile['rolle']}: Die Zeile "
                f"traegt {zeile['usd']:.4f} USD, ihre Quellen ergeben "
                f"{summe:.4f} USD — von Hand korrigiert? Die Token im achten "
                f"Feld gehoeren dann nicht mehr sicher zum Betrag "
                f"(Kit-BL-247)."))
    return befunde


def kaskaden_ohne_abschluss(je_kaskade, aktuelle_kaskade, repo, log_ordner):
    """P4: Kaskaden UNTER der aktiven, die einen Plan und gelaufene Stufen
    haben, aber keine einzige Ledger-Zeile (BL-280).

    Im Feld kam beim Closeout der Kaskade 29 heraus, dass 28 nie
    abgeschlossen war: keine Ledger-Zeile, kein Abschluss-Protokoll, elf
    Rohlogs ueber 31,19 USD vier Tage unarchiviert — und `--ledger-pruefen`
    meldete 0 Warnungen. P1 bis P3 koennen konstruktiv nur Kaskaden sehen, die
    im Ledger VORKOMMEN: Der Pruefling definierte die Pruefmenge (`Kit-BL-1`).
    Die Menge kommt jetzt aus den Plandateien.

    "Gelaufen" heisst: Im Fenster der Kaskade (Commit ihrer Plandatei bis
    Commit der naechsten) liegt mindestens ein Rohlog, archiviert oder nicht.
    Ein Plan, der nie lief, ist kein Befund; die aktive Kaskade selbst
    ebensowenig — ihr Closeout steht regulaer noch aus (P1b)."""
    if aktuelle_kaskade is None or not str(aktuelle_kaskade).isdigit():
        return []
    aktiv = int(aktuelle_kaskade)
    nummern = set()
    for praefix in PLAN_PRAEFIXE:
        muster = os.path.join(repo, plan_ordner(), f"{praefix}*-*.md")
        for datei in glob.glob(muster):
            kopf = os.path.basename(datei)[len(praefix):]
            nr = kopf.split("-", 1)[0]
            if nr.isdigit():
                nummern.add(int(nr))
    nummern = sorted(n for n in nummern if n <= aktiv)
    dateien = []
    # Die Log-Ordner gelten wie in P2/P3 so, wie der Aufrufer sie nennt.
    for ordner in log_ordner:
        for unter in (ordner, os.path.join(ordner, "archiv")):
            dateien.extend(glob.glob(os.path.join(unter, "*.json")))
    zeiten = []
    for datei in dateien:
        try:
            zeiten.append(os.path.getmtime(datei))
        except OSError:
            continue
    befunde = []
    for stelle, nr in enumerate(nummern):
        if nr >= aktiv or je_kaskade.get(str(nr)):
            continue
        beginn = kaskade_beginn(str(nr), repo)
        if beginn is None:
            continue
        naechste = nummern[stelle + 1] if stelle + 1 < len(nummern) else None
        ende = kaskade_beginn(str(naechste), repo) if naechste else None
        im_fenster = [t for t in zeiten
                      if t >= beginn and (ende is None or t < ende)]
        if not im_fenster:
            continue
        befunde.append(_befund(
            "kaskade-ohne-abschluss", "warnung",
            f"Kaskade {nr} hat eine Plandatei und {len(im_fenster)} Rohlog(s) "
            f"in ihrem Zeitfenster, aber KEINE Ledger-Zeile -- ihr Closeout "
            f"ist ausgefallen (Kit-BL-280). Nachholen mit `--rollen-abschluss "
            f"{nr} <domaene>`; Logs der Kaskade {naechste or aktiv} haelt der "
            f"Riegel aus Kit-BL-266 dabei heraus."))
    return befunde


def turn_profil(dirs, files=None):
    """(anzahl_laeufe, gesamt_turns, [(datei, turns, usd, spaet), …]) aus
    den num_turns-Feldern der Rohlogs — absteigend nach Turns. `spaet` zaehlt
    die spaeten Antworten einer Sitzung (BL-337), sonst 0.

    BL-37 (c): Das Turn-Profil ist die DIAGNOSE eines Planfehlers. Im Feld lief
    eine als "die einfachere Zustandsmaschine" mit 3,0 USD angesetzte Stufe auf
    5,90 USD — ihr Profil waren 87 Turns in 13 Minuten, waehrend die TEUREREN
    Nachbarstufen mit 47/57 Turns ueber 17 Minuten liefen. Viele kurze Turns =
    Nacharbeit (der Schnitt war falsch), wenige lange = Urteilsarbeit (der
    Schnitt war richtig). Die Zahl steht in jedem Log und wurde bis hierher
    nirgends ausgewertet."""
    if files is None:
        files = team_log_dateien(dirs)
    zeilen = []
    for datei in files:
        try:
            data = json.load(open(datei, encoding="utf-8-sig"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        turns = data.get("num_turns")
        if not isinstance(turns, int) or turns < 0:
            continue
        # BL-352: Eine Programm-Stufe hat keine Turns; `turns` nennt sie
        # gesondert (programm_stufen).
        if programm_daten(data):
            continue
        kosten, ok = _datei_kosten(datei)
        # BL-337: das vierte Feld — wie oft die Sitzung nach ihrem ersten
        # Ergebnis noch geantwortet hat. Die Turns sind dann schon summiert.
        zeilen.append((datei, turns, kosten if ok else None,
                       spaete_antworten(data)))
    zeilen.sort(key=lambda z: z[1], reverse=True)
    return len(zeilen), sum(z[1] for z in zeilen), zeilen


# --- BL-264: Welches Modell lief — und welche CLI hat es ausgewaehlt? --------
#
# Das Kit setzt die Modelle als ALIAS (`TEAM_MODEL_LOOP=sonnet`,
# `TEAM_MODEL_STRONG=opus`) und nahm still an, die CLI loese ihn auf das
# neueste Modell der Familie auf. Im Feld (`Feld F`) liefen alle 126
# Rollenlaeufe ueber fuenf Kaskaden auf `claude-sonnet-5`, waehrend das Abo
# `claude-sonnet-5-5` hatte: Die Alias-Tabelle haengt an der CLI-VERSION —
# 2.1.283 im PATH loeste `sonnet` anders auf als 2.1.285 daneben. Nichts im
# Kit zeigte es an: Das Modell stand nur in den Rohlogs, die Kosten sahen
# plausibel aus. Die Daten dafuer liegen in jedem Log (`modelUsage`).

MODELL_ID = re.compile(
    r"^claude-(?P<familie>[a-z]+)-(?P<major>\d+)(?:-(?P<minor>\d{1,2}))?(?![0-9])")


def modell_version(modell_id):
    """(familie, (major, minor)) aus einer Modell-ID, oder None.

    `claude-sonnet-5-5` -> ('sonnet', (5, 5)); `claude-opus-5-20260101` ->
    ('opus', (5, 0)) — eine Datumsendung ist keine Unterversion. Plattform-
    Praefixe (`anthropic.` auf Bedrock) fallen weg wie beim Preis."""
    kern = str(modell_id or "").split(".")[-1]
    m = MODELL_ID.match(kern)
    if not m:
        return None
    return m.group("familie"), (int(m.group("major")), int(m.group("minor") or 0))


def neueste_bekannte_version(familie):
    """(modell_id, version) der hoechsten Version dieser Familie, die die
    Preistabelle (samt `TEAM_PREISE`) kennt — oder None.

    Die Preistabelle ist die eine Stelle, die das Kit fuer neue Modelle
    ohnehin nachzieht (sonst rechnet es falsch, BL-302). Eine zweite Liste
    nur fuer diese Frage wuerde lautlos veralten."""
    tabelle = dict(PREIS_INPUT_USD_PRO_MTOK)
    tabelle.update(preis_uebersteuerung())
    beste = None
    for name in tabelle:
        v = modell_version(name)
        if v and v[0] == familie and (beste is None or v[1] > beste[1]):
            beste = (name, v[1])
    return beste


def hauptmodell(nutzung):
    """Das Modell, das in einem Log die Arbeit trug: die meisten Kosten, sonst
    die meisten Output-Token. Die CLI ruft fuer Nebenarbeit ein kleines Modell
    mit — das ist nicht das Modell der Rolle."""
    if not isinstance(nutzung, dict) or not nutzung:
        return None

    def gewicht(eintrag):
        u = eintrag[1] if isinstance(eintrag[1], dict) else {}
        return (u.get("costUSD") or 0.0, u.get("outputTokens") or 0)

    return max(nutzung.items(), key=gewicht)[0]


def rolle_des_logs(pfad):
    """`stufe-*.json` ist Ralph; sonst steht die Rolle vorn im Dateinamen
    (`frank-HM-12-v1-….json`, `harry-….json`)."""
    name = os.path.basename(pfad)
    if name.startswith("stufe-"):
        return "ralph"
    return name.split("-", 1)[0] or "?"


PROGRAMM_ROLLE = " (Programm, {weg})"


def modell_profil(files):
    """{rolle: {modell: anzahl}} aus den Hauptmodellen der Logs. Eine
    Programm-Stufe (BL-352) steht unter `<rolle> (Programm, <weg>)`: Ihr
    Modell waehlt das Programm, nicht die CLI."""
    profil = {}
    for datei in files:
        try:
            with open(datei, encoding="utf-8-sig") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        modell = hauptmodell(data.get("modelUsage"))
        if not modell:
            continue
        rolle = rolle_des_logs(datei)
        prog = programm_daten(data)
        if prog:
            rolle += PROGRAMM_ROLLE.format(weg=prog[0])
        je = profil.setdefault(rolle, {})
        je[modell] = je.get(modell, 0) + 1
    return profil


def veraltete_modelle(profil):
    """[(rolle, modell, anzahl, neuere_id)] — wo die Preistabelle eine NEUERE
    Version derselben Familie kennt als die, die gelaufen ist. Eine
    Programm-Stufe faellt heraus: Den Rat (die CLI aktualisieren, das Modell
    festnageln) koennte sie nicht befolgen."""
    befunde = []
    for rolle, modelle in sorted(profil.items()):
        if rolle.endswith(")") and " (Programm, " in rolle:
            continue
        for modell, anzahl in sorted(modelle.items()):
            v = modell_version(modell)
            if not v:
                continue
            neueste = neueste_bekannte_version(v[0])
            if neueste and neueste[1] > v[1]:
                befunde.append((rolle, modell, anzahl, neueste[0]))
    return befunde


VERSION_IN_TEXT = re.compile(r"(\d+)\.(\d+)\.(\d+)")
IDE_ERWEITERUNGEN = (".vscode", ".vscode-server", ".vscode-insiders",
                     ".vscode-oss", ".vscodium", ".cursor", ".windsurf")


def cli_version(befehl, timeout=20):
    """Version der Agenten-CLI als (a, b, c), oder None. Ruft nur `--version`
    — kein Modellaufruf, keine Kosten."""
    if not befehl:
        return None
    pfad = shutil.which(befehl) or (befehl if os.path.isfile(befehl) else None)
    if not pfad:
        return None
    try:
        r = subprocess.run([pfad, "--version"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = VERSION_IN_TEXT.search((r.stdout or "") + (r.stderr or ""))
    return tuple(int(x) for x in m.groups()) if m else None


def ide_cli_version(heim=None):
    """((a, b, c), pfad) der neuesten IDE-gebuendelten CLI, oder None.

    Dieselben Ablagen wie die Suche der Installer (BL-173); die Version steht
    im Ordnernamen der Erweiterung. Verglichen wird NUMERISCH — `2.1.99` vor
    `2.1.288` ist lexikalisch falsch herum."""
    heim = heim or os.environ.get("HOME") or os.environ.get("USERPROFILE")
    if not heim:
        return None
    beste = None
    for wurzel in IDE_ERWEITERUNGEN:
        muster = os.path.join(heim, wurzel, "extensions", "*claude-code*",
                              "resources", "native-binary", "claude*")
        for pfad in glob.glob(muster):
            m = VERSION_IN_TEXT.search(
                os.path.basename(os.path.dirname(os.path.dirname(
                    os.path.dirname(pfad)))))
            if not m:
                continue
            v = tuple(int(x) for x in m.groups())
            if beste is None or v > beste[0]:
                beste = (v, pfad)
    return beste


def _v(version):
    return ".".join(str(x) for x in version)


# --- BL-292: Abgelehnte Schreibversuche im ERLAUBTEN Bereich ------------------
#
# Harry und Marv laufen mit `--permission-mode default` und einer Allowlist,
# deren Schreibregeln relativ waren (`Edit(plans/**)`). Die CLI loest sie
# gegen das AKTUELLE Arbeitsverzeichnis der Shell auf: Nach einem erlaubten
# `cd <Unterordner>` lehnte sie jeden Schreibversuch nach plans/ und tests/
# ab. Im Feld (`Feld F`) legten beide Rollen ihre vier Funde deshalb nur im
# `result` ab — und der Sweep meldete „Gepruft, keine neuen Funde", die
# Fixphase „nichts zu tun". Die Ablehnungen standen in `permission_denials`,
# gelesen hat sie niemand.

SCHREIBWERKZEUGE = ("Edit", "Write", "MultiEdit", "NotebookEdit")


def _relativer_pfad(pfad, wurzel):
    """Pfad relativ zur Wurzel mit Schraegstrichen — auch aus einem
    MSYS-Pfad (`/c/Users/...`) oder einem Windows-Pfad. None, wenn er
    ausserhalb liegt oder auf einem anderen Laufwerk."""
    if not pfad:
        return None
    p = str(pfad).replace("\\", "/")
    m = re.match(r"^/([a-zA-Z])/(.*)$", p)
    if m and os.name == "nt":
        p = f"{m.group(1)}:/{m.group(2)}"
    if not os.path.isabs(p):
        return os.path.normpath(p).replace("\\", "/")
    try:
        rel = os.path.relpath(p, wurzel)
    except ValueError:
        return None
    rel = rel.replace("\\", "/")
    return None if rel.startswith("../") or rel == ".." else rel


def abgelehnte_schreibversuche(log, ordner, wurzel="."):
    """[(werkzeug, relativer_pfad)] der abgelehnten Schreibversuche, die IN
    einem der erlaubten Ordner lagen — also Arbeit, die die Rolle tun DURFTE
    und nicht tun konnte. Ein abgelehnter Versuch AUSSERHALB ist dagegen die
    Allowlist bei der Arbeit (Linie 2), kein Verlust."""
    try:
        with open(log, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    if not isinstance(data, dict):
        return []
    praefixe = [o.replace("\\", "/").strip("/") + "/" for o in ordner if o]
    wurzel = os.path.abspath(wurzel)
    funde = []
    for eintrag in data.get("permission_denials") or []:
        if not isinstance(eintrag, dict):
            continue
        werkzeug = eintrag.get("tool_name") or ""
        if werkzeug not in SCHREIBWERKZEUGE:
            continue
        eingabe = eintrag.get("tool_input") or {}
        pfad = eingabe.get("file_path") or eingabe.get("notebook_path")
        rel = _relativer_pfad(pfad, wurzel)
        if rel and any(rel.startswith(p) for p in praefixe):
            funde.append((werkzeug, rel))
    return funde


def abgelehnte_lesebefehle(log):
    """[(werkzeug, was)] der abgelehnten Aufrufe, die KEIN Schreibversuch
    sind — Lesebefehle in der Shell (`cd … && git diff`, `git -C … diff`),
    Read, Grep, Glob (BL-319).

    Im Feld gab eine Rolle die Stelle nach drei abgelehnten Lesebefehlen auf,
    statt die freigegebene Form zu nehmen, und meldete den Fokus-Punkt
    trotzdem als „geprueft, ohne Befund". Der Sweep sah sauber aus; gefunden
    hat es nur, wer das `result` von sich aus las. Welche Abdeckungszeile eine
    Ablehnung betrifft, steht nirgends — die Zahl ist deshalb ein Hinweis zum
    Gegenlesen, kein Urteil."""
    try:
        with open(log, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    if not isinstance(data, dict):
        return []
    funde = []
    for eintrag in data.get("permission_denials") or []:
        if not isinstance(eintrag, dict):
            continue
        werkzeug = eintrag.get("tool_name") or "?"
        if werkzeug in SCHREIBWERKZEUGE:
            continue
        eingabe = eintrag.get("tool_input") or {}
        was = (eingabe.get("command") or eingabe.get("file_path")
               or eingabe.get("pattern") or eingabe.get("path") or "")
        was = " ".join(str(was).split())
        funde.append((werkzeug, was[:140] + (" …" if len(was) > 140 else "")))
    return funde


def modell_bericht(files, cli=None, heim=None):
    """(zeilen, warnungen) fuer `kosten.py modelle`."""
    zeilen, warnungen = [], []
    profil = modell_profil(files)
    if profil:
        teile = []
        for rolle, modelle in sorted(profil.items()):
            liste = ", ".join(f"{m} ({n})" for m, n in sorted(modelle.items()))
            teile.append(f"{rolle} {liste}")
        zeilen.append("Modelle: " + " · ".join(teile))
    else:
        zeilen.append("Modelle: (keine Logs mit modelUsage)")
    for rolle, modell, anzahl, neuer in veraltete_modelle(profil):
        familie = modell_version(modell)[0]
        warnungen.append(
            f"WARNUNG: {rolle} lief auf {modell} ({anzahl} Lauf/Laeufe), die "
            f"Preistabelle kennt mit {neuer} eine neuere Version derselben "
            f"Familie. Den Alias (`{familie}`) loest die VERSION der CLI auf, "
            f"nicht das Abo: `claude update` fuer die CLI, die der Loop ruft "
            f"(TEAM_CLAUDE_BIN), oder das Modell festnageln (TEAM_MODEL_* = "
            f"{neuer}). Ist die aeltere Version Absicht, ist nichts zu tun "
            f"(Kit-BL-264).")
    if cli:
        eigene = cli_version(cli)
        ide = ide_cli_version(heim)
        if eigene:
            zeile = f"Agenten-CLI des Loops: {_v(eigene)} ({cli})"
            if ide:
                zeile += f" · IDE-gebuendelt: {_v(ide[0])}"
            zeilen.append(zeile)
            if ide and ide[0] > eigene:
                warnungen.append(
                    f"WARNUNG: Die CLI des Loops ({_v(eigene)}) ist aelter als "
                    f"die IDE-gebuendelte ({_v(ide[0])}). Welches Modell ein "
                    f"Alias meint, entscheidet die CLI-Version — im Feld liefen "
                    f"damit alle Rollen auf einer aelteren Sonnet-Version "
                    f"(Kit-BL-264). Abhilfe: `claude update`, oder TEAM_CLAUDE_BIN "
                    f"auf die neuere CLI setzen.")
        else:
            zeilen.append(f"Agenten-CLI des Loops: Version nicht lesbar ({cli})")
    return zeilen, warnungen


def kaskade_beginn(kaskade, repo="."):
    """Epoch-Zeitstempel des Commits, der die PLANDATEI der Kaskade angelegt
    hat — der maschinell verfuegbare Beginn eines Laufs. None, wenn keine
    Plandatei oder kein Git-Repo gefunden wird.

    Warum die Plandatei und nicht der erste Stufen-Commit: Sie entsteht bei
    der Scharfschaltung, also VOR der ersten Stufe, und traegt die Nummer im
    Namen. Ein Stufen-Commit ist an nichts erkennbar, was ein Werkzeug lesen
    koennte.

    BL-45: Gebraucht wird das fuer den Zeitraum-Abgleich beim Buchen —
    `--rollen-abschluss` bucht schlicht ALLES, was im Logordner liegt, unter
    der genannten Nummer. Im Feld lag dort ein Axel-Lauf ueber 4,2560 USD aus
    einer Out-of-Loop-Fixrunde, die NACH dem Abschluss der Kaskade 27 und VOR
    dem ersten Commit der Kaskade 28 stattfand — er gehoert zu keiner der
    beiden und waere still falsch beschriftet in die K28-Zeile gelaufen.
    Auffallen konnte das nur einem Menschen, der die Zeitstempel von Hand
    gegen den Kaskadenbeginn haelt."""
    if not kaskade:
        return None
    # BL-209: Ordner aus der Konfiguration, Dateiname in BEIDEN Schreibweisen
    # (BL-202). Vorher stand hier beides als Literal — in einem Projekt mit
    # anderem Planordner fand die Suche nie etwas und schwieg.
    treffer = []
    for praefix in PLAN_PRAEFIXE:
        muster = os.path.join(repo, plan_ordner(),
                              f"{praefix}{kaskade}-*.md")
        treffer.extend(glob.glob(muster))
    treffer.sort()
    if not treffer:
        return None
    relativ = os.path.relpath(treffer[0], repo)
    try:
        ergebnis = subprocess.run(
            ["git", "-C", repo, "log", "--diff-filter=A", "--format=%ct",
             "--", relativ],
            capture_output=True, text=True, check=False)
    except OSError:
        return None
    zeilen = [z for z in ergebnis.stdout.split() if z.isdigit()]
    if not zeilen:
        return None
    return int(zeilen[-1])   # aeltester Add-Commit


def logs_vor_kaskadenbeginn(files, kaskade, repo="."):
    """(beginn, [(datei, mtime), …]) fuer alle Logs, die AELTER sind als der
    Beginn der zu buchenden Kaskade (BL-45). Leere Liste, wenn der Beginn
    nicht ermittelbar ist — dann wird nicht geraten."""
    beginn = kaskade_beginn(kaskade, repo)
    if beginn is None:
        return None, []
    zu_alt = []
    for datei in files:
        try:
            mtime = os.path.getmtime(datei)
        except OSError:
            continue
        if mtime < beginn:
            zu_alt.append((datei, mtime))
    return beginn, sorted(zu_alt, key=lambda p: p[1])


BENANNTE_KASKADE = re.compile(r"^vor-(\d+)$")


def kaskade_vorlauf_von(kaskade):
    """Die Nummer N aus einer benannten Kaskade `vor-N`, sonst None.

    `vor-N` ist die Konvention fuer eine Out-of-Loop-Runde ZWISCHEN zwei
    Kaskaden (BL-45): Frank faehrt einen Fix, der zu keiner der beiden
    gehoert. Eine rein numerische Nummer ist keine benannte, und ein
    beliebiger anderer Name sagt ueber den Zeitraum nichts — beides gibt
    None, damit nichts geraten wird.
    """
    if not kaskade:
        return None
    treffer = BENANNTE_KASKADE.match(str(kaskade).strip())
    return int(treffer.group(1)) if treffer else None


def fenster_schliessende_kaskade(kaskade):
    """Die Nummer der Kaskade, deren BEGINN das Fenster von `kaskade`
    schliesst — oder None.

    Zwei Faelle, eine Regel (BL-266):
      * `vor-N` ist die Runde VOR der Kaskade N, ihr Fenster endet mit dem
        Beginn von N.
      * Eine numerische Kaskade N endet, wo N+1 beginnt — maschinell
        greifbar als Add-Commit der naechsten Plandatei, also dasselbe
        Kriterium, das `kaskade_beginn` schon fuer den Beginn benutzt. Der
        Fall stammt aus `Feld B`: Eine Kaskade war ohne Closeout geblieben,
        beim Nachbuchen lagen die Logs der naechsten daneben, und
        `--rollen-abschluss 28` haette beide Saetze unter 28 gebucht und
        beide archiviert.
    Jeder andere Name sagt ueber seinen Zeitraum nichts — None, nicht
    geraten."""
    n = kaskade_vorlauf_von(kaskade)
    if n is not None:
        return n
    text = str(kaskade or "").strip()
    return int(text) + 1 if text.isdigit() else None


def logs_nach_fenster_ende(files, kaskade, repo="."):
    """(ende, [(datei, mtime), …]) fuer alle Logs, die NICHT MEHR in das
    Zeitfenster der zu buchenden Kaskade fallen (BL-266) — bei `vor-N` ab
    dem Beginn von N, bei einer numerischen Kaskade N ab dem Beginn von N+1
    (`fenster_schliessende_kaskade`).

    DIE SPIEGELSEITE VON `logs_vor_kaskadenbeginn`, und sie fehlte genau dort,
    wo `vor-N` erfunden wurde. Der BL-221-Riegel haelt jedes Log gegen den
    BEGINN EINER KASKADE; eine benannte Nummer hat keinen (es gibt keine
    Plandatei `…vor-15-….md`), `kaskade_beginn` gibt None, die Liste bleibt
    leer, und damit gilt JEDES Log als zugehoerig. Im Feld hat das bei einem
    `--rollen-abschluss vor-15` **alle 14** unarchivierten Logs gebucht statt
    der drei gemeldeten Altlogs: 17,68 USD unter der falschen Nummer, Rohlogs
    im selben Zug archiviert. Der empfohlene Ausweg aus BL-221 war damit
    selbst eine Fehlbuchung.

    DAS FENSTER HAT NUR EINE ERMITTELBARE KANTE, und das ist Absicht. Die
    obere ist der Beginn der Kaskade N — dieselbe Quelle wie beim
    BL-221-Riegel, die Commit-Zeit der Plandatei, also sekundengenau. Die
    untere (das Ende der letzten gebuchten Kaskade) stuende nur im Ledger, und
    dort steht ein DATUM, keine Uhrzeit: Im Feldfall endete der Frank-Lauf um
    23:07 und die Kaskade begann um 23:18 am SELBEN Tag. Eine Kante mit
    Tagesaufloesung wuerde richtige Logs anschlagen oder falsche durchlassen
    — geraten wird hier nicht (dieselbe Regel, die `kaskade_beginn` ohne
    Plandatei schweigen laesst).

    Leere Liste also, wenn die Nummer weder `vor-N` noch numerisch ist oder
    der Beginn der schliessenden Kaskade sich nicht ermitteln laesst (sie ist
    noch nicht scharfgeschaltet — dann liegen auch keine Logs von ihr
    herum)."""
    n = fenster_schliessende_kaskade(kaskade)
    if n is None:
        return None, []
    ende = kaskade_beginn(n, repo)
    if ende is None:
        return None, []
    zu_neu = []
    for datei in files:
        try:
            mtime = os.path.getmtime(datei)
        except OSError:
            continue
        if mtime >= ende:
            zu_neu.append((datei, mtime))
    return ende, sorted(zu_neu, key=lambda p: p[1])


def log_zeitspanne(files):
    """(aeltester, juengster) mtime der Dateien, oder (None, None).

    BL-266, Weg (3): Die Erfolgsmeldung sagte `9 Log(s) archiviert` und war
    damit von `3 Log(s)` nur an der Zahl zu unterscheiden — wer sie
    ueberblaettert, merkt nichts, und die Belege sind dann schon archiviert.
    Die gebuchte ZEITSPANNE haette den Feldfall sofort gezeigt: Gemeldet waren
    drei Altlogs, gebucht wurde ein Fenster, das bis in den laufenden Tag
    reichte."""
    zeiten = []
    for datei in files:
        try:
            zeiten.append(os.path.getmtime(datei))
        except OSError:
            continue
    if not zeiten:
        return None, None
    return min(zeiten), max(zeiten)


def git_churn(seit, pfade, repo="."):
    """Zeilen-Churn (hinzugefuegt + geloescht) aus `git diff --numstat seit..
    HEAD -- pfade...` im Verzeichnis repo. Binaerdateien (numstat liefert "-"
    statt Zahlen) werden ignoriert. Wirft RuntimeError, wenn git scheitert
    (z. B. seit ist keine bekannte Referenz) — kein stillschweigendes 0."""
    cmd = ["git", "diff", "--numstat", seit, "--", *pfade]
    ergebnis = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
    if ergebnis.returncode != 0:
        raise RuntimeError(
            f"git diff fehlgeschlagen ({' '.join(cmd)}): "
            f"{ergebnis.stderr.strip()}"
        )
    churn = 0
    for zeile in ergebnis.stdout.splitlines():
        felder = zeile.split("\t")
        if len(felder) < 2:
            continue
        hinzu, weg = felder[0], felder[1]
        if hinzu == "-" or weg == "-":
            continue
        # BL-32 (b): Reine DATEIROTATION ist kein Churn. Zeilen, die aus dem
        # aktiven Dokument ins Archiv wandern, sind ein Werkzeugaufruf und kein
        # Gedanke — im Feld sprang der Schaetzer nach einer Beutebuch-Rotation
        # von 2.456 Zeilen auf 43,68 USD fuer eine Sitzung, in der niemand
        # nachgedacht hatte. Die Archivdateien fallen deshalb heraus; die
        # Loeschung im Aktivdokument bleibt drin (sie ist von einer echten
        # Streichung nicht unterscheidbar, und Untertreiben ist hier der
        # kleinere Fehler).
        if len(felder) > 2 and _IST_ARCHIVDATEI.search(felder[2]):
            continue
        try:
            churn += int(hinzu) + int(weg)
        except ValueError:
            continue
    return churn


def architekt_schaetzung(seit, pfade=("plans", "CLAUDE.md"), repo="."):
    churn = git_churn(seit, pfade, repo=repo)
    return churn, churn * ARCHITEKT_USD_PRO_CHURN_ZEILE


# --- BL-141: Sitzungskosten MESSEN statt schaetzen -------------------------
#
# architekt_schaetzung() oben rechnet Zeilen-Churn mal Eichfaktor. Das misst
# die GROESSE DES DIFFS, nicht die Arbeit: Eine Sitzung mit viel Lesen, Pruefen
# und Gegenproben und wenig geschriebenem Text wird systematisch unterschaetzt,
# eine Prosa-Sitzung ueberschaetzt. Im Feld (Feld B, Kaskade 1) meldete
# die Zeile 7,6861 USD; die Messung aus dem Sitzungstranskript ergab 11,7582 —
# 35 % zu niedrig.
#
# Das Architekten-Briefing verlangt die Transkript-Messung ausdruecklich, aber
# KEIN Werkzeug des Kits konnte sie. Also schrieb sich jeder Architekt das
# Skript neu, oder er nahm die Churn-Zahl und buchte sie als gemessen.
#
# DIE DREI FALLEN, ALLE DREI IM FELD GETRETEN
#
#   (1) Ueber die NACHRICHTEN-ID deduplizieren. Eine Antwort erzeugt mehrere
#       Transkriptzeilen mit DERSELBEN usage-Angabe. Wer Zeilen zaehlt,
#       ueberschaetzt grob — im Feld 172 rohe Saetze, nach Dedup 76.
#   (2) Cache-Write nach LAUFZEIT trennen. 1h kostet das 2,0-Fache des Inputs,
#       5m nur das 1,25-Fache. Das Transkript gibt beide getrennt her.
#   (3) Den Basispreis am MODELL festmachen und sagen, wenn die ID unbekannt
#       ist. Eine stille Annahme ist hier teurer als eine Luecke.
PREIS_VIELFACHE = {
    # Nur der BASISPREIS haengt am Modell; diese vier Verhaeltnisse gelten
    # modelluebergreifend. Gegengeprueft an der Preistabelle des Anbieters
    # (Opus 5: 5 USD Input / 25 USD Output je Mio Token) UND an acht
    # headless-Laeufen des Kits, deren abgerechnete total_cost_usd sich damit
    # reproduzieren liessen.
    "output":         5.00,
    "cache_write_1h": 2.00,
    "cache_write_5m": 1.25,
    "cache_read":     0.10,
}

# USD je 1 Mio INPUT-Token, nach Modell-ID. Ein Eintrag trifft die ID exakt
# oder mit einer Endung, die keine neue Version ist — datierte Varianten
# (claude-opus-5-20260101) und Plattform-Praefixe (anthropic.claude-opus-5 auf
# Bedrock) laufen mit, ohne die Tabelle zu verdoppeln; eine neue Unterversion
# nicht (BL-339, siehe `tabellen_name`).
PREIS_INPUT_USD_PRO_MTOK = {
    # BL-302: Die 5.5er-Generation (und Fable/Mythos 5.1) fehlten hier. Ueber
    # den laengsten Praefix liefen sie trotzdem mit — `claude-opus-5-5` als
    # `claude-opus-5` zu 5,00 statt 4,00, und mit dem falschen
    # Cache-Read-Satz (siehe CACHE_READ_FAKTOR_JE_MODELL). Eingetragen sind
    # sie auch deshalb, weil `modelle` (BL-264) an dieser Tabelle abliest,
    # welche Version einer Familie die neueste ist.
    #
    # BL-339/BL-371: Fable und Mythos 5.2 und Haiku 5.5 an der Preisseite des
    # Anbieters bestaetigt (2026-12-04). Fable/Mythos 5.2 liefen bis hierher
    # still als 5 — 10,00 statt 8,00 und Cache-Read zum 0,1- statt zum
    # 0,025-Fachen; nach der Praefixregel waeren sie unbekannt.
    #
    # BL-687: Opus 5.6 und Sonnet 5.6 (2026-12-21) an der Preisseite
    # bestaetigt (2026-12-28), beide zum Satz von 5.5. Bis hierher waren sie
    # unbekannt: `sitzung-messen` endete mit Exit 2 und buchte nichts, und
    # `modelle` hielt 5.5 fuer die neueste Version.
    "claude-fable-5-2":   8.00,
    "claude-mythos-5-2":  8.00,
    "claude-fable-5-1":  10.00,
    "claude-mythos-5-1": 10.00,
    "claude-fable-5":   10.00,
    "claude-mythos-5":  10.00,
    "claude-opus-5-6":   4.00,
    "claude-opus-5-5":   4.00,
    "claude-opus-5":     5.00,
    "claude-opus-4-8":   5.00,
    "claude-opus-4-7":   5.00,
    "claude-opus-4-6":   5.00,
    "claude-opus-4-5":   5.00,
    # BL-166: stand bis 2026-08-26 auf 3.00 — dem Satz der Vorgaenger-
    # Generation. Weil `sonnet` der Default aller Loop-Rollen ist
    # (TEAM_MODEL_LOOP), betraf der falsche Satz die MEHRHEIT aller gemessenen
    # Token jeder Installation: Im meldenden Projekt schlug die Selbsteichung
    # in 9 von 9 abgerechneten Laeufen fehl, 25–33 % daneben, und das Werkzeug
    # verweigerte regelkonform jede Buchung. Kein stiller Fehler — die Eichung
    # tat genau, was sie soll; der Schaden war die Blockade.
    "claude-sonnet-5-6": 2.00,
    "claude-sonnet-5-5": 2.00,
    "claude-sonnet-5":   2.00,
    "claude-sonnet-4-6": 3.00,
    "claude-sonnet-4-5": 3.00,
    # BL-371: der Satz fuer Anfragen bis 100.000 Token Prompt; die Stufe
    # darueber steht in PREISSTUFEN.
    "claude-haiku-5-5":  0.10,
    "claude-haiku-4-5":  1.00,
}

# BL-371: Claude Haiku 5.5 ist das erste Modell, dessen Preis an der LAENGE
# einer Anfrage haengt. Ueber 100.000 Token Prompt kostet jede Sorte das
# Fuenffache (0,50 statt 0,10 USD je Mio Input). Als Promptlaenge zaehlen alle
# Input-Token der Anfrage, Cache-Lesen und Cache-Schreiben eingeschlossen, und
# jede Anfrage wird fuer sich bepreist — so steht es an der Preisseite
# (2026-12-04). `sitzung_messen` entscheidet die Stufe deshalb je Antwort und
# fuehrt die langen unter einem eigenen Schluessel (`claude-haiku-5-5 >100k`):
# Der untere Satz allein laege bei einem langen Hilfsleser still um das
# Fuenffache zu tief.
PREISSTUFEN = {
    # Tabelleneintrag: (Grenze in Prompt-Token, Basispreis darueber)
    "claude-haiku-5-5": (100_000, 0.50),
}
STUFE_TRENNER = " >"

# BL-339: Wann ein Tabelleneintrag eine Modell-ID trifft. Bis hierher gewann
# der laengste PRAEFIX — damit erbte jede neue Unterversion still den Satz
# ihrer Vorgaengerin (`claude-opus-5-7` bekaeme den von Opus 5), die
# Fehlerklasse von BL-302, nur verschoben. Jetzt trifft ein Eintrag die ID
# EXAKT oder mit einer Endung, die keine neue Version ist: ein Datum
# (`-20261001`, auf Vertex `@20261001`), die Bedrock-Version (`-v1:0`) und
# der Klammerzusatz der CLI (`[1m]`); ein Plattform-Praefix (`anthropic.`,
# `us.anthropic.`) faellt vorher weg. Eine neue Unterversion ist damit laut
# unbekannt statt still falsch — und seit BL-334 schadet ein unbekanntes
# Modell ohne Token nichts mehr.
MODELL_ENDUNG = re.compile(r"(?:[-@]\d{8})?(?:-v\d+(?::\d+)?)?(?:\[[^\]]*\])?")


def tabellen_name(modell_id, namen):
    """Der Eintrag aus `namen`, der `modell_id` trifft — oder None (BL-339).

    Die Marke der oberen Preisstufe (BL-371) zaehlt dabei nicht mit: Der
    Schluessel `claude-haiku-5-5 >100k` gehoert zum Eintrag
    `claude-haiku-5-5`."""
    if not modell_id:
        return None
    kern = str(modell_id).split(STUFE_TRENNER)[0].split(".")[-1]
    treffer = [n for n in namen if kern.startswith(n)
               and MODELL_ENDUNG.fullmatch(kern[len(n):])]
    return max(treffer, key=len) if treffer else None


def stufen_marke(grenze):
    """Die Marke der oberen Preisstufe im Schluessel: `100k` (BL-371)."""
    return f"{grenze // 1000}k"


# BL-238: Die Projektwurzel, in der `preise_aus_konfiguration` sucht. main()
# setzt sie auf `--projekt`, wenn der Aufruf eines nennt; sonst gilt das
# Arbeitsverzeichnis — der dokumentierte Aufruf laeuft aus der Wurzel.
_KONFIG_WURZEL = "."


def preise_aus_konfiguration(wurzel=None):
    """`TEAM_PREISE` aus `team.config.*` der Projektwurzel — oder "".

    BL-238: Die Shell-Konfiguration EXPORTIERT den Wert, und nur darueber kam
    er an. Der Weg, den das Architekten-Briefing fuer den Kostenabschluss
    nennt, ist aber der DIREKTaufruf (`python3 team/tools/kosten.py
    sitzung-messen --projekt .`). Im Feld meldete er deshalb *„159 von 161
    Laeufen weichen ab"*, alle um konstant 33,3 % — dieselbe Sitzung war mit
    vorangestelltem `TEAM_PREISE=…` *„geeicht an 161 Laeufen"*. Die Diagnose
    zeigte auf die Tabelle; der Fehler sass im Aufrufweg.

    Gelesen wird NUR dieser eine Wert und nur, wenn die Umgebung ihn gar nicht
    kennt: Die Shell-Konfiguration bleibt die Quelle, die gewinnt. Erkannt
    werden die beiden Formen, in denen die Vorlagen ihn fuehren:
        TEAM_PREISE="${TEAM_PREISE:-claude-sonnet-5=3.00}"   (bash)
        $TEAM_PREISE = Team-Wert 'TEAM_PREISE' 'claude-…'    (pwsh)
    und ein schlichtes `TEAM_PREISE="…"` bzw. `$TEAM_PREISE = '…'`.
    """
    wurzel = wurzel or _KONFIG_WURZEL
    reihenfolge = (("team.config.ps1", "team.config.sh") if os.name == "nt"
                   else ("team.config.sh", "team.config.ps1"))
    muster = (
        re.compile(r'^\s*(?:export\s+)?TEAM_PREISE="(?:\$\{TEAM_PREISE:-)?'
                   r'([^"}]*)\}?"'),
        re.compile(r"^\s*\$TEAM_PREISE\s*=\s*(?:Team-Wert\s+'TEAM_PREISE'\s+)?"
                   r"['\"]([^'\"]*)['\"]"),
    )
    for name in reihenfolge:
        pfad = os.path.join(wurzel, name)
        try:
            with open(pfad, encoding="utf-8-sig") as fh:
                zeilen = fh.read().splitlines()
        except OSError:
            continue
        for zeile in zeilen:
            for m in muster:
                treffer = m.match(zeile)
                if treffer and treffer.group(1).strip():
                    return treffer.group(1).strip()
    return ""


def preis_uebersteuerung():
    """Projektlokale Preise aus `TEAM_PREISE`, als {praefix: usd_pro_mtok}.

    BL-211: Die Tabelle oben ist EINE Zahl je Modell fuer ALLE Installationen —
    und im Feld war sie fuer zwei Projekte gleichzeitig nicht richtig. Der mit
    BL-166 auf 2.00 gesenkte `claude-sonnet-5`-Satz traf das eine Projekt
    genau; im anderen weichen damit 78 von 79 abgerechneten Laeufen um 33,3 %
    ab, und die Selbsteichung verweigert regelkonform JEDE Buchung. Wer den
    Satz zurueckdreht, dreht ihn dem ersten Projekt kaputt.

    Beide Felder haben recht: Sie rechnen gegen verschiedene Vertraege ab. Eine
    zentrale Zahl kann das nicht aufloesen — deshalb darf ein Projekt sie
    ueberschreiben, ohne auf den naechsten Kit-Entscheid zu warten. Das ist die
    einzige der drei vorgeschlagenen Richtungen, die beide Felder gleichzeitig
    bedient.

    Format (Umgebung, gesetzt aus `team.config.*`):

        TEAM_PREISE="claude-sonnet-5-6=2.00 claude-opus-5-6=4.00"

    Getrennt wird an Leerzeichen ODER Komma. Ein unlesbarer Eintrag wird
    NAMENTLICH auf stderr gemeldet und uebersprungen — still ignorieren waere
    hier die Fehlerrichtung von BL-160: Der Betreiber glaubt dann, sein Preis
    gelte, und die Eichung sagt ihm etwas ueber eine Zahl, die nie ankam.
    """
    roh = os.environ.get("TEAM_PREISE", "").strip()
    if not roh and "TEAM_PREISE" not in os.environ:
        roh = preise_aus_konfiguration()
    if not roh:
        return {}
    werte = {}
    for stueck in roh.replace(",", " ").split():
        name, _, zahl = stueck.partition("=")
        name, zahl = name.strip(), zahl.strip()
        if not name or not zahl:
            print(f"Warnung: TEAM_PREISE-Eintrag '{stueck}' hat nicht die Form "
                  f"<modell>=<usd> — uebersprungen.", file=sys.stderr)
            continue
        try:
            wert = float(zahl)
        except ValueError:
            print(f"Warnung: TEAM_PREISE-Eintrag '{stueck}' nennt keine Zahl "
                  f"— uebersprungen.", file=sys.stderr)
            continue
        if not math.isfinite(wert) or wert <= 0:
            print(f"Warnung: TEAM_PREISE-Eintrag '{stueck}' ist kein positiver "
                  f"endlicher Preis — uebersprungen.", file=sys.stderr)
            continue
        werte[name] = wert
    return werte


def modell_basispreis(modell_id):
    """Basispreis je Mio Input-Token, oder None bei unbekannter ID.

    None ist ein Ergebnis, kein Fehler: Der Aufrufer weist die unbekannte ID
    aus, statt einen Preis zu raten. Eine geratene Zahl waere hier genau der
    Fehler, den BL-141 abtraegt — sie sieht aus wie eine Messung.

    BL-211: Eine projektlokale `TEAM_PREISE`-Uebersteuerung schlaegt die
    Tabelle. Getroffen wird ueber beide Quellen hinweg nach derselben Regel
    (`tabellen_name`, BL-339), damit eine Uebersteuerung fuer
    `claude-sonnet-5` nicht von einem laengeren Tabelleneintrag ueberholt wird
    und umgekehrt.

    BL-371: Der Schluessel einer langen Anfrage (`claude-haiku-5-5 >100k`)
    bekommt den Basispreis der oberen Stufe.
    """
    if not modell_id:
        return None
    tabelle = dict(PREIS_INPUT_USD_PRO_MTOK)
    tabelle.update(preis_uebersteuerung())
    name = tabellen_name(modell_id, tabelle)
    if name is None:
        return None
    _basis, trenner, marke = str(modell_id).partition(STUFE_TRENNER)
    if not trenner:
        return tabelle[name]
    stufe = PREISSTUFEN.get(tabellen_name(modell_id, PREISSTUFEN))
    if stufe and marke == stufen_marke(stufe[0]):
        return stufe[1]
    return None


def _tokenkuebel():
    return {"input": 0, "output": 0, "cache_read": 0,
            "cache_write_5m": 0, "cache_write_1h": 0}


def _cache_erstellung(usage):
    """Das Dict `cache_creation` eines usage-Satzes — oder {}."""
    erstellung = usage.get("cache_creation")
    return erstellung if isinstance(erstellung, dict) else {}


def ohne_token(usage):
    """BL-334: Traegt ein usage-Satz in keinem seiner Zaehler ein Token?

    Die CLI schreibt fuer Nachrichten, die sie ohne API-Aufruf selbst erzeugt
    (Abbruch- und Fehlermeldungen), das Modell `<synthetic>` und lauter
    Nullen. `if not usage` liess sie durch, weil das Dict nicht leer ist —
    und dann zaehlten sie als Antwort und als unbekanntes Modell."""
    if not isinstance(usage, dict):
        return True
    erstellung = _cache_erstellung(usage)
    return not any((usage.get("input_tokens"), usage.get("output_tokens"),
                    usage.get("cache_read_input_tokens"),
                    usage.get("cache_creation_input_tokens"),
                    erstellung.get("ephemeral_5m_input_tokens"),
                    erstellung.get("ephemeral_1h_input_tokens")))


def prompt_token(usage):
    """Die Promptlaenge EINER Anfrage (BL-371): Input, Cache-Lesen und
    Cache-Schreiben — so zaehlt sie die Preisseite fuer die Preisstufe."""
    erstellung = _cache_erstellung(usage)
    if erstellung:
        schreiben = ((erstellung.get("ephemeral_5m_input_tokens", 0) or 0)
                     + (erstellung.get("ephemeral_1h_input_tokens", 0) or 0))
    else:
        schreiben = usage.get("cache_creation_input_tokens", 0) or 0
    return ((usage.get("input_tokens", 0) or 0)
            + (usage.get("cache_read_input_tokens", 0) or 0) + schreiben)


def stufen_schluessel(modell, usage):
    """Unter welchem Schluessel eine Antwort zaehlt: das Modell — oder, bei
    einem Modell mit Preisstufe und einer langen Anfrage, das Modell mit der
    Marke der oberen Stufe (BL-371). Ueber der Grenze heisst UEBER: Genau
    100.000 Token sind noch die untere Stufe."""
    name = tabellen_name(modell, PREISSTUFEN)
    if name is None:
        return modell
    grenze = PREISSTUFEN[name][0]
    if prompt_token(usage) > grenze:
        return f"{modell}{STUFE_TRENNER}{stufen_marke(grenze)}"
    return modell


def _usage_addieren(kuebel, usage):
    kuebel["input"] += usage.get("input_tokens", 0) or 0
    kuebel["output"] += usage.get("output_tokens", 0) or 0
    kuebel["cache_read"] += usage.get("cache_read_input_tokens", 0) or 0
    erstellung = usage.get("cache_creation") or {}
    if erstellung:
        kuebel["cache_write_5m"] += erstellung.get("ephemeral_5m_input_tokens", 0) or 0
        kuebel["cache_write_1h"] += erstellung.get("ephemeral_1h_input_tokens", 0) or 0
    else:
        # Aeltere Transkripte tragen nur die Summe. Konservativ als 5m buchen:
        # Das ist der GUENSTIGERE Satz, die Zahl faellt also eher zu niedrig
        # aus als zu hoch — und eine zu niedrige gebuchte Zahl faellt beim
        # Abgleich auf, eine zu hohe wird geglaubt.
        kuebel["cache_write_5m"] += usage.get("cache_creation_input_tokens", 0) or 0


def _modelusage_kuebel(u, cache_art):
    """Token-Kuebel aus einem `modelUsage`-Eintrag eines headless-Logs.

    BL-152. Bewusst NICHT `_usage_addieren`: Die beiden Strukturen sehen sich
    aehnlich und kommen aus verschiedenen Quellen.

        Transkript  `usage`       snake_case, Cache-Erstellung nach Laufzeit
                                  aufgeschluesselt (`cache_creation`)
        headless    `modelUsage`  camelCase, Cache-Erstellung als EINE Summe

    Zusammengelegt sah das nach Sparsamkeit aus und war ein stiller
    Leserfehler: Jeder Schluessel ging ins Leere, jeder Kuebel blieb 0, und
    die Eichung konnte nie bestehen. Zwei Leser fuer zwei Formate sind hier
    billiger als eine Funktion, die beide zu kennen behauptet.

    `cache_art` sagt, als welche Laufzeit die Cache-Erstellung gebucht wird —
    die Angabe fehlt in dieser Struktur, siehe die Begruendung in
    `preise_nachrechnen`.
    """
    kuebel = _tokenkuebel()
    kuebel["input"] = u.get("inputTokens", 0) or 0
    kuebel["output"] = u.get("outputTokens", 0) or 0
    kuebel["cache_read"] = u.get("cacheReadInputTokens", 0) or 0
    kuebel[cache_art] = u.get("cacheCreationInputTokens", 0) or 0
    return kuebel


def log_tokens(files):
    """(je_modell, ohne): Token je Modell aus `modelUsage` der Logs, und wie
    viele Logs keine tragen (BL-247).

    Die Cache-Erstellung steht in `modelUsage` als EINE Summe, ohne die
    5m/1h-Aufteilung des Transkripts (siehe `preise_nachrechnen`). Sie wird
    deshalb als `cache_write` gefuehrt und keiner Laufzeit zugeschlagen: Eine
    geratene Laufzeit waere genau die stille Annahme, die eine Token-Basis
    verhindern soll."""
    je_modell = {}
    ohne = 0
    for datei in files:
        try:
            with open(datei, encoding="utf-8-sig") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            ohne += 1
            continue
        nutzung = d.get("modelUsage") if isinstance(d, dict) else None
        if not isinstance(nutzung, dict) or not nutzung:
            ohne += 1
            continue
        for modell, u in nutzung.items():
            if not isinstance(u, dict):
                continue
            kuebel = je_modell.setdefault(modell, {})
            for art, schluessel in (("input", "inputTokens"),
                                    ("output", "outputTokens"),
                                    ("cache_read", "cacheReadInputTokens"),
                                    ("cache_write", "cacheCreationInputTokens")):
                try:
                    wert = int(u.get(schluessel, 0) or 0)
                except (TypeError, ValueError):
                    wert = 0
                kuebel[art] = kuebel.get(art, 0) + wert
    return je_modell, ohne


def tokens_kompakt(je_modell):
    """Token je Modell ohne Nullen — fuer das achte Feld (eine fehlende
    Sorte zaehlt 0, siehe oben)."""
    return {modell: {art: n for art, n in kuebel.items() if n}
            for modell, kuebel in sorted(je_modell.items())
            if any(kuebel.values())}


def _iso_utc(roh):
    """Der Zeitstempel eines Transkript-Satzes (`…Z`) als datetime in UTC."""
    if not isinstance(roh, str) or not roh:
        return None
    try:
        zeit = datetime.fromisoformat(
            roh[:-1] + "+00:00" if roh.endswith("Z") else roh)
    except ValueError:
        return None
    if zeit.tzinfo is None:
        zeit = zeit.replace(tzinfo=timezone.utc)
    return zeit.astimezone(timezone.utc)


def zeitpunkt_lesen(text):
    """Ein Zeitpunkt fuer --von/--bis als datetime in UTC (BL-279).

    Angenommen wird ISO 8601 — mit Zone (`…Z`, `+02:00`) wie in den
    Transkripten, ohne Zone als ORTSZEIT, so wie ein Mensch sie abliest —
    und Sekunden seit der Epoche. ValueError bei allem anderen."""
    roh = str(text).strip()
    if re.fullmatch(r"\d+(\.\d+)?", roh):
        return datetime.fromtimestamp(float(roh), tz=timezone.utc)
    if roh.endswith(("Z", "z")):
        roh = roh[:-1] + "+00:00"
    if len(roh) > 10 and roh[10] == " ":
        roh = roh[:10] + "T" + roh[11:]
    zeit = datetime.fromisoformat(roh)
    if zeit.tzinfo is None:
        zeit = zeit.astimezone()
    return zeit.astimezone(timezone.utc)


def zeitpunkt_text(zeit):
    """UTC mit Millisekunden und `Z` — die Form der Transkripte."""
    zeit = zeit.astimezone(timezone.utc)
    return zeit.strftime("%Y-%m-%dT%H:%M:%S.") + f"{zeit.microsecond // 1000:03d}Z"


def jetzt_utc():
    """Jetzt, auf Millisekunden gekappt — so, wie es gedruckt wird. Ein
    Fenster, das mit dem gedruckten Wert nachgemessen wird, trifft dann
    dieselben Antworten wie die Messung, die ihn gedruckt hat."""
    return zeitpunkt_lesen(zeitpunkt_text(datetime.now(timezone.utc)))


def transkript_kennung(pfad):
    """Die Kennung eines Transkripts: sein Dateiname ohne `.jsonl`."""
    name = os.path.basename(pfad)
    return name[:-6] if name.endswith(".jsonl") else name


def sitzungs_dateien(pfad):
    """Das Transkript einer Sitzung plus die ihrer Subagenten (BL-305).

    Die Agenten-CLI schreibt, was ein Subagent verbraucht, NICHT in das
    Transkript der Sitzung, sondern nach `<kennung>/subagents/*.jsonl`
    daneben — keine Nachrichten-ID steht in beiden. Gemessen am Kit-Repo
    selbst: 43,83 USD in der Sitzung und 7,42 USD in ihrem Subagenten, also
    17 %, die keine Messung je gesehen hat."""
    ordner = os.path.join(os.path.dirname(pfad), transkript_kennung(pfad),
                          "subagents")
    unter = sorted(glob.glob(os.path.join(ordner, "**", "*.jsonl"),
                             recursive=True))
    return [pfad] + unter


def sitzung_messen(pfade, von=None, bis=None, info=None):
    """Liest Transkripte und gibt (je_modell, antworten, doppelt) zurueck.

    je_modell bildet die Modell-ID auf einen Token-Kuebel ab. Getrennt gehalten,
    weil eine Sitzung das Modell wechseln kann und der Basispreis daran haengt —
    ein gemeinsamer Kuebel waere mit dem ersten Wechsel falsch.

    von/bis (BL-279): nur Antworten im Fenster [von, bis) — datetime in UTC,
    None heisst offen. Entschieden wird am ERSTEN Satz einer Nachrichten-ID:
    Eine Antwort, deren Saetze ueber die Grenze reichen, zaehlt so in genau
    einem von zwei angrenzenden Fenstern, und die Haelften ergeben das Ganze
    (im Feld von Hand zerlegt, traf ihre Summe die Gesamtmessung auf
    0,0001 USD). Eine Antwort ohne lesbaren Zeitstempel faellt bei gesetztem
    Fenster heraus — gezaehlt, nicht verschwiegen.

    info (optional, ein Dict) bekommt "erste"/"letzte" (Zeitpunkte der
    gezaehlten Antworten) und "ohne_zeit".
    """
    fenster = von is not None or bis is not None
    gesehen = set()
    je_modell = {}
    antworten = doppelt = ohne_zeit = 0
    erste = letzte = None
    for pfad in pfade:
        with open(pfad, encoding="utf-8") as f:
            for zeile in f:
                try:
                    d = json.loads(zeile)
                except ValueError:
                    continue                     # halbe Zeile am Dateiende
                nachricht = d.get("message")
                if not isinstance(nachricht, dict):
                    continue
                usage = nachricht.get("usage")
                if not usage or ohne_token(usage):
                    # BL-334: Ein Satz ohne Token ist keine Antwort — und er
                    # faellt VOR der Dedup heraus, sonst verbraucht er die
                    # Nachrichten-ID einer echten Antwort, die dann als
                    # Duplikat verworfen wird.
                    continue
                # Falle (1): ueber die Nachrichten-ID, nicht ueber die Zeile.
                kennung = (nachricht.get("id") or d.get("requestId")
                           or d.get("uuid"))
                if kennung in gesehen:
                    doppelt += 1
                    continue
                gesehen.add(kennung)
                if fenster or info is not None:
                    zeit = _iso_utc(d.get("timestamp"))
                    if zeit is None:
                        ohne_zeit += 1
                        if fenster:
                            continue
                    elif fenster and ((von is not None and zeit < von)
                                      or (bis is not None and zeit >= bis)):
                        continue
                    else:
                        erste = zeit if erste is None else min(erste, zeit)
                        letzte = zeit if letzte is None else max(letzte, zeit)
                antworten += 1
                # BL-371: Die Preisstufe haengt an der EINZELNEN Anfrage —
                # entschieden wird hier, solange sie noch einzeln vorliegt.
                modell = stufen_schluessel(nachricht.get("model") or "unbekannt",
                                           usage)
                _usage_addieren(je_modell.setdefault(modell, _tokenkuebel()),
                                usage)
    if info is not None:
        info.update(erste=erste, letzte=letzte, ohne_zeit=ohne_zeit)
    return je_modell, antworten, doppelt


# BL-251: Ein ROLLEN-Lauf ist von einer interaktiven Sitzung maschinell zu
# unterscheiden, und zwar trennscharf — im Feld an 379 Transkripten
# nachgezaehlt: Ein headless gefahrener Rollen-Lauf hat genau EINEN echten
# Nutzer-Prompt (seinen Auftrag), eine interaktive Sitzung mehrere. Ueber den
# ganzen Bestand lagen die Zahlen zwischen 1 und 7, und die 1 gehoerte
# ausschliesslich Rollen-Laeufen — kein Grenzfall.
#
# Der Abzug ist der ganze Trick: Die Agenten-CLI schreibt JEDE Werkzeug-Antwort
# als Satz mit `type: user`. Ohne ihn zaehlt dieselbe Messung 26 bis 194 statt
# 1 bis 7 — und die Trennung verschwindet vollstaendig.
ZAEHLT_ALS_ROLLENLAUF = 1

# BL-252: Ab wann eine Sitzung so gross ist, dass sie mehrere Kaskaden
# umspannt haben duerfte. Beide Werte sind aus den vier gemessenen Faellen
# gegriffen (539 Antworten / 152,3 Mio. Cache-Read im groessten) und bewusst
# GROB: Sie sollen den Normalfall nicht anfassen und den Ausreisser nennen.
LANGE_SITZUNG_ANTWORTEN = 300
LANGE_SITZUNG_CACHE_READ = 50_000_000


def _ist_werkzeug_antwort(content):
    """Ein `type: user`-Satz, den kein Mensch getippt hat."""
    if isinstance(content, list):
        return any(isinstance(b, dict) and b.get("type") == "tool_result"
                   for b in content)
    return False


# BL-272/BL-291: WOHER ein Transkript stammt, verraet es selbst — zweimal,
# unabhaengig voneinander. Ein Rollen-Lauf beginnt mit dem Briefing des Kits
# (`# Briefing — Ralph (Bau-Loop)`, ebenso Frank, Harry, Marv, Axel; der
# Architekt ist interaktiv), und die CLI vermerkt `entrypoint: sdk-cli` fuer
# einen headless Aufruf. Gemessen an der Transkript-Ablage von `Feld F`:
# 185 Rollen-Laeufe, alle `sdk-cli` und alle mit Briefing-Kopf; die
# interaktiven Sitzungen `claude-vscode` und ein Menschensatz. Die ZAHL der
# Nutzer-Prompts (BL-251) trennt dagegen nicht: Eine interaktive Sitzung mit
# EINEM umfangreichen Auftrag sah aus wie ein Rollen-Lauf, und das Werkzeug
# riet, sie NICHT zu buchen. Der Briefing-Kopf zaehlt zuerst, weil ein
# Rollen-Lauf, der aus einer laufenden Sitzung heraus gestartet wird, deren
# `entrypoint` erbt.
ROLLEN_BRIEFING_KOPF = re.compile(r"^\s*# Briefing — (?!Der Architekt)")


def _erster_auftrag(pfad):
    """(text, entrypoint) des ersten Satzes, den ein Mensch oder ein
    Rollen-Skript geschrieben hat — oder (None, None)."""
    try:
        f = open(pfad, encoding="utf-8")
    except OSError:
        return None, None
    with f:
        for zeile in f:
            try:
                d = json.loads(zeile)
            except ValueError:
                continue
            if d.get("type") != "user" or d.get("isMeta"):
                continue
            nachricht = d.get("message")
            if not isinstance(nachricht, dict):
                continue
            inhalt = nachricht.get("content")
            if _ist_werkzeug_antwort(inhalt):
                continue
            if isinstance(inhalt, list):
                inhalt = " ".join(b.get("text", "") for b in inhalt
                                  if isinstance(b, dict))
            return str(inhalt or ""), d.get("entrypoint")
    return None, None


def ist_rollenlauf(pfad):
    """True (ein headless Rollen-Lauf), False (eine interaktive Sitzung) oder
    None (das Transkript verraet es nicht — dann wird nicht geraten)."""
    text, eingang = _erster_auftrag(pfad)
    if text is None:
        return None
    if ROLLEN_BRIEFING_KOPF.match(text):
        return True
    if eingang == "sdk-cli":
        return True
    if eingang:
        return False
    return None


def echte_nutzer_prompts(pfade):
    """Wie viele Saetze in diesen Transkripten hat ein MENSCH getippt?"""
    n = 0
    for pfad in pfade:
        try:
            f = open(pfad, encoding="utf-8")
        except OSError:
            continue
        with f:
            for zeile in f:
                try:
                    d = json.loads(zeile)
                except ValueError:
                    continue                     # halbe Zeile am Dateiende
                if d.get("type") != "user" or d.get("isMeta"):
                    continue
                nachricht = d.get("message")
                if not isinstance(nachricht, dict):
                    continue
                if _ist_werkzeug_antwort(nachricht.get("content")):
                    continue
                n += 1
    return n


# BL-302: Der Cache-Read-Satz ist NICHT mehr modelluebergreifend. Bis zur
# 5er-Generation kostete ein Cache-Read das 0,1-Fache des Inputs; Claude Opus
# 5.5 liest zum 0,05-Fachen (0,20 USD je Mio bei 4,00 Input), Claude Fable
# 5.1 und Mythos 5.1 zum 0,025-Fachen (0,25 bei 10,00). Weil Cache-Reads in
# einer langen interaktiven Sitzung die mit Abstand groesste Menge sind
# (`BL-252`: 152,3 Mio in EINER Sitzung), rechnete `sitzung-messen` eine
# Architekten-Sitzung auf Opus 5.5 damit um ein Mehrfaches zu teuer — und
# fuer interaktive Sitzungen gibt es kein abgerechnetes Log, an dem die
# Selbsteichung den Fehler haette sehen koennen.
#
# BL-339: Claude Sonnet 5.5 fehlte hier und erbte 0,1 — `BL-302` nahm an, bei
# Sonnet stimme der Satz zufaellig. Im Feld lag damit jede Messung eines
# Sonnet-5.5-Transkripts 18 bis 34 % zu hoch; mit 0,05 reproduzierten sich 75
# von 75 abgerechneten Laeufen auf sechs Stellen. An der Preisseite bestaetigt
# (2026-12-04): Opus 5.5 und Sonnet 5.5 zum 0,05-Fachen, Fable und Mythos 5.2
# wie 5.1 zum 0,025-Fachen; Haiku 5.5 liest zum ueblichen 0,1-Fachen. Opus
# 5.6 und Sonnet 5.6 lesen wie 5.5 (2026-12-28, BL-687).
CACHE_READ_FAKTOR_JE_MODELL = {
    "claude-opus-5-6":   0.05,
    "claude-sonnet-5-6": 0.05,
    "claude-opus-5-5":   0.05,
    "claude-sonnet-5-5": 0.05,
    "claude-fable-5-2":  0.025,
    "claude-mythos-5-2": 0.025,
    "claude-fable-5-1":  0.025,
    "claude-mythos-5-1": 0.025,
}


def preis_vielfache(modell_id=None):
    """Die vier Verhaeltnisse zum Basispreis — mit dem Cache-Read-Satz des
    Modells, wo er von 0,1 abweicht (getroffen wie beim Preis, BL-339)."""
    faktoren = dict(PREIS_VIELFACHE)
    name = tabellen_name(modell_id, CACHE_READ_FAKTOR_JE_MODELL)
    if name:
        faktoren["cache_read"] = CACHE_READ_FAKTOR_JE_MODELL[name]
    return faktoren


def kosten_aus_tokens(kuebel, basispreis, modell_id=None):
    """USD fuer einen Token-Kuebel bei gegebenem Basispreis je Mio Input.

    Ohne `modell_id` gelten die allgemeinen Verhaeltnisse; mit ihr der
    Cache-Read-Satz des Modells (BL-302)."""
    gesamt = kuebel["input"] / 1_000_000 * basispreis
    for art, faktor in preis_vielfache(modell_id).items():
        gesamt += kuebel[art] / 1_000_000 * basispreis * faktor
    return gesamt


def sitzung_kosten(je_modell):
    """(gesamt_usd, zeilen, unbekannte_modelle).

    Unbekannte Modelle gehen NICHT in die Summe ein und werden namentlich
    zurueckgegeben. Der Aufrufer muss sie nennen; eine Summe, die stillschweigend
    Teile auslaesst, ist schlimmer als gar keine.

    BL-334: Unbekannt ist ein Modell nur, wenn es Token hat — ein Kuebel ohne
    Token laesst nichts aus. Eine Token-Regel, keine Namensliste: Ein neues
    Modell MIT Token bleibt laut (`test_bl141`).
    """
    gesamt = 0.0
    zeilen = []
    unbekannt = []
    for modell, kuebel in sorted(je_modell.items()):
        preis = modell_basispreis(modell)
        if preis is None:
            if any(kuebel.values()):
                unbekannt.append(modell)
            continue
        usd = kosten_aus_tokens(kuebel, preis, modell)
        gesamt += usd
        zeilen.append((modell, preis, kuebel, usd))
    return gesamt, zeilen, unbekannt


def _slug_locker(name):
    """Vergleichsform eines Ordnernamens: klein, jede Nicht-Alphanumerik zu "-".

    BL-186: Die Kodierung der CLI ist an den Raendern nicht exakt vorhersagbar.
    Auf DIESER Maschine liegen nebeneinander `C--Users-…-team-kit` und
    `c--Users-…-duke-itam-2026` — derselbe Wirt, dasselbe Laufwerk, einmal
    gross und einmal klein geschrieben. Der Grund ist der Aufrufer: Der
    Laufwerksbuchstabe kommt aus dem Arbeitsverzeichnis des Prozesses, und
    das schreibt nicht jeder Starter gleich. Ein Werkzeug, das den Ordnernamen
    ZEICHENGENAU nachbaut, ist damit vom Zufall abhaengig.
    """
    return re.sub(r"[^a-z0-9]+", "-", name.lower())


def projekt_ordnername(voll):
    """Der Ordnername, den die Agenten-CLI aus einem ABSOLUTEN Pfad bildet.

    Eigene Funktion, weil sie sich auf JEDEM Wirt pruefen laesst: Ein Test darf
    die Windows-Form nicht erst herstellen muessen, um sie zu befragen —
    genau daran ist der Fund drei Monate lang vorbeigelaufen. Der DOPPELPUNKT
    des Laufwerks ist der Punkt: Er ist unter Windows Teil jedes absoluten
    Pfades, blieb aber stehen, und damit zeigte der Name garantiert ins Leere.

    BL-191 (Nachtrag zu BL-186): Hier stand `voll.replace(os.sep, "-")` —
    und `os.sep` ist der Trenner des WIRTS, nicht der des uebergebenen Pfades.
    Der Fix zu BL-186 entstand auf einer Windows-Maschine, dort ist `os.sep`
    der Backslash und die elf Faelle waren gruen. Auf jedem POSIX-Wirt blieb
    der Backslash eines Windows-Pfades stehen, und drei der Faelle fielen —
    ausgerechnet die drei, die diese Funktion als „auf JEDEM Wirt pruefbar"
    ausweisen. Genau die Gattung BL-145, die BL-186 schliessen wollte, hat den
    Fix seiner eigenen Pruefung erwischt. Beide Trenner stehen deshalb
    woertlich da: Diese Funktion bildet einen FREMDEN Namen nach, sie darf den
    eigenen Wirt gar nicht befragen.
    """
    return (voll.replace("\\", "-").replace("/", "-")
                .replace(":", "-").replace("_", "-"))


def transkripte_aus_projekt(projektpfad):
    """ALLE CLI-Transkripte zu einem Projektpfad, das juengste zuerst.

    Die Agenten-CLI legt Transkripte unter ~/.claude/projects/<slug>/<id>.jsonl
    ab, wobei <slug> der Projektpfad mit Bindestrichen statt Trennzeichen ist.
    Die Kodierung ist VERLUSTBEHAFTET: Sowohl "/" als auch "_" werden zu "-",
    zwei verschiedene Projekte koennen also denselben Ordner ergeben. Das ist
    nicht zu reparieren (die Umkehrung ist mehrdeutig) — deshalb gibt diese
    Funktion die Pfade zurueck, die sie gelesen hat, und der Aufrufer DRUCKT
    sie. Wer die Zahl bucht, sieht dann, woher sie stammt.

    BL-186: Unter Windows fand diese Funktion NIE ein Transkript, und zwar
    lautlos — leeres Ergebnis, Exit 0, kein Fehler. `voll.replace(os.sep, "-")`
    ersetzt den Trenner `\\`, laesst aber den DOPPELPUNKT des Laufwerks stehen:
    Gesucht wurde `C:-Users-…`, der Ordner heisst `C--Users-…`. Das traf den
    einzigen Befehl, den das Architekten-Briefing fuer die Frage „woher kommt
    <USD>?" nennt — wer der Meldung „kein Transkript gefunden" glaubt,
    schliesst daraus, es gebe nichts zu buchen, und die Architektenkosten
    bleiben strukturell unerfasst.

    Gesucht wird deshalb in zwei Stufen: erst der zeichengenaue Name (schnell,
    auf POSIX unveraendert), dann ein Vergleich ueber `_slug_locker` gegen die
    vorhandenen Ordner. Die zweite Stufe ist der Riegel gegen die naechste
    Abweichung in der Kodierung — sie kostet ein `listdir` und nur dann, wenn
    die erste nichts gefunden hat.
    """
    wurzel = os.path.join(os.path.expanduser("~"), ".claude", "projects")
    voll = os.path.abspath(os.path.expanduser(projektpfad))
    name = projekt_ordnername(voll)
    ordner = os.path.join(wurzel, name)
    if not os.path.isdir(ordner):
        ordner = None
        if os.path.isdir(wurzel):
            gesucht = _slug_locker(name)
            for d in sorted(os.listdir(wurzel)):
                if (os.path.isdir(os.path.join(wurzel, d))
                        and _slug_locker(d) == gesucht):
                    ordner = os.path.join(wurzel, d)
                    break
    if not ordner:
        return []
    dateien = [os.path.join(ordner, d) for d in os.listdir(ordner)
               if d.endswith(".jsonl")]
    # BL-186, zweiter Teil: Frueher stand hier `max(…, key=getmtime)` — EIN
    # Transkript, waehrend Docstring und Nutzungszeile im Plural sprachen.
    # Erstreckt sich eine Kaskade ueber mehrere Sitzungen (der Normalfall,
    # sobald Planung und Closeout getrennt laufen), mass der Aufruf
    # stillschweigend nur die letzte. Die Auswahl trifft jetzt der AUFRUFER,
    # und er sagt, was er weggelassen hat.
    return sorted(dateien, key=os.path.getmtime, reverse=True)


def transkript_finden(angabe, projekt="."):
    """Das Transkript hinter `--transkript`: ein vorhandener Pfad oder eine
    Kennung aus der Ablage des Projekts — sonst None."""
    if os.path.isfile(angabe):
        return angabe
    kennung = transkript_kennung(angabe)
    for pfad in transkripte_aus_projekt(projekt):
        if transkript_kennung(pfad) == kennung:
            return pfad
    return None


def transkript_argument(pfad):
    """Was eine Buchungszeile hinter --transkript schreibt: die Kennung, wenn
    die Buchung (aus der Projektwurzel) sie in der Ablage wiederfindet, sonst
    den Pfad. Eine Kennung ist kurz und uebersteht jede Shell; ein Pfad unter
    Windows enthaelt Backslashes und oft Leerzeichen."""
    kennung = transkript_kennung(pfad)
    gefunden = transkript_finden(kennung)
    if gefunden and os.path.realpath(gefunden) == os.path.realpath(pfad):
        return kennung
    return f'"{pfad}"'


def buchungsvorschlaege(pfade, ledger_pfad, von, ende, vorab=None):
    """Je Transkript, was noch zu buchen ist (BL-252, BL-298).

    Ohne ausdrueckliches `von` beginnt das Fenster dort, wo die letzte Buchung
    aus diesem Transkript endete. Der Zuwachs ist damit eine eigene MESSUNG,
    keine Differenz zweier Summen — die Differenz stimmt nur, solange die
    Zeile allein dieses Transkript traegt und die Preistabelle dieselbe ist,
    und im Feld trug die Zeile zwei Transkripte (BL-298: -27,07 USD).

    `vorab` = (usd, antworten) einer schon gemachten Messung des ganzen
    Transkripts; sie wird genommen, statt dieselbe Datei ein zweites Mal zu
    lesen."""
    vorschlaege = []
    for pfad in pfade:
        kennung = transkript_kennung(pfad)
        gebucht = gebuchte_quellen(ledger_pfad, kennung)
        v = {"pfad": pfad, "kennung": kennung, "gebucht": gebucht,
             "gebucht_usd": sum(_quelle_usd(q) for _, q in gebucht),
             "von": von, "bis": ende, "offen": False, "ueberschneidung": [],
             "betrag": 0.0, "antworten": 0}
        if von is None and gebucht:
            enden = [_zeit_oder_none(q.get("bis")) for _, q in gebucht]
            if any(e is None for e in enden):
                v["offen"] = True       # eine Buchung ohne Ende deckt alles
                vorschlaege.append(v)
                continue
            v["von"] = max(enden)
        if v["von"] is not None and v["von"] >= ende:
            pass
        elif vorab is not None and v["von"] is None:
            v["betrag"], v["antworten"] = vorab
        else:
            je, n, _ = sitzung_messen(sitzungs_dateien(pfad), von=v["von"],
                                      bis=ende)
            v["betrag"], v["antworten"] = sitzung_kosten(je)[0], n
        v["ueberschneidung"] = fenster_ueberschneidung(ledger_pfad, {
            "transkript": kennung,
            "von": zeitpunkt_text(v["von"]) if v["von"] else None,
            "bis": zeitpunkt_text(ende)})
        vorschlaege.append(v)
    return vorschlaege


def _buchungen_drucken(vorschlaege, buchen=None):
    """Die Buchungszeile(n) von `sitzung-messen`. Jede traegt --transkript
    und das gemessene Fenster: Die Buchung misst damit dieselben Antworten
    nach und legt ihre Token ins Ledger (BL-247) — und die naechste Messung
    weiss, wo der Zuwachs beginnt (BL-252).

    BL-356: Mit `buchen` (aufrufbar mit Vorschlag und "erste?") wird jeder
    Vorschlag, der hier als `Buchen:`-Zeile stuende, ueber diesen Weg
    GEBUCHT statt gedruckt — die Werte verlassen das Werkzeug nie. Zurueck
    kommt 0, wenn nichts scheiterte; 1, wenn eine Buchung abbrach oder ein
    schon gebuchtes Fenster sie verweigerte (BL-116)."""
    erste = True
    rc = 0
    for v in vorschlaege:
        if len(vorschlaege) > 1:
            print(f"  {v['kennung']}: {v['betrag']:.4f} USD in "
                  f"{v['antworten']} Antwort(en)")
        if v["gebucht"]:
            wo = sorted({f"Kaskade {z['kaskade']} {z['rolle']}"
                         for z, _ in v["gebucht"]})
            enden = [q.get("bis") for _, q in v["gebucht"] if q.get("bis")]
            print(f"  Aus diesem Transkript schon gebucht: "
                  f"{v['gebucht_usd']:.4f} USD ({', '.join(wo)}), gemessen "
                  f"bis {max(enden) if enden else 'Ende'} (Kit-BL-252).")
        if v["offen"]:
            print("    Eine dieser Buchungen hat kein Fensterende und deckt "
                  "das ganze Transkript — nichts nachzubuchen.")
            continue
        if v["ueberschneidung"]:
            zeile, quelle = v["ueberschneidung"][0]
            print(f"  ! Dieses Fenster ist ganz oder teilweise schon gebucht "
                  f"(Kaskade {zeile['kaskade']} {zeile['rolle']}, bis "
                  f"{quelle.get('bis') or 'Ende'}) — NICHT buchen, es stuende "
                  f"doppelt im Ledger (Kit-BL-116).", file=sys.stderr)
            if buchen is not None:
                rc = 1
            continue
        if not v["antworten"]:
            if v["gebucht"]:
                print("    Kein Zuwachs seit der letzten Buchung — nichts "
                      "zu buchen.")
            continue
        if v["gebucht"]:
            print(f"  ZUWACHS seither: {v['betrag']:.4f} USD in "
                  f"{v['antworten']} Antwort(en) — nur DIESEN Betrag buchen; "
                  f"GESAMT oben enthaelt das schon Gebuchte (Kit-BL-298).")
        if buchen is not None:
            if buchen(v, erste) != 0:
                rc = 1
            erste = False
            continue
        zeile = (f"  Buchen: team-status --akteur-abschluss architekt abo "
                 f"{v['betrag']:.4f} <domaene> \"<notiz>\" --transkript "
                 f"{transkript_argument(v['pfad'])}")
        if v["von"] is not None:
            zeile += f" --von {zeitpunkt_text(v['von'])}"
        zeile += f" --bis {zeitpunkt_text(v['bis'])}"
        if not erste:
            zeile += " --addieren"
        print(zeile)
        erste = False
    return rc


# BL-279: Die juengste Sitzung, deren Transkript eben noch geschrieben wurde,
# ist sehr wahrscheinlich DIE, in der geprueft wird. Sie ist nicht vergessen,
# sondern noch nicht fertig — und eine Warnung, die bei jedem Aufruf ueber die
# eigene Sitzung kommt, ist keine (BL-14).
#
# BL-332: "Sehr wahrscheinlich" galt auch dann, wenn der Aufruf aus einem
# ANDEREN Terminal kam — und genau dann laeuft die Scharfschalt-Sequenz: Im
# Feld meldete `sitzungen-pruefen && git commit …` die ungebuchte
# Planungssitzung als "laeuft noch", der Commit lief durch, und die
# Vollautomatik startete ohne Architekten-Zeile. Die Ausnahme gilt jetzt der
# Sitzung, deren Kennung in `CLAUDE_CODE_SESSION_ID` steht: Die setzt die CLI
# ihren Kindprozessen, und sie ist der Dateiname des Transkripts (an CLI
# 2.1.332 in der IDE nachgesehen). Ohne die Variable bleibt die Regel nach
# dem Alter nur bei `CLAUDECODE=1` — sonst kommt der Aufruf aus keiner
# Sitzung, und es gibt keine Ausnahme.
LAEUFT_MINUTEN = 15


def _diese_sitzung(ergebnis, jetzt, umgebung):
    """BL-332: Welche Sitzung ist die, aus der geprueft wird? Setzt deren
    Status von "nicht gebucht"/"zuwachs" auf "laeuft" und vermerkt in
    `diese`, ob die Kennung es belegt ("sicher") oder das Alter es nahelegt
    ("vermutlich")."""
    kennung = (umgebung.get("CLAUDE_CODE_SESSION_ID") or "").strip()
    if kennung:
        for s in ergebnis:
            if (s["kennung"] == kennung
                    and s["status"] in ("nicht gebucht", "zuwachs")):
                s["status"], s["diese"] = "laeuft", "sicher"
        return
    if umgebung.get("CLAUDECODE") != "1" or not ergebnis:
        return
    letzte = ergebnis[-1]
    alter = (jetzt - datetime.fromtimestamp(os.path.getmtime(letzte["pfad"]),
                                            timezone.utc)).total_seconds()
    if alter < LAEUFT_MINUTEN * 60 and letzte["status"] in ("nicht gebucht",
                                                            "zuwachs"):
        letzte["status"], letzte["diese"] = "laeuft", "vermutlich"


def planung_gebucht(ledger_pfad, kaskade, repo="."):
    """BL-379: Steht die Planung der Kaskade N im Ledger, gleich aus welchem
    Ordner sie lief? Ja, wenn unter N eine Architekten-Zeile ein Transkript
    traegt, dessen gebuchtes Fenster nach dem Commit endet, der den Plan
    anlegte (`kaskade_beginn`) — ein offenes Fenster zaehlt mit. Rueckgabe
    {"transkript", "bis"} der juengsten solchen Quelle, sonst None.

    WAS FEHLTE. Die Pruefung suchte die Planungssitzung nur im
    Transkriptordner des Projekts. Plante Claude aus einem anderen Ordner (im
    Feld: aus dem Kit), war die juengste Sitzung dort die der vorigen
    Kaskade — gebucht unter ihr —, und die Startpruefung schlug vor, deren
    Rest unter der neuen zu buchen. Der Commit des Plans trennt die Planung
    von der Skizze, die oft schon frueher unter N steht. Ohne den Commit
    (kein Plan, kein Git) wird nicht geraten: dann gilt die alte Frage nach
    der juengsten Sitzung. Ein Programmlauf des Architekten (Welle S4) traegt
    kein Transkript und zaehlt nie als Planung."""
    beginn = kaskade_beginn(kaskade, repo)
    if beginn is None or not os.path.exists(ledger_pfad):
        return None
    treffer = []
    for z in ledger_zeilen(ledger_pfad):
        if z["rolle"] != "architekt" or str(z["kaskade"]) != str(kaskade):
            continue
        for q in (z["meta"] or {}).get("quellen", []):
            if not q.get("transkript"):
                continue
            bis = _zeit_oder_none(q.get("bis"))
            if bis is None or bis.timestamp() >= beginn:
                treffer.append((bis.timestamp() if bis else float("inf"),
                                {"transkript": q["transkript"],
                                 "bis": q.get("bis")}))
    if not treffer:
        return None
    return max(treffer, key=lambda t: t[0])[1]


def _kaskade_pruefen(ergebnis, kaskade, planung=None):
    """BL-332, `--kaskade N`: Steht die JUENGSTE interaktive Sitzung mit ihrer
    Kennung in einer Architekten-Zeile fuer Kaskade N?

    Ohne Ausnahme nach Alter oder Kennung — die Frage ist nicht, ob eine
    Sitzung vergessen ist, sondern ob DIESE Kaskade ihre Planung gebucht hat.
    Ein Zuwachs danach ist keine Luecke (die Sitzung lief nach der Buchung
    weiter, etwa fuer die Sequenz selbst). Eine Buchung unter einer anderen
    Kaskade wird benannt, aber nie zum Buchen unter N vorgeschlagen.

    BL-379: `planung` (aus `planung_gebucht`) — die Planung steht unter N,
    aus welchem Ordner auch immer; dann ist die Kaskade gebucht ("planung"),
    auch wenn die juengste Sitzung hier zu einer anderen gehoert."""
    s = ergebnis[-1] if ergebnis else None
    unter = sorted({str(z["kaskade"]) for z, _q in s["buchungen"]
                    if z["rolle"] == "architekt"}, key=_kaskade_key) if s else []
    if s is not None and str(kaskade) in unter:
        status = "gebucht"
    elif planung is not None:
        status = "planung"
    elif s is None:
        status = "keine sitzung"
    elif unter:
        status = "andere kaskade"
    else:
        status = "nicht gebucht"
    return {"kaskade": str(kaskade), "sitzung": s, "status": status,
            "unter": unter, "planung": planung}


def _kaskade_bericht(urteil):
    """Druckt das Urteil von `sitzungen-pruefen --kaskade N` und gibt den
    Exit-Code zurueck: 0 = gebucht (ein Zuwachs danach zaehlt nicht), 3 =
    Luecke. In der Scharfschalt-Sequenz steht der Aufruf vor dem Commit
    (BL-332): Exit 3 haelt die Kette an."""
    n = urteil["kaskade"]
    s = urteil["sitzung"]
    if urteil["status"] == "planung":
        p = urteil["planung"]
        print(f"Kaskade {n}: Die Planung ist gebucht — Transkript "
              f"{p['transkript']} unter Kaskade {n}, Fenster bis "
              f"{p['bis'] or 'offen'}, nach dem Commit des Plans; gleich aus "
              f"welchem Ordner (Kit-BL-379).")
        if s is not None and urteil["unter"]:
            print(f"  Die juengste Sitzung hier ({s['kennung'][:8]}) steht unter "
                  f"Kaskade {', '.join(urteil['unter'])} — sie gehoert dorthin, "
                  f"nicht zur Planung.")
        return 0
    if s is None:
        print(f"Kaskade {n}: keine interaktive Sitzung in der Ablage — die "
              f"Planungssitzung muesste hier liegen (Kit-BL-332), oder unter "
              f"Kaskade {n} mit ihrem Transkript gebucht sein (Kit-BL-379).")
        return 3
    wer = (f"die juengste Sitzung {s['kennung'][:8]} "
           f"({s['erste'].astimezone():%Y-%m-%d %H:%M} bis "
           f"{s['letzte'].astimezone():%H:%M}, {s['usd']:.4f} USD)")
    if urteil["status"] == "gebucht":
        print(f"Kaskade {n}: {wer} ist unter Kaskade {n} gebucht "
              f"(Kit-BL-332).")
        if s["zuwachs_antworten"]:
            print(f"  Seither +{s['zuwachs_usd']:.4f} USD in "
                  f"{s['zuwachs_antworten']} Antwort(en) — die Sitzung lief "
                  f"nach der Buchung weiter; das bucht der naechste "
                  f"Abschluss.")
        return 0
    if urteil["status"] == "andere kaskade":
        print(f"Kaskade {n}: {wer} ist unter Kaskade "
              f"{', '.join(urteil['unter'])} gebucht, NICHT unter Kaskade "
              f"{n} (Kit-BL-332) — und die Planung von Kaskade {n} steht nicht "
              f"im Ledger (Kit-BL-379).")
        print(f"  Lief die Planung in einem anderen Ordner: dort buchen, "
              f"`kosten.py sitzung-messen <Transkript der Planung> --buchen "
              f"<domaene> --kaskade {n}` — sie zaehlt, wenn ihr Fenster nach "
              f"dem Commit des Plans endet. War diese Sitzung die Planung und "
              f"nur falsch beschriftet (`--architekt-abschluss` ohne "
              f"`--kaskade`, solange `.ralph-plan` auf die vorige zeigte): die "
              f"Zeile berichtigen. Diese Sitzung unter Kaskade {n} "
              f"nachzubuchen, buchte die vorige Kaskade doppelt.")
        return 3
    print(f"Kaskade {n}: {wer} ist NICHT gebucht (Kit-BL-332).")
    print(f"  `kosten.py sitzung-messen {s['pfad']}` druckt die "
          f"Buchungszeile; mit `--kaskade {n}` buchen.")
    return 3


def sitzungen_pruefen(projekt=".", ledger_pfad=None, seit=None, jetzt=None,
                      kaskade=None, umgebung=None):
    """Haelt die Sitzungs-Transkripte des Projekts gegen das Ledger (BL-279,
    BL-193 Weg 2): je Sitzung Betrag und Buchungsstand.

    Fenster: Sitzungen, die nach `seit` noch geschrieben wurden — Default ist
    der Tag VOR der aeltesten Ledger-Zeile (BL-382): Wer vor Mitternacht plant
    und danach das erste Mal bucht, stand sonst mit einer ungebuchten Sitzung
    da, und niemand sagte es. Rollen-Laeufe sind ausgenommen; sie bucht
    `--rollen-abschluss` ueber ihre Logs (BL-251).

    Die Agenten-CLI loescht ihre Protokolle nach 30 Tagen (BL-398). Darum zaehlt
    auch, was `protokolle.py` unter `.team-protokolle/` aufhob, wenn es dort
    etwas zu sagen gibt; was gebucht ist und nirgends mehr liegt, steht unter
    "verschwunden".

    Rueckgabe: {"sitzungen": [...], "rollen": <Anzahl ausgenommen>,
    "seit": <Fensteranfang>, "grenze": <juengster Tag einer Akteur-Zeile ohne
    Kennung, oder None>, "verschwunden": [<Tag der Buchung>, ...]}.

    status je Sitzung, die aelteste zuerst:
      "gebucht"         jede Antwort steht in einer Buchung mit Kennung
      "zuwachs"         gebucht, aber danach weitergelaufen (BL-252)
      "nicht gebucht"   keine Buchung traegt die Kennung (BL-193)
      "erwaehnt"        nur die Notiz einer Zeile nennt die Kennung —
                        Betrag nicht maschinell pruefbar
      "ohne zuordnung"  das Ledger traegt fuer diese Zeit Buchungen OHNE
                        Kennung (vor BL-247); ob sie darin steckt, sagt nur
                        der Mensch
      "laeuft"          die Sitzung, aus der geprueft wird (BL-332, siehe
                        `_diese_sitzung`)

    Mit `kaskade` (BL-332) gibt es keine Ausnahme; der Bericht traegt dann
    unter "kaskade" das Urteil ueber die juengste Sitzung
    (`_kaskade_pruefen`) — oder, BL-379, ueber die Planung, die unter N mit
    ihrem Transkript gebucht ist, gleich aus welchem Ordner
    (`planung_gebucht`). `umgebung` ist fuer Tests; Default os.environ.
    """
    ledger_pfad = ledger_pfad or os.path.join(projekt, ".budget-ledger")
    jetzt = jetzt or datetime.now(timezone.utc)
    zeilen = list(ledger_zeilen(ledger_pfad))
    if seit is None:
        tage = []
        for z in zeilen:
            try:
                tage.append(date.fromisoformat(z["datum"]))
            except (TypeError, ValueError):
                continue
        if tage:
            seit = datetime.combine(min(tage) - timedelta(days=1), datetime.min.time()).astimezone()
    # Ohne Kennung gebuchte Akteur-Zeilen (Architekt, Frank im Abo): bis zu
    # ihrem juengsten Tag kann eine Sitzung in ihnen stecken, ohne dass ein
    # Werkzeug es sehen kann.
    ohne_kennung = []
    for z in zeilen:
        if z["rolle"] in (None, "ralph", "roles"):
            continue
        quellen = (z["meta"] or {}).get("quellen", [])
        if any(q.get("transkript") for q in quellen):
            continue
        # Welle S4: Eine Zeile aus lauter Programmlaeufen (der Architekt ueber
        # sein Programm bucht jeden Lauf selbst) traegt keine Sitzung in sich.
        if quellen and all(q.get("laeufe") or q.get("stufen") for q in quellen):
            continue
        try:
            ohne_kennung.append(date.fromisoformat(z["datum"]))
        except (TypeError, ValueError):
            continue
    grenze = max(ohne_kennung) if ohne_kennung else None

    alle = transkripte_aus_projekt(projekt)
    rollen = [p for p in alle if ist_rollenlauf(p) is True]
    da = {transkript_kennung(p) for p in alle}
    aufgehoben = [p for p in glob.glob(os.path.join(glob.escape(projekt), ".team-protokolle", "*.jsonl"))
                  if transkript_kennung(p) not in da and ist_rollenlauf(p) is not True]
    da |= {transkript_kennung(p) for p in aufgehoben}
    verschwunden = [z["datum"] for z in zeilen
                    if any(q.get("transkript") and q["transkript"] not in da
                           for q in (z["meta"] or {}).get("quellen", []))]
    kandidaten = [p for p in alle + aufgehoben if p not in rollen
                  and (seit is None or os.path.getmtime(p) >= seit.timestamp())]
    kandidaten.sort(key=os.path.getmtime)
    ergebnis = []
    for pfad in kandidaten:
        kennung = transkript_kennung(pfad)
        info = {}
        je, antworten, _ = sitzung_messen(sitzungs_dateien(pfad), info=info)
        usd, _z, unbekannt = sitzung_kosten(je)
        geaendert = datetime.fromtimestamp(os.path.getmtime(pfad), timezone.utc)
        s = {"pfad": pfad, "kennung": kennung, "antworten": antworten,
             "usd": usd, "unbekannt": unbekannt,
             "erste": info.get("erste") or geaendert,
             "letzte": info.get("letzte") or geaendert,
             "gebucht_usd": 0.0, "gebucht_wo": [], "zuwachs_usd": 0.0,
             "zuwachs_antworten": 0, "diese": None}
        v = buchungsvorschlaege([pfad], ledger_pfad, None, jetzt,
                                vorab=(usd, antworten))[0]
        s["buchungen"] = v["gebucht"]
        if v["gebucht"]:
            s["gebucht_usd"] = v["gebucht_usd"]
            s["gebucht_wo"] = sorted({f"K{z['kaskade']} {z['rolle']}"
                                      for z, _ in v["gebucht"]})
            s["zuwachs_usd"], s["zuwachs_antworten"] = v["betrag"], v["antworten"]
            s["status"] = "zuwachs" if v["antworten"] else "gebucht"
        elif any(kennung in z["notiz"] or kennung[:8] in z["notiz"]
                 for z in zeilen):
            s["status"] = "erwaehnt"
        elif grenze is not None and s["letzte"].astimezone().date() <= grenze:
            s["status"] = "ohne zuordnung"
        else:
            s["status"] = "nicht gebucht"
        if pfad in aufgehoben and s["status"] not in ("zuwachs", "nicht gebucht"):
            continue  # BL-398: aufgehoben und in Ordnung, das braucht keine Zeile
        ergebnis.append(s)
    urteil = None
    if kaskade is not None:
        urteil = _kaskade_pruefen(ergebnis, kaskade,
                                  planung_gebucht(ledger_pfad, kaskade, projekt))
    else:
        _diese_sitzung(ergebnis, jetzt,
                       os.environ if umgebung is None else umgebung)
    return {"sitzungen": ergebnis, "rollen": len(rollen), "seit": seit,
            "grenze": grenze, "kaskade": urteil, "verschwunden": verschwunden}


def _protokolle_aufheben(projekt):
    """BL-398: Wer bucht, hebt das Protokoll gleich auf. Bis dahin lief `protokolle.py ablegen` erst am Ende des
    Closeouts, und die Agenten-CLI loescht ihre Protokolle nach 30 Tagen: Kam der Closeout spaeter, war weg, was die
    Aushaertung nach ihrer Buchung noch kostete. Die Buchung steht schon; geht das Aufheben nicht, bleibt es bei einem
    Satz."""
    try:
        import protokolle
        if protokolle.ignoriert(projekt, os.path.join(projekt, protokolle.ORDNER)):
            protokolle.ablegen(projekt)
    except (ImportError, OSError) as e:
        print(f"  Das Sitzungsprotokoll liess sich nicht aufheben: {e}. Von Hand: "
              f"`protokolle.py ablegen` (Kit-BL-398).", file=sys.stderr)


def _eichpunkt(pfad):
    """(log, total_cost_usd, modelUsage) eines headless-Logs — oder None,
    wenn es keine beiden Angaben traegt (dann ist es kein Eichpunkt, kein
    Befund)."""
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
    except (ValueError, OSError):
        return None
    if not isinstance(d, dict):
        return None
    # BL-352: Eine Programm-Stufe rechnet nicht nach dieser Preistabelle —
    # lokal kostet sie nichts, entfernt rechnet ihr Anbieter. Ihr Modell ist
    # keine Luecke der Tabelle, und ihr Betrag kein Eichpunkt.
    if programm_daten(d):
        return None
    gemeldet = d.get("total_cost_usd")
    nutzung = d.get("modelUsage")
    if gemeldet is None or not isinstance(nutzung, dict) or not nutzung:
        return None
    return d, gemeldet, nutzung


def _cache_aufteilung(d, nutzung):
    """BL-339 (a): {modell: (cache_write_5m, cache_write_1h)} — die Laufzeit
    der Cache-Erstellung je Modell, wo das Log sie hergibt.

    `modelUsage` traegt die Cache-Erstellung als EINE Summe je Modell; die
    Aufteilung nach Laufzeit steht in `usage.cache_creation` des Logs. Sie
    gilt nur, wenn deren Summe der von `modelUsage` gleich ist — sonst meint
    `usage` etwas anderes (etwa nur den letzten Turn). Je Modell zuordnen
    laesst sie sich, wenn eine der beiden Laufzeiten leer ist (dann gilt die
    andere fuer alle) oder nur EIN Modell Cache geschrieben hat. Sonst: {} —
    und es bleibt beim Intervall aus BL-218."""
    usage = d.get("usage")
    erstellung = usage.get("cache_creation") if isinstance(usage, dict) else None
    if not isinstance(erstellung, dict):
        return {}
    try:
        s5 = int(erstellung.get("ephemeral_5m_input_tokens") or 0)
        s1 = int(erstellung.get("ephemeral_1h_input_tokens") or 0)
        je = {m: int(u.get("cacheCreationInputTokens") or 0)
              for m, u in nutzung.items() if isinstance(u, dict)}
    except (TypeError, ValueError):
        return {}
    if s5 + s1 != sum(je.values()):
        return {}
    if s5 == 0:
        return {m: (0, n) for m, n in je.items()}
    if s1 == 0:
        return {m: (n, 0) for m, n in je.items()}
    mit = [m for m, n in je.items() if n]
    if len(mit) == 1:
        return {m: ((s5, s1) if m == mit[0] else (0, 0)) for m in je}
    return {}


def _modell_grenzen(modell, u, aufteilung):
    """(lo, hi) in USD fuer die Token EINES Modells aus `modelUsage` — oder
    None, wenn das Modell keinen Preis hat.

    Zwei Unbekannte weiten den Punkt zum Intervall: die Laufzeit der
    Cache-Erstellung, wo das Log sie nicht hergibt (BL-218; sonst ein Punkt,
    BL-339), und die Preisstufe eines Modells, dessen Preis an der Laenge der
    Anfrage haengt (BL-371): `modelUsage` summiert ueber alle Anfragen. Liegt
    schon die Summe der Promptlaengen nicht ueber der Grenze, lag es keine
    einzelne Anfrage; sonst reicht das Intervall bis zum oberen Satz."""
    if not isinstance(u, dict):
        return None
    preis = modell_basispreis(modell)
    if preis is None:
        return None
    if modell in aufteilung:
        k = _modelusage_kuebel(u, "cache_write_5m")
        k["cache_write_5m"], k["cache_write_1h"] = aufteilung[modell]
        kuebel = [k]
    else:
        kuebel = [_modelusage_kuebel(u, art)
                  for art in ("cache_write_5m", "cache_write_1h")]
    preise = [preis]
    stufe = PREISSTUFEN.get(tabellen_name(modell, PREISSTUFEN))
    if stufe:
        k = kuebel[0]
        if (k["input"] + k["cache_read"] + k["cache_write_5m"]
                + k["cache_write_1h"]) > stufe[0]:
            preise.append(stufe[1])
    betraege = [kosten_aus_tokens(k, p, modell) for k in kuebel for p in preise]
    return min(betraege), max(betraege)


def eichung_je_modell(logs):
    """BL-339 (b) und (c): dieselbe Nachrechnung JE MODELL.

    Geurteilt wurde bis hierher nur ueber den Betrag des ganzen Logs. Zwei
    Folgen, beide im Feld: Ein Log mit einem Modell ohne Preis fiel still aus
    der Eichung (38 von 86, weil jeder Rollen-Lauf einen kleinen
    Haiku-5.5-Anteil trug), und ein Modell, das nie allein laeuft, war fuer
    die Diagnose unsichtbar. Das Log traegt den Betrag aber je Modell
    (`modelUsage.<modell>.costUSD`; bei einem Einmodell-Lauf ist es
    `total_cost_usd`).

    Rueckgabe: {"je_modell": {modell: {"n": Laeufe, "abweichend": [(pfad,
    gemeldet, gerechnet, rel)]}}, "ohne_preis": {modell: Laeufe},
    "logs_ohne_preis": Laeufe mit einem Modell ohne Preis, "logs": Laeufe
    mit Eichpunkt, "geprueft": Laeufe, von denen ein Modell nachgerechnet
    ist}. Ohne Preis zaehlt ein Modell nur mit Token (BL-334)."""
    je_modell, ohne_preis = {}, {}
    logs_ohne = geprueft = mit_eichpunkt = 0
    for pfad in logs:
        eintrag = _eichpunkt(pfad)
        if eintrag is None:
            continue
        d, gemeldet, nutzung = eintrag
        mit_eichpunkt += 1
        aufteilung = _cache_aufteilung(d, nutzung)
        fehlt = nachgerechnet = False
        for modell, u in nutzung.items():
            if not isinstance(u, dict):
                continue
            grenzen = _modell_grenzen(modell, u, aufteilung)
            if grenzen is None:
                if any(_modelusage_kuebel(u, "cache_write_5m").values()):
                    ohne_preis[modell] = ohne_preis.get(modell, 0) + 1
                    fehlt = True
                continue
            betrag = u.get("costUSD")
            if isinstance(betrag, bool) or not isinstance(betrag, (int, float)):
                betrag = gemeldet if len(nutzung) == 1 else None
            if betrag is None:
                continue
            nachgerechnet = True
            s = je_modell.setdefault(modell, {"n": 0, "abweichend": []})
            s["n"] += 1
            lo, hi = grenzen
            if lo <= betrag <= hi:
                continue
            gerechnet = lo if betrag < lo else hi
            rel = abs(gerechnet - betrag) / (betrag if betrag else 1.0)
            if rel > PREIS_TOLERANZ:
                s["abweichend"].append((pfad, betrag, gerechnet, rel))
        logs_ohne += fehlt
        geprueft += nachgerechnet
    return {"je_modell": je_modell, "ohne_preis": ohne_preis,
            "logs_ohne_preis": logs_ohne, "logs": mit_eichpunkt,
            "geprueft": geprueft}


def preise_nachrechnen(logs):
    """Rechnet die headless-Logs mit DEMSELBEN Code nach und vergleicht.

    Das ist die Gegenprobe, die die Messung erst gueltig macht. Die Logs des
    Kits (.ralph-logs/*.json, .team-logs/*.json) tragen BEIDES: dieselbe
    usage-Struktur wie das Transkript UND den abgerechneten `total_cost_usd`,
    je Modell aufgeschluesselt in `modelUsage`. Das sind fertige Eichpunkte —
    ohne sie waere die Preistabelle eine Behauptung.

    Weicht die Rechnung ab, ist die Tabelle veraltet, und das WERKZEUG SAGT DAS,
    statt eine falsche Zahl zu buchen. Genau diese Richtung ist der Punkt: Der
    teure Fehler ist nicht die falsche Zahl, sondern die falsche Zahl, die wie
    eine Messung aussieht.

    Rueckgabe: Liste von (pfad, gemeldet_usd, gerechnet_usd, abweichung_relativ)
    — nur fuer Logs, die BEIDE Angaben tragen. Ein Log ohne modelUsage ist
    kein Befund, sondern nur kein Eichpunkt.
    """
    befunde = []
    for pfad in logs:
        eintrag = _eichpunkt(pfad)
        if eintrag is None:
            continue
        d, gemeldet, nutzung = eintrag
        # BL-152: Die beiden Kuebel-Formate haben VERSCHIEDENE HERKUNFT und
        # duerfen nicht in eine Funktion gezwaengt werden. `_usage_addieren`
        # liest die `usage`-Struktur des TRANSKRIPTS (snake_case); hier steht
        # `modelUsage` aus dem headless-Log, und das traegt camelCase. Der
        # Leser fragte bis hierher nach `input_tokens`, wo `inputTokens`
        # stand — jeder Kuebel blieb auf 0, `gerechnet` wurde 0.0000, und die
        # Abweichung war IMMER exakt 100 %, unabhaengig davon, ob die Tabelle
        # stimmte. Die Warnung zeigte also genau dorthin, wo der Fehler nicht
        # war, und riet von einer Buchung ab, die in Ordnung gewesen waere.
        #
        # Nachgemessen an 920 abgerechneten Laeufen aus vier Feldprojekten:
        # mit den richtigen Schluesseln reproduzieren ALLE 920 den
        # abgerechneten Betrag auf ein Promille; mit den alten war es keiner.
        nenner = gemeldet if gemeldet else 1.0
        # BL-339 (a): Traegt das Log die Laufzeit der Cache-Erstellung selbst,
        # gilt sie — das Intervall unten bleibt nur der Rueckfall.
        aufteilung = _cache_aufteilung(d, nutzung)
        lo = hi = 0.0
        vollstaendig = True
        for modell, u in nutzung.items():
            grenzen = _modell_grenzen(modell, u, aufteilung)
            if grenzen is None:
                vollstaendig = False
                break
            lo += grenzen[0]
            hi += grenzen[1]
        if not vollstaendig:
            continue
        # Die KLEINERE der beiden Abweichungen zaehlt — und das ist keine
        # Nachsicht, sondern die Beseitigung einer Unbekannten, die diese
        # Funktion gar nicht beobachten kann.
        #
        # `modelUsage` traegt die Cache-Erstellung als EINE Summe, ohne die
        # 5m/1h-Aufteilung, die das Transkript hergibt. Die beiden Saetze
        # unterscheiden sich (Faktor 2,00 gegen 1,25), also braucht es eine
        # Annahme. Gemessen an denselben 920 Laeufen zerfaellt das sauber in
        # zwei Gruppen:
        #
        #     808 Abo-Laeufe          1h trifft, 5m nicht
        #     112 API-Fallback-Laeufe 110 mal 5m, 2 mal 1h
        #
        # Eine FESTE Annahme ist damit fuer eine der beiden Gruppen immer
        # falsch: "immer 1h" haette 110 von 920 Laeufen als "Preistabelle
        # veraltet" gemeldet — ein leiserer Fehlalarm als vorher, aber
        # derselbe Fehler. Ein Waechter mit Fehlalarmen wird abgeschaltet
        # (Bauart BL-14).
        #
        # Die Erkennung an der Laufart festzumachen (der Dateiname traegt
        # "-api-fallback") waere die naheliegende Alternative und ist
        # nachweislich schlechter: 2 der 112 Fallback-Laeufe rechnen mit 1h ab.
        #
        # Der Waechter bleibt dadurch scharf, ebenfalls gemessen: Eine um 5 %
        # verstellte Preistabelle wird bei 920 von 920 Laeufen erkannt, eine um
        # 20 % verstellte bei 907. Die Annahme betrifft nur EINEN Kuebel; der
        # Basispreis, um den es bei einer Preisaenderung geht, steckt in allen.
        #
        # BL-218: Bis 2.13.1 stand hier `min(abweichungen)` — die BESSERE der
        # beiden Reinformen. Das ist genau dann falsch, wenn ein Lauf beide
        # Laufzeiten enthaelt: Seine abgerechnete Summe liegt ZWISCHEN den
        # Reinformen und trifft keine von beiden. Im Feld hat das zwei von 140
        # Laeufen als "Preistabelle stimmt nicht mehr" gemeldet (1,2 % und
        # 3,2 %); nach dem 1h-Anteil aufgeloest ging beides exakt auf (77 %
        # bzw. 74 %). Der Waechter verbot damit eine RICHTIGE Buchung — und
        # die Zahl waechst monoton, weil logs_einsammeln() auch das Archiv
        # liest und ein einmal abweichender Altlauf fuer immer im Nenner
        # bleibt.
        #
        # Deshalb wird jetzt das INTERVALL geprueft statt eines Punktes: Die
        # Kosten sind im 1h-Anteil linear, also ist jede Mischung eine
        # Konvexkombination der beiden Reinformen. Ein Betrag INNERHALB der
        # Grenzen ist erklaerbar und damit kein Befund; nur ein Betrag
        # AUSSERHALB beweist eine falsche Tabelle.
        #
        # Was das kostet, ehrlich benannt: Der Basispreis skaliert BEIDE
        # Grenzen, ein Betrag ausserhalb bleibt also ausserhalb — aber eine
        # Preisaenderung, die kleiner ist als die halbe Intervallbreite, kann
        # jetzt innerhalb landen. Die Intervallbreite ist die 1h/5m-Differenz
        # EINES Kuebels; sie ist gross genug, dass das bei
        # cache-write-lastigen Laeufen vorkommen kann. Der Tausch ist trotzdem
        # richtig herum: Ein Waechter mit Fehlalarmen wird abgeschaltet
        # (BL-14), und ein abgeschalteter Waechter faengt gar nichts mehr.
        #
        # BL-339: Genau diese halbe Intervallbreite hat im Feld einen falschen
        # Cache-Read-Satz verschluckt — 0,1 statt 0,05 bei Sonnet 5.5, solange
        # Cache-Read hoechstens etwa das 15-Fache von Cache-Write war. Dabei
        # trugen alle Logs die Laufzeit in `usage.cache_creation`; wo sie sie
        # tragen, ist das Intervall jetzt ein Punkt (`_cache_aufteilung`).
        if lo <= gemeldet <= hi:
            rel, gerechnet = 0.0, gemeldet
        else:
            gerechnet = lo if gemeldet < lo else hi
            rel = abs(gerechnet - gemeldet) / nenner
        befunde.append((pfad, gemeldet, gerechnet, rel))
    return befunde


def preis_versatz(logs, schief, gesamt):
    """Streuung oder Versatz? — die Frage, die vor dem Buchungsverbot steht.

    BL-213/BL-218: Der Waechter meldete bisher jede Abweichung als
    "Preistabelle stimmt nicht mehr". Das ist eine Aussage ueber die TABELLE,
    getroffen aus dem Verhalten EINZELNER Laeufe. Im Feld hiess das zweimal
    dasselbe: 103 von 104 Laeufen reproduzierten sich exakt, einer nicht —
    und der Rat ("Tabelle nachziehen") haette 103 richtige Laeufe falsch
    gemacht.

    Ein falscher Tabellensatz trifft JEDEN Lauf des betroffenen Modells, nicht
    einen. Drei Belege dafuer, die beiden ersten unabhaengig voneinander:

      1. `preis_diagnose` rechnet den impliziten Satz aus den Einmodell-Laeufen
         zurueck. Liegt der Tabellenwert INNERHALB der so belegten Spanne, ist
         die Tabelle nicht die plausible Ursache — ein einzelner Ausreisser
         weitet die Spanne, ein Versatz verschiebt sie. Genau dieser
         Widerspruch (Diagnose schweigt, Zeile darueber behauptet "veraltet")
         stand im Feld stumm in der Ausgabe.
      2. Der ANTEIL der abweichenden Laeufe. Er traegt auch dort, wo es keine
         Einmodell-Laeufe gibt und die Diagnose deshalb nichts sagen kann.
      3. BL-339 (b): derselbe Anteil JE MODELL, fuer jedes Modell, das die
         Diagnose nicht deckt, weil es nie allein laeuft. Ueber das ganze Log
         geurteilt, verschwindet ein Modell, dessen Laeufe ausnahmslos
         abweichen, im Intervall eines anderen.

    Rueckgabe: (ist_versatz, [modell, …]) — die Modelle, deren Tabellensatz
    ausserhalb der belegten Spanne liegt.
    """
    verdaechtig = []
    gedeckt = set()
    for modell, (dlo, dhi, tabelle, _n) in preis_diagnose(logs).items():
        if tabelle is None:
            continue
        gedeckt.add(modell)
        if not (dlo <= tabelle <= dhi):
            verdaechtig.append(modell)
    # Zwei Laeufe mindestens: Ein einzelner widerspruechlicher Lauf ist ein
    # Ausreisser, keine Aussage ueber die Tabelle (BL-213).
    for modell, s in eichung_je_modell(logs)["je_modell"].items():
        if modell in gedeckt:
            continue
        if s["n"] >= 2 and 2 * len(s["abweichend"]) > s["n"]:
            verdaechtig.append(modell)
    if verdaechtig:
        return True, sorted(verdaechtig)
    # Ohne belastbare Diagnose bleibt der Anteil. Eine Mehrheit abweichender
    # Laeufe ist kein Ausreisser mehr — im Feld waren es 78 von 79 (BL-211).
    if not gedeckt and gesamt and len(schief) > gesamt / 2:
        return True, []
    return False, []


def preis_diagnose(logs):
    """WELCHER Basispreis liegt wie weit daneben? — aus EINMODELL-Laeufen.

    BL-166, der wichtigere Teil. Die Eichung wusste bereits, dass etwas nicht
    stimmt, und verweigerte regelkonform die Buchung. Sie sagte aber nicht,
    WAS nicht stimmt — und liess den Betreiber damit vor einer Tabelle stehen,
    die er von Hand gegen die Preisseite des Anbieters abgleichen musste, ohne
    zu wissen, welche Zeile. Ein Werkzeug, das einen Fehler erkennt und ihn
    nicht benennen kann, verschiebt die Arbeit nur.

    DIE RECHNUNG IST EXAKT, NICHT GESCHAETZT: Die Gesamtkosten sind in `preis`
    LINEAR (jeder Kuebel wird mit `preis * faktor` multipliziert). Der
    implizite Satz ist also `gemeldet / kosten_aus_tokens(kuebel, 1.0)` — die
    Rechnung mit Basispreis 1.0 liefert genau die Summe der Faktoren.

    NUR EINMODELL-LAEUFE: Trägt ein Log zwei Modelle, ist die Aufteilung des
    abgerechneten Betrags auf die beiden Saetze unterbestimmt — jede Zuweisung
    waere geraten. Eine geratene Zahl ist hier genau der Fehler, den BL-141
    abtraegt: Sie sieht aus wie eine Messung.

    Rueckgabe: {modell: (implizit_min, implizit_max, tabelle, anzahl)}. Zwei
    Werte, weil `modelUsage` die Cache-Erstellung als EINE Summe fuehrt und
    die 5m/1h-Annahme offenbleibt (siehe `preise_nachrechnen`) — die Spanne
    sagt ehrlich, wie genau die Aussage ist. Traegt das Log die Laufzeit
    selbst, ist es ein Wert je Log (BL-339, a). Ein Lauf eines Modells mit
    Preisstufe, dessen Promptlaengen zusammen ueber der Grenze liegen, zaehlt
    nicht: Welcher Teil zu welchem Satz lief, sagt das Log nicht (BL-371).
    """
    je_modell = {}
    for pfad in logs:
        eintrag = _eichpunkt(pfad)
        if eintrag is None:
            continue
        d, gemeldet, nutzung = eintrag
        if not gemeldet or len(nutzung) != 1:
            continue
        modell, u = next(iter(nutzung.items()))
        if not isinstance(u, dict):
            continue
        aufteilung = _cache_aufteilung(d, nutzung)
        if modell in aufteilung:
            k = _modelusage_kuebel(u, "cache_write_5m")
            k["cache_write_5m"], k["cache_write_1h"] = aufteilung[modell]
            kuebel = [k]
        else:
            kuebel = [_modelusage_kuebel(u, art)
                      for art in ("cache_write_1h", "cache_write_5m")]
        stufe = PREISSTUFEN.get(tabellen_name(modell, PREISSTUFEN))
        k = kuebel[0]
        if stufe and (k["input"] + k["cache_read"] + k["cache_write_5m"]
                      + k["cache_write_1h"]) > stufe[0]:
            continue
        saetze = []
        for k in kuebel:
            einheiten = kosten_aus_tokens(k, 1.0, modell)
            if einheiten > 0:
                saetze.append(gemeldet / einheiten)
        if saetze:
            e = je_modell.setdefault(modell, {"saetze": [], "logs": 0})
            e["saetze"].extend(saetze)
            e["logs"] += 1

    ergebnis = {}
    for modell, e in je_modell.items():
        ergebnis[modell] = (min(e["saetze"]), max(e["saetze"]),
                            modell_basispreis(modell), e["logs"])
    return ergebnis


# Wieviel Abweichung noch Rundung ist. Die acht Feld-Laeufe reproduzierten auf
# 4e-16 genau; ein Promille ist dagegen sehr grosszuegig und trifft trotzdem
# jede echte Preisaenderung, weil die in Sprüngen von 20 % und mehr kommt.
PREIS_TOLERANZ = 0.001


def logs_einsammeln(repo="."):
    """Alle headless-Logs des Projekts, archivierte eingeschlossen."""
    treffer = []
    for ordner in (".ralph-logs", ".team-logs"):
        wurzel = os.path.join(repo, ordner)
        if not os.path.isdir(wurzel):
            continue
        for pfad, _, dateien in os.walk(wurzel):
            treffer.extend(os.path.join(pfad, d) for d in sorted(dateien)
                           if d.endswith(".json"))
    return sorted(treffer)


def kaskade_aus_plan(repo="."):
    """Leitet die Kaskaden-Nummer aus der Zeiger-Datei .ralph-plan ab (Muster
    "<praefix><N>-..." im Dateinamen, Praefixe aus PLAN_PRAEFIXE). None, wenn
    die Datei fehlt oder das Muster nicht passt — der Aufrufer verlangt dann
    ein explizites --kaskade.

    BL-321: Hier stand bis dahin nur `ralph-kaskade-` — die halbe Umstellung
    aus BL-202, gegen die PLAN_PRAEFIXE gebaut wurde. Ein Plan nach der
    Benennung der Vorlage (`team-kaskade-N-…`) bekam keine Nummer, und der
    Kostenabschluss verlangte `--kaskade` von Hand. Der Regex entsteht deshalb
    aus derselben Liste wie jede andere Plan-Erkennung."""
    pfad = os.path.join(repo, ".ralph-plan")
    if not os.path.isfile(pfad):
        return None
    inhalt = open(pfad, encoding="utf-8").read().strip()
    praefixe = "|".join(re.escape(p) for p in PLAN_PRAEFIXE)
    treffer = re.search(rf"(?:{praefixe})(\d+)-", inhalt)
    return treffer.group(1) if treffer else None


# Wartefrist der Ledger-Sperre auf der Windows-Bahn (BL-125). POSIX `flock`
# wartet von sich aus unbegrenzt; die Windows-Bytebereichssperre kennt kein
# blockierendes Warten mit offenem Ende, das sich unterbrechen liesse
# (msvcrt.LK_LOCK wartet stur 10 Sekunden und wirft dann), also wird hier
# selbst gepollt. 30 Sekunden sind grosszuegig gegen den echten kritischen
# Bereich — Lesen, Zeile ersetzen, Temp-Datei schreiben, os.replace, also
# Millisekunden — und kurz genug, dass ein haengengebliebener Prozess einen
# Lauf nicht unbemerkt stillstehen laesst.
_LEDGER_LOCK_FRIST_S = 30.0
_LEDGER_LOCK_TAKT_S = 0.02


def _lock_belegen(fd, lock_pfad):
    """Belegt die Sperre exklusiv — POSIX per `flock`, Windows per
    Bytebereichssperre auf Byte 0 derselben Lock-Datei. Beide Wege sperren
    handle-bezogen, also auch zwischen zwei Threads DESSELBEN Prozesses
    (der Fall, den test_hm48_ledger_lock_race.py stellt).

    Fehlt beides, wird NICHT ungesichert weitergeschrieben: Der Aufrufer
    bekommt einen Fehler an der Stelle, an der die Zusicherung endet."""
    if fcntl is not None:
        fcntl.flock(fd, fcntl.LOCK_EX)
        return
    if msvcrt is not None:
        frist = time.monotonic() + _LEDGER_LOCK_FRIST_S
        while True:
            try:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                return
            except OSError:
                if time.monotonic() >= frist:
                    raise OSError(
                        f"Ledger-Sperre '{lock_pfad}' war "
                        f"{int(_LEDGER_LOCK_FRIST_S)} Sekunden lang von einem "
                        "anderen Prozess gehalten — es wurde NICHTS "
                        "geschrieben. Laeuft noch ein zweiter "
                        "Abschluss-Aufruf? Wenn nicht, ist die Lock-Datei "
                        "verwaist und kann von Hand entfernt werden.")
                time.sleep(_LEDGER_LOCK_TAKT_S)
    raise OSError(
        "Kein Sperrmechanismus verfuegbar (weder fcntl noch msvcrt). Der "
        "Ledger wird bewusst NICHT ohne Sperre geschrieben: Zwei "
        "ueberlappende Abschluss-Aufrufe koennten sich sonst gegenseitig "
        "eine gerade geschriebene Zeile herausreissen (HM-48).")


def _lock_freigeben(fd):
    """Gegenstueck zu _lock_belegen(). Auf beiden Bahnen faellt die Sperre
    zwar auch mit dem os.close() weg; sie wird trotzdem ausdruecklich
    freigegeben, damit die Freigabe an einer greppbaren Stelle steht."""
    if fcntl is not None:
        fcntl.flock(fd, fcntl.LOCK_UN)
    elif msvcrt is not None:
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)


@contextlib.contextmanager
def _ledger_lock(pfad):
    """Interprozess-Sperre um den Lesen+Schreiben-Kritikbereich von
    _ledger_zeile_setzen() (HM-48): eine exklusive Sperre auf eine feste
    Lock-Datei neben dem Ledger, gehalten fuer die volle
    Read-Modify-Write-Spanne. Serialisiert konkurrierende kosten.py-Prozesse
    (egal ob direkt oder ueber team-status.sh/team/lib.sh aufgerufen)
    unabhaengig vom Aufrufer, statt sich auf eine Sperre der Shell-Seite
    (team_lock()) zu verlassen, die ohnehin nicht fuer alle drei
    Abschluss-Kommandos genutzt wurde.

    WELCHER Mechanismus das ist, entscheidet _lock_belegen() zur Laufzeit
    (BL-125) — die Zusicherung ist auf beiden Bahnen dieselbe."""
    lock_pfad = pfad + ".lock"
    fd = os.open(lock_pfad, os.O_CREAT | os.O_RDWR, 0o644)
    try:
        _lock_belegen(fd, lock_pfad)
    except BaseException:
        # Nicht belegt heisst: nicht freigeben. Ein LOCK_UN/LK_UNLCK auf
        # eine nie gehaltene Sperre ist auf der Windows-Bahn selbst ein
        # Fehler und wuerde die eigentliche Ursache verdecken.
        os.close(fd)
        raise
    try:
        yield
    finally:
        _lock_freigeben(fd)
        os.close(fd)


# Kit-BL-744: Unter Windows laesst sich eine Datei nicht ersetzen, solange ein
# anderes Programm sie offen hat — wer das Kassenbuch gerade liest, oder der
# Virenscanner. Das dauert Millisekunden; eine Buchung scheiterte daran ganz.
_ERSETZEN_FRIST_S = 5.0
_ERSETZEN_TAKT_S = 0.02


def _ersetzen(quelle, ziel):
    """os.replace(), unter Windows mit Geduld: Es wartet, bis der andere die
    Datei schliesst, hoechstens _ERSETZEN_FRIST_S Sekunden. Sonst und danach
    gilt der Fehler wie bei os.replace()."""
    frist = time.monotonic() + _ERSETZEN_FRIST_S
    while True:
        try:
            os.replace(quelle, ziel)
            return
        except PermissionError as fehler:
            if os.name != "nt":
                raise
            if time.monotonic() >= frist:
                raise OSError(
                    f"'{ziel}' liess sich {int(_ERSETZEN_FRIST_S)} Sekunden "
                    f"lang nicht ersetzen ({fehler}) — es wurde NICHTS "
                    f"geschrieben. Hat ein anderes Programm die Datei offen? "
                    f"Dort schliessen, dann denselben Befehl noch einmal.")
        time.sleep(_ERSETZEN_TAKT_S)


def _ledger_zeile_setzen(zeile_neu, match_fn, pfad=".budget-ledger",
                          merge_fn=None):
    """Gemeinsame atomare Schreiblogik fuer akteur_abschluss()/
    rollen_abschluss() (Stufe 54 — vermeidet zwei divergierende
    Atomizitaets-Implementierungen, HM-35/HM-36-Klasse). Haengt zeile_neu an
    und ersetzt dabei jede bestehende Nicht-Kommentar-Zeile, fuer die
    match_fn(felder) True liefert (felder = die "|"-getrennten, gestrippten
    Werte der Zeile). Treffen MEHR ALS EINE bestehende Zeile auf match_fn zu,
    wird NICHTS geschrieben und stattdessen ValueError geworfen (HM-47) --
    .budget-ledger enthaelt real bereits mehrere eigenstaendige Zeilen
    derselben Kaskade/Rolle (z. B. spaeter nachgetragene Restlogs), und ein
    "ersetzt alle Treffer"-Verhalten wuerde solche Zeilen kommentarlos
    verschlucken statt nur die eine gemeinte Buchung zu korrigieren. Schreibt
    sonst atomar per Temp-Datei + os.replace(). Gibt True zurueck, wenn eine
    vorhandene Zeile ersetzt wurde, sonst False (neu angelegt).

    merge_fn (BL-5, optional): wird mit den Feldern der EINEN bestehenden
    Treffer-Zeile aufgerufen und liefert die Zeile, die stattdessen
    geschrieben wird -- so kann der Aufrufer den Altwert BERUECKSICHTIGEN
    (addieren) oder den Vorgang ABBRECHEN (ValueError werfen), statt ihn
    blind zu ueberschreiben. Der Aufruf passiert INNERHALB des Ledger-Locks
    und VOR jedem Schreibzugriff: Wirft merge_fn, bleibt die Datei
    unangetastet. Ohne merge_fn bleibt das Verhalten unveraendert
    (Ersetzen) — akteur_abschluss() braucht genau das, weil dort ein
    absoluter, extern gemessener USD-Wert uebergeben wird."""
    with _ledger_lock(pfad):
        bestehend = []
        if os.path.isfile(pfad):
            with open(pfad, encoding="utf-8") as fh:
                bestehend = fh.readlines()

        treffer = 0
        for rohzeile in bestehend:
            stripped = rohzeile.strip()
            if not stripped or stripped.startswith("#"):
                continue
            felder = [f.strip() for f in stripped.split("|")]
            if match_fn(felder):
                treffer += 1
        if treffer > 1:
            raise ValueError(
                f"{treffer} bestehende Zeilen in '{pfad}' passen auf dieselbe "
                "Kaskade/Rolle -- Ersetzung ist mehrdeutig, es wird NICHTS "
                "geschrieben. Bei mehreren legitim koexistierenden Zeilen (z. B. "
                "nachgetragener Restlog) die betroffene Zeile stattdessen von "
                "Hand in .budget-ledger korrigieren.")

        behalten = []
        ersetzt = False
        zeile_final = zeile_neu
        for rohzeile in bestehend:
            stripped = rohzeile.strip()
            if not stripped or stripped.startswith("#"):
                behalten.append(rohzeile)
                continue
            felder = [f.strip() for f in stripped.split("|")]
            if match_fn(felder):
                ersetzt = True
                # BL-5: Vor JEDEM Schreibzugriff -- wirft merge_fn, bleibt
                # die Datei unangetastet (Temp-Datei ist noch nicht angelegt).
                if merge_fn is not None:
                    zeile_final = merge_fn(felder)
                continue
            behalten.append(rohzeile)

        if behalten and not behalten[-1].endswith("\n"):
            behalten[-1] += "\n"
        behalten.append(zeile_final)

        ziel_verzeichnis = os.path.dirname(os.path.abspath(pfad)) or "."
        fd, tmp_pfad = tempfile.mkstemp(
            prefix=".budget-ledger.", suffix=".tmp", dir=ziel_verzeichnis)
        try:
            # BL-129: newline="" UND encoding. Ohne newline="" uebersetzt der
            # Textmodus jedes "\n" in os.linesep — unter Windows also in
            # "\r\n". Damit bekaeme JEDE Zeile des Ledgers ein CR-Byte, die
            # Kopfzeile eingeschlossen, und zwar bei jedem Schreibzugriff neu.
            # Genau dieses Byte ist der Schaden, gegen den HM-36/HM-37/HM-38
            # die Feldwerte sanitisieren: Beim naechsten Einlesen unter
            # universal newlines wird es als Zeilenumbruch gelesen und
            # zerlegt die Zeile. Die Sanitisierung deckt den Fall nicht ab,
            # weil das CR dort nicht aus einem Feldwert kommt, sondern aus der
            # Plattform — sie greift eine Schicht zu frueh.
            # Ohne encoding gilt die Locale-Kodierung des Wirts; auf einem
            # deutschen Windows ist das cp1252, und ein Umlaut in einer Notiz
            # macht aus dem Ledger entweder Mojibake oder einen
            # UnicodeDecodeError beim naechsten Lesen (Bauart BL-125).
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
                fh.writelines(behalten)
                fh.flush()
                os.fsync(fh.fileno())
            _ersetzen(tmp_pfad, pfad)
        except BaseException:
            if os.path.exists(tmp_pfad):
                os.remove(tmp_pfad)
            raise

        return ersetzt


def _sanitize_pipe_feld(wert):
    """Haertet einen einzelnen Ledger-Feldwert gegen `|`/CR/LF (HM-36/HM-38):
    ein `|` wuerde das 7-Feld-Schema um zusaetzliche Spalten erweitern, ein
    Zeilenumbruch eine zweite, frei erfundene Zeile erzeugen. Gemeinsamer
    Helfer fuer akteur_abschluss() UND rollen_abschluss(), damit die Haertung
    nicht pro Funktion einzeln (und wie bei HM-38 unvollstaendig) dupliziert
    wird."""
    wert = str(wert).strip() if wert else ""
    return wert.replace("|", "/").replace("\r", " ").replace("\n", " ").strip()


def _ohne_vorspann(notiz, vorspann):
    """Die Notiz ohne einen fuehrenden Vorspann ("Rollen:", "Rollen —").

    BL-317: Der Vorspann entsteht in rollen_abschluss() aus der Zielrolle
    (BL-19) — und wurde der Notiz ohne Pruefung vorangestellt. Das Briefing
    zeigt die abgeleitete Form selbst (`Bau: K3 chat`), also schreibt der
    Architekt sie auch so; im Feld standen danach vier Zeilen mit
    "Rollen: Rollen: …" und "Bau: Bau: …"."""
    m = re.match(rf"\s*{re.escape(vorspann)}\s*(?::|—)\s*", notiz,
                 re.IGNORECASE)
    return notiz[m.end():] if m else notiz


def _notiz_fortschreiben(felder, neu, alt, alt_auth, vorspann=None):
    """Die Notiz einer Summenzeile (`--addieren`): die alte, dann die neue.

    BL-317: Die Summen-Notiz entstand nur aus der NEUEN Notiz plus
    "(addiert auf Bestand …)" — die Notiz der Altzeile wurde nie gelesen. Im
    Feld trugen danach elf Zeilen nur noch die Beschreibung der letzten
    Sitzung, darunter die Architekten-Zeilen aller sieben Kaskaden, die aus je
    fuenf bis acht Sitzungen entstehen. Betraege, Quellen und
    `--ledger-pruefen` blieben stimmig; gemeldet hat den Verlust nichts.

    Deshalb wird angehaengt statt ersetzt — und NICHT gekuerzt: Eine lange
    Notiz ist ein sichtbarer Befund, eine abgeschnittene waere derselbe stille
    Verlust an anderer Stelle. Steht der Vorspann schon vorn in der Altzeile,
    wird er im angehaengten Teil nicht wiederholt."""
    alt_notiz = felder[6].strip() if len(felder) > 6 else ""
    zusatz = f"addiert auf Bestand {alt:.4f} USD, auth {alt_auth or '—'}"
    if alt_notiz and vorspann:
        neu = _ohne_vorspann(neu, vorspann)
    if alt_notiz and neu:
        return f"{alt_notiz}; {neu} ({zusatz})"
    if alt_notiz:
        return f"{alt_notiz}; {zusatz}"
    if neu:
        return f"{neu} ({zusatz})"
    return zusatz


def _notiz_aus_datei(pfad):
    """Notiztext aus einer Datei (BL-249, BL-245) — oder None mit Meldung.

    Die Notiz ist die einzige Prosa-Spur je Ledger-Zeile und zitiert deshalb
    naturgemaess Log-Ausgaben und `result`-Felder. Auf der Kommandozeile
    zerlegte ein doppeltes Anfuehrungszeichen darin den Aufruf in Schalter
    (BL-245), und `--addieren` braucht den ganzen bisherigen Text, der mit
    jedem Nachlauf waechst — bis an die 8191-Zeichen-Grenze von cmd.exe
    (BL-249). Aus einer Datei gelesen muss der Text durch keine Shell.
    Zeilenumbrueche werden zu Leerzeichen: Eine Ledger-Zeile ist EINE Zeile."""
    try:
        with open(pfad, encoding="utf-8-sig") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"Fehler: --notiz-datei '{pfad}' ist nicht lesbar ({exc}).",
              file=sys.stderr)
        return None
    return " ".join(text.split())


def _bestand_meldung(kaskade, rolle, alt, usd):
    """Der Text des BL-5-Abbruchs — an EINER Stelle, weil ihn die Buchung UND
    die Vorpruefung (`--nur-pruefen`, BL-239) drucken."""
    return (f"Fuer Kaskade {kaskade} steht bereits eine {rolle}-Zeile ueber "
            f"{alt:.4f} USD. Dieser Aufruf wuerde sie durch {usd:.4f} USD "
            f"ERSETZEN und die Differenz verlieren. Es wird NICHTS "
            f"geschrieben.\n"
            f"  Nachlauf (weitere Rolle lief nach dem Abschluss): "
            f"--addieren  -> {alt + usd:.4f} USD\n"
            f"  Korrektur (die Altzeile war falsch):              "
            f"--ersetzen  -> {usd:.4f} USD\n"
            f"  Wurde seit der Altzeile NICHT archiviert, zaehlen beide "
            f"Aufrufe dieselben Logs — dann ist --ersetzen richtig.")


def _alt_usd_lesen(felder, rolle, kaskade):
    """USD-Feld einer bestehenden Ledger-Zeile. Gemeinsamer Helfer fuer
    akteur_abschluss() und rollen_abschluss() (BL-25): Beide muessen den
    Altwert kennen, bevor sie ihn ueberschreiben duerfen, und beide duerfen
    bei einem unlesbaren Feld NICHTS schreiben. Nur Feld 2 wird gelesen — ein
    maschinengeschriebener Zahlwert. Der abo/api-Split der Altzeile wird
    BEWUSST NICHT aus der Notiz zurueckgeparst: Notizen werden real von Hand
    korrigiert (Feld-Kaskade 1), ein Parser darauf waere die naechste stille
    Fehlerquelle."""
    try:
        wert = float(felder[2])
    except (IndexError, ValueError):
        raise ValueError(
            f"Die bestehende {rolle}-Zeile der Kaskade {kaskade} hat kein "
            f"lesbares USD-Feld ({felder[2] if len(felder) > 2 else '—'}). "
            "Es wird NICHTS geschrieben — die Zeile von Hand pruefen.")
    if not math.isfinite(wert) or wert < 0:
        raise ValueError(
            f"Die bestehende {rolle}-Zeile der Kaskade {kaskade} traegt "
            f"einen unplausiblen Wert ({wert}). Es wird NICHTS "
            "geschrieben — die Zeile von Hand pruefen.")
    return wert


def akteur_abschluss(usd, domaene, kaskade, rolle, auth, notiz="",
                      pfad=".budget-ledger", bestand="abbrechen", quelle=None):
    """A1-Ersetzung, rollen-agnostisch (BL-33, Stufe 50): haengt eine echte
    Ledger-Zeile fuer <rolle>/<kaskade> an. Eine bestehende Zeile DERSELBEN
    Rolle DERSELBEN Kaskade (7-Feld-Schema) wird nach `bestand` behandelt;
    die Zeile einer ANDEREN Rolle derselben Kaskade bleibt immer unberuehrt
    (z. B. Frank- und Architekt-Zeile der gleichen Kaskade koexistieren).
    Wirft ValueError bei ungueltigen Eingaben, OHNE die Datei anzufassen.
    Gibt True zurueck, wenn eine vorhandene Zeile angefasst wurde, sonst
    False (neu angelegt).

    bestand (BL-25) — symmetrisch zu rollen_abschluss() (BL-5):

      "abbrechen" (Default)  ValueError, Datei unangetastet. Die Meldung
                             nennt Alt-, Neu- und Summenwert.
      "addieren"             Neuer Wert wird auf den Altwert ADDIERT.
      "ersetzen"             Altes Verhalten: Altwert wird ueberschrieben.

    WARUM der Default nicht mehr "ersetzen" ist: Ein Akteur, der ueber
    mehrere Sitzungen an einer Kaskade arbeitet (Aushaertung vormittags,
    Closeout abends), bucht zwangslaeufig zweimal — und der zweite Aufruf
    loeschte den ersten Wert wortlos. Im Feld sind so 5,5515 USD aus einem
    Ledger verschwunden (Feld A, Kaskade 9). Der Default bricht ab
    statt zu addieren, weil ein Wiederholungsaufruf mit denselben Zahlen
    (Vertipper, zweiter Anlauf) sonst verdoppeln wuerde — dieselbe
    Symmetrieueberlegung, die BL-5 fuer rollen_abschluss angestellt hat.

    Anders als dort ist hier "ersetzen" der Korrektur-, nicht der
    Normalfall: Der uebergebene Wert ist ein extern GEMESSENER Absolutwert
    (Transkript, Konsolenausgabe), kein aus Restlogs gezaehlter Zuwachs.

    quelle (BL-247/BL-252): die Messung hinter dem Betrag — Kennung des
    Transkripts, Fenster, Token je Modell. Sie landet im achten Feld (siehe
    _ledger_zeile), und eine Quelle mit Transkript wird vorher gegen die
    schon gebuchten Fenster desselben Transkripts gehalten (BL-116).

    auth `lokal` (BL-380): der Nachtrag eines lokal gebauten Laufs ohne
    Rohlog — 0 USD, ohne Transkript; die Notiz sagt "lokal, ohne Rohlog
    nachgetragen". So schliesst ein Feld die Luecken aus der Zeit vor der
    Programm-Stufe, ohne die Null ohne Kennung, die `--rollen-abschluss`
    ohne Log buchte (`auth` `abo`). Traegt die Quelle `laeufe` (Welle S4:
    der Architekt ueber sein Programm bucht jeden Lauf selbst), ist es kein
    Nachtrag, und die Notiz bleibt, wie sie ist."""
    pruefe_domaene(domaene)
    if auth not in ("abo", "api", "lokal"):
        raise ValueError(f"auth muss 'abo', 'api' oder 'lokal' sein, nicht "
                         f"'{auth}'")
    if auth == "lokal" and (usd != 0 or (quelle or {}).get("transkript")):
        raise ValueError(
            "auth 'lokal' heisst: ein lokaler Lauf ohne Rohlog, 0 USD und ohne "
            "Transkript (Kit-BL-380) — ein Betrag gehoert zu 'abo' oder 'api'.")
    rolle = _sanitize_pipe_feld(rolle)
    if not rolle:
        raise ValueError("rolle darf nicht leer sein")
    if not math.isfinite(usd) or usd < 0:
        raise ValueError(f"usd muss eine endliche, nicht-negative Zahl sein, "
                          f"nicht '{usd}'")
    kaskade = _sanitize_pipe_feld(kaskade)
    if not kaskade:
        raise ValueError(
            "kaskade konnte nicht ermittelt werden (--kaskade angeben oder "
            ".ralph-plan pruefen)")

    notiz_sauber = _sanitize_pipe_feld(notiz)
    # Welle S4: Der Architekt ueber sein Programm bucht seinen Lauf selbst, mit
    # Log und Messung (`laeufe`) — das ist kein Nachtrag ohne Rohlog.
    if auth == "lokal" and not (quelle or {}).get("laeufe"):
        zusatz = "lokal, ohne Rohlog nachgetragen (Kit-BL-380)"
        notiz_sauber = f"{notiz_sauber} — {zusatz}" if notiz_sauber else zusatz
    # BL-247/BL-298: Jede Buchung ist EINE Quelle. Traegt sie eine Messung
    # (Transkript, Token), steht sie im achten Feld; sonst bleibt die Zeile
    # die Sieben-Feld-Zeile von gestern.
    neu = dict(quelle or {})
    neu["usd"] = round(usd, 4)
    neu.setdefault("datum", date.today().isoformat())
    zeile_neu = _ledger_zeile(kaskade, usd, auth, domaene, rolle, notiz_sauber,
                              [neu])

    def match_fn(felder):
        return len(felder) >= 7 and felder[1] == kaskade and felder[5] == rolle

    if bestand not in ("abbrechen", "addieren", "ersetzen"):
        raise ValueError(
            f"bestand muss 'abbrechen', 'addieren' oder 'ersetzen' sein, "
            f"nicht '{bestand}'")
    if neu.get("transkript"):
        # BL-116 als Riegel statt als Regel: Dasselbe Stueck eines
        # Transkripts darf nur EINMAL im Ledger stehen. Bis hierher stand
        # das nur im Architekten-Briefing ("Rohwert minus bereits gebucht")
        # — und im Feld ergab die Rueckrechnung -27,07 USD, weil die Zeile
        # zwei Transkripte trug (BL-298). Eine Korrektur (`--ersetzen`)
        # darf die Quelle der Zeile ueberdecken, die sie ersetzt.
        ausser = ((lambda z: z["kaskade"] == kaskade and z["rolle"] == rolle)
                  if bestand == "ersetzen" else None)
        doppelt = fenster_ueberschneidung(pfad, neu, ausser=ausser)
        if doppelt:
            zeile, alt_q = doppelt[0]
            raise ValueError(
                f"Aus diesem Transkript ({neu['transkript']}) ist das Fenster "
                f"{alt_q.get('von') or 'Anfang'} bis {alt_q.get('bis') or 'Ende'} "
                f"schon gebucht — Kaskade {zeile['kaskade']}, Rolle "
                f"{zeile['rolle']}, {_quelle_usd(alt_q):.4f} USD. Diese Buchung "
                f"ueberschneidet sich damit und schriebe denselben Verbrauch "
                f"ein zweites Mal ins Ledger (Kit-BL-116). Es wird NICHTS "
                f"geschrieben.\n"
                f"  Den Zuwachs SEITHER misst `kosten.py sitzung-messen` auf "
                f"diesem Transkript; es druckt die Buchungszeile mit --von.")
    if bestand == "ersetzen":
        return _ledger_zeile_setzen(zeile_neu, match_fn, pfad)

    def merge_fn(felder):
        alt = _alt_usd_lesen(felder, rolle, kaskade)
        if bestand == "abbrechen":
            raise ValueError(
                f"Fuer Kaskade {kaskade} steht bereits eine {rolle}-Zeile ueber "
                f"{alt:.4f} USD. Dieser Aufruf wuerde sie durch {usd:.4f} USD "
                f"ERSETZEN und die Differenz verlieren. Es wird NICHTS "
                f"geschrieben.\n"
                f"  Folgesitzung (dieselbe Rolle arbeitete erneut an dieser "
                f"Kaskade): --addieren  -> {alt + usd:.4f} USD\n"
                f"  Korrektur (die Altzeile war eine Fehlmessung):            "
                f"  --ersetzen  -> {usd:.4f} USD")
        summe = alt + usd
        alt_auth = felder[3] if len(felder) > 3 else ""
        # BL-380: Ein lokaler Nachtrag kostet nichts und aendert die Art des
        # anderen Anteils nicht — wie bei rollen_abschluss (BL-352).
        if alt_auth == auth:
            auth_summe = auth
        elif auth == "lokal" and alt_auth:
            auth_summe = alt_auth
        elif alt_auth == "lokal":
            auth_summe = auth
        else:
            auth_summe = "abo/api"
        # BL-317: die Notiz der Altzeile bleibt, die neue wird angehaengt.
        notiz_summe = _notiz_fortschreiben(felder, notiz_sauber, alt, alt_auth)
        return _ledger_zeile(kaskade, summe, auth_summe, domaene, rolle,
                             notiz_summe, _quellen_fortschreiben(felder, alt, neu))

    return _ledger_zeile_setzen(zeile_neu, match_fn, pfad, merge_fn=merge_fn)


def architekt_abschluss(usd, domaene, kaskade, notiz="", pfad=".budget-ledger",
                         bestand="abbrechen", quelle=None):
    """Duenner, rueckwaertskompatibler Alias auf akteur_abschluss() mit
    rolle=architekt/auth=api. `bestand` wird durchgereicht (BL-25) — der
    Architekt ist die Rolle, die am haeufigsten zweimal an derselben Kaskade
    bucht."""
    return akteur_abschluss(usd, domaene, kaskade, rolle="architekt",
                             auth="api", notiz=notiz, pfad=pfad,
                             bestand=bestand, quelle=quelle)


def rollen_abschluss(kaskade, abo, api, domaene="team", notiz="",
                      pfad=".budget-ledger", bestand="abbrechen",
                      rolle="roles", quelle=None, lokal=0, logs=None,
                      fern=0, unbekannt=0):
    """Kaskadenscharfe Rollenkosten (BL-17-Restpunkt/BL-29-"1b", Kaskade
    16/Stufe 54): haengt EINE rolle=roles-Ledger-Zeile fuer die
    .team-logs-Kosten (Harry/Marv/Frank/Axel) EINER Kaskade an. usd = abo +
    api; auth = "abo" (api==0), "api" (abo==0), sonst "abo/api" —
    Stakeholder-Entscheid: Kaskadenschaerfe schlaegt Abo/API-Schaerfe je
    Rollenzeile, der gemischte Fall ist erwartet und wird ehrlich als
    "abo/api" ausgewiesen (kein geratener Split). notiz wird um den exakten
    Split ergaenzt und traegt voran den Rollenbezug ("Rollen: …" / "Bau: …",
    BL-19), analog der bestehenden roles-total-Zeile. Zeilen anderer
    Rollen (ralph/architekt/…) bleiben immer unangetastet. Wirft ValueError
    bei ungueltigen Eingaben, OHNE die Datei anzufassen. Gibt True zurueck,
    wenn eine vorhandene Zeile angefasst wurde, sonst False (neu angelegt).

    rolle (BL-4): Zielrolle der Zeile. "roles" (Default) fuer die
    .team-logs-Kosten von Harry/Marv/Frank/Axel, "ralph" fuer die
    .ralph-logs-Baukosten. Bewusst ZWEI Zeilen statt einer gemeinsamen:
    Die Trennung Bau <-> Sweep/Fix ist die Kennzahl, an der im Feld
    ueberhaupt auffiel, dass Ralph fehlte.

    bestand (BL-5) — was passiert, wenn fuer DIESE Kaskade schon eine
    Zeile dieser Rolle steht:

      "abbrechen" (Default)  ValueError, Datei unangetastet. Die Meldung
                             nennt Alt-, Neu- und Summenwert.
      "addieren"             Neuer Wert wird auf den Altwert ADDIERT.
      "ersetzen"             Altes Verhalten: Altwert wird ueberschrieben.

    WARUM der Default nicht mehr "ersetzen" ist: Der uebergebene Wert wird
    aus den NOCH NICHT ARCHIVIERTEN Logs gezaehlt. Weil ein Abschluss mit
    --archivieren die gezaehlten Logs anschliessend wegraeumt, sieht jeder
    weitere Aufruf eine DISJUNKTE Restmenge — ein Nachlauf (z. B. Frank
    laeuft nach dem Closeout noch) ergibt also einen KLEINEREN Wert, der die
    groessere Altbuchung ueberschrieben und geloescht hat. Real eingetreten
    (Feld-Kaskade 1: 1,0969 wurde durch 2,4114 ersetzt, Differenz nur per
    Hand rekonstruierbar). Fuer disjunkte Mengen ist ADDIEREN die richtige
    Verknuepfung, nicht Ersetzen — Ersetzen war aus akteur_abschluss()
    uebernommen, wo der Aufrufer einen absoluten, extern gemessenen Wert
    liefert und Ersetzen deshalb korrekt ist. Der Default bricht trotzdem
    lieber ab, statt automatisch zu addieren: Ohne --archivieren zaehlen
    zwei Aufrufe DIESELBEN Logs, dann waere Addieren eine Doppelbuchung.
    Die Entscheidung gehoert damit dem Menschen, nicht der Heuristik.

    lokal, logs (BL-352, Entscheid des Owners 2026-12-06): Wie viele der
    `logs` gezaehlten Logs eine lokale Programm-Stufe waren. Waren es alle,
    traegt die Zeile `auth` `lokal`; sonst bleibt `auth`, wie die Betraege es
    sagen, und die Notiz nennt "davon N Stufe(n) lokal".

    fern, unbekannt (Welle S3, Entscheid des Owners 2026-12-06): Wie viele
    Programm-Laeufe ueber OpenRouter gingen und wie viele davon ihren Betrag
    nicht kannten. OpenRouter ist abgerechnetes Geld: Die Zeile traegt `api`
    (neben Abo-Anteilen `abo/api`) auch dann, wenn der Betrag unbekannt und
    damit 0 ist — sonst stuende ein bezahlter Lauf als `abo` mit 0 USD da,
    die Null ohne Kennung, die Skizze H vermeiden wollte."""
    pruefe_domaene(domaene)
    if not math.isfinite(abo) or abo < 0:
        raise ValueError(f"abo muss eine endliche, nicht-negative Zahl sein, "
                          f"nicht '{abo}'")
    if not math.isfinite(api) or api < 0:
        raise ValueError(f"api muss eine endliche, nicht-negative Zahl sein, "
                          f"nicht '{api}'")
    kaskade = _sanitize_pipe_feld(kaskade)
    if not kaskade:
        raise ValueError(
            "kaskade konnte nicht ermittelt werden (--kaskade angeben oder "
            ".ralph-plan pruefen)")

    usd = abo + api
    if lokal and logs and lokal >= logs:
        auth = "lokal"
    elif (api > 0 or fern) and abo > 0:
        auth = "abo/api"
    elif api > 0 or fern:
        auth = "api"
    else:
        auth = "abo"

    rolle = _sanitize_pipe_feld(rolle)
    if not rolle:
        raise ValueError("rolle darf nicht leer sein")

    notiz_sauber = _sanitize_pipe_feld(notiz)
    split_hinweis = f"abo {abo:.4f} / api {api:.4f}"
    einheit = "Stufe(n)" if rolle == "ralph" else "Lauf/Laeufe"
    if lokal:
        # Auch bei `auth` `lokal` in der Notiz: Ein spaeteres `--addieren`
        # mit CLI-Logs nimmt der Zeile die Kennung, die Notiz bleibt.
        anteil = "alle" if auth == "lokal" else "davon"
        split_hinweis += f", {anteil} {lokal} {einheit} lokal"
    if fern:
        # Welle S3: Was ueber OpenRouter lief, steht in der Notiz — und ob
        # sein Betrag fehlt (das Programm nennt ihn nur fuer den Bau).
        split_hinweis += f", davon {fern} {einheit} über OpenRouter"
        if unbekannt:
            split_hinweis += f" (Betrag von {unbekannt} unbekannt)"
    # BL-19: Vorspann JE ZIELROLLE. team-status.sh --rollen-abschluss ruft
    # dieses Verb zweimal mit DEMSELBEN Notiztext auf (roles + ralph, BL-4) —
    # ein Text kann aber hoechstens eine der beiden Zeilen beschreiben. Im
    # Feld trug Ralphs Zeile ueber vier Baustufen deshalb die Notiz
    # "Harry/Marv-Sweeps + Frank HM-6". Das ist keine Kosmetik: Die Ledger ist
    # die maschinelle Wahrheit fuer ein kalt startendes Architekt-Ich, und
    # dieses Feld ist die einzige Prosa-Spur je Zeile. Ein Rueckfall obendrein
    # — genau diese Beschwerde stand schon in Feld-BL-5, der BL-4-Fix hat sie
    # strukturell wieder eingebaut.
    # Stakeholder-Entscheid 2026-08-02: der Vorspann entsteht HIER, aus der
    # Zielrolle, nicht aus einem zweiten Bedienparameter — die Bedienung
    # bleibt einhaendig (ein Notiztext), und auch ein direkter kosten.py-
    # Aufruf bekommt die Zuordnung, ohne sie mitschreiben zu muessen.
    vorspann = ROLLEN_VORSPANN.get(rolle, rolle.capitalize())
    # BL-317: Bringt die Notiz den Vorspann schon mit, wird er nicht
    # verdoppelt ("Rollen: Rollen: …").
    notiz_sauber = _ohne_vorspann(notiz_sauber, vorspann)
    notiz_voll = f"{vorspann}: {notiz_sauber} — {split_hinweis}" \
        if notiz_sauber else f"{vorspann} — {split_hinweis}"
    # BL-247: die Token der gezaehlten Logs, je Modell — siehe log_tokens().
    neu = dict(quelle or {})
    neu["usd"] = round(usd, 4)
    neu.setdefault("datum", date.today().isoformat())
    zeile_neu = _ledger_zeile(kaskade, usd, auth, domaene, rolle, notiz_voll,
                              [neu])

    def match_fn(felder):
        return len(felder) >= 7 and felder[1] == kaskade and felder[5] == rolle

    if bestand not in ("abbrechen", "addieren", "ersetzen"):
        raise ValueError(
            f"bestand muss 'abbrechen', 'addieren' oder 'ersetzen' sein, "
            f"nicht '{bestand}'")
    if bestand == "ersetzen":
        return _ledger_zeile_setzen(zeile_neu, match_fn, pfad)

    def merge_fn(felder):
        alt = _alt_usd_lesen(felder, rolle, kaskade)
        if bestand == "abbrechen":
            raise ValueError(_bestand_meldung(kaskade, rolle, alt, usd))
        summe = alt + usd
        # auth der Summenzeile: nur wenn Alt- und Neuanteil dieselbe
        # Auth-Art tragen, bleibt sie erhalten — sonst ehrlich "abo/api".
        # BL-352: Ein lokaler Anteil kostet nichts und aendert die Art des
        # anderen nicht — die Summe traegt dann die Art des anderen Anteils.
        alt_auth = felder[3] if len(felder) > 3 else ""
        if alt_auth == auth:
            auth_summe = auth
        elif auth == "lokal" and alt_auth:
            auth_summe = alt_auth
        elif alt_auth == "lokal":
            auth_summe = auth
        else:
            auth_summe = "abo/api"
        # BL-317: die Notiz der Altzeile bleibt, die neue wird angehaengt —
        # ohne den Vorspann ein zweites Mal, wenn die Altzeile ihn traegt.
        notiz_summe = _notiz_fortschreiben(felder, notiz_voll, alt, alt_auth,
                                           vorspann=vorspann)
        # rolle NICHT hart verdrahten: Ein --addieren auf die ralph-Zeile
        # haette sie sonst in eine zweite roles-Zeile verwandelt und die
        # Baukosten damit erneut unsichtbar gemacht — genau der BL-4-Fehler,
        # nur eine Ebene tiefer. Beim manuellen Durchlauf aufgefallen,
        # nicht von den Tests (die pruefen je Rolle nur einen Modus).
        return _ledger_zeile(kaskade, summe, auth_summe, domaene, rolle,
                             notiz_summe, _quellen_fortschreiben(felder, alt, neu))

    return _ledger_zeile_setzen(zeile_neu, match_fn, pfad, merge_fn=merge_fn)


# BL-253: Die Nutzungszeile nannte 3 von 10 Verben — und die sieben
# verschwiegenen waren genau die BUCHENDEN. Die drei genannten (`summe`,
# `ledger`, `ledger-pruefen`) sind Abfragen; jedes Verb, das ein Closeout
# braucht, fehlte. Die einzige andere Quelle dafuer sind die Rollen-Briefings —
# wer ohne geladenes Briefing arbeitet, findet den Kostenabschluss nicht und
# haelt ihn fuer nicht vorhanden.
#
# Die Bauform war die Ursache, nicht die Nachlaessigkeit: Der Dispatch
# verzweigt ueber eine `if befehl ==`-Kette, die Nutzungszeile stand als
# Zeichenkette DANEBEN. Zwei Listen, die niemand gegeneinander haelt, driften
# — dieselbe Gattung wie `BL-227` (`kit-melden` kannte sein eigenes `ablegen`
# nicht). Deshalb speisen sich Nutzungszeile UND Dispatch jetzt aus DIESER
# Quelle: Ein Verb, das hier nicht steht, ist nicht erreichbar, der Fehler wird
# also laut statt still.
VERBEN = {
    "summe": "summe [--split] [--since EPOCH] DIR...",
    "turns": "turns [DIR...] [--since EPOCH]   (Default .ralph-logs)",
    "modelle": ("modelle [DIR...] [--cli BEFEHL]   (Default .ralph-logs "
                ".team-logs)"),
    "verweigert": "verweigert LOG --ordner ORDNER...   (Kit-BL-292)",
    "lesen-verweigert": "lesen-verweigert LOG   (Kit-BL-319)",
    "abdeckung": "abdeckung [DIR...] [--since EPOCH]   (Kit-BL-299)",
    "fallbacks": "fallbacks [DIR...] [--since EPOCH]   (Kit-BL-316)",
    "fehlergrund": "fehlergrund LOG   (Kit-BL-316)",
    "normalisieren": ("normalisieren ROHSTROM LOG [--rolle R]   "
                      "(Kit-BL-337)"),
    "ledger": ("ledger [PFAD] [--domaene D] [--rolle R] [--kaskade N] "
               "[--split] [--anzahl]"),
    "ledger-pruefen": ("ledger-pruefen [--pfad P] [--kaskade N]   (--kaskade: "
                       "die Vollstaendigkeit nur dieser Kaskade, Kit-BL-380)"),
    "sitzung-messen": ("sitzung-messen (--projekt PFAD [--alle] | TRANSKRIPT...) "
                       "[--von ZEIT] [--bis ZEIT] [--ledger P] "
                       "[--buchen DOMAENE --kaskade N [--notiz TEXT] "
                       "[--addieren|--ersetzen]]   (Kit-BL-356)"),
    "sitzungen-pruefen": ("sitzungen-pruefen [--projekt PFAD] [--ledger P] "
                          "[--seit ZEIT] [--kaskade N]   (Kit-BL-279, "
                          "Kit-BL-332)"),
    "architekt-schaetzung": ("architekt-schaetzung --since REF [--repo DIR] "
                             "[PFAD...]"),
    "architekt-abschluss": ("architekt-abschluss --usd USD --domaene D "
                            "--kaskade N [--pfad P] [--notiz T | --notiz-datei P] "
                            "[--transkript T [--von ZEIT] [--bis ZEIT]]"),
    "akteur-abschluss": ("akteur-abschluss --rolle R --usd USD --domaene D "
                         "--kaskade N [--auth abo|api|lokal] [--pfad P] [--notiz T | --notiz-datei P] "
                         "[--transkript T [--von ZEIT] [--bis ZEIT]]   (lokal: 0 USD, "
                         "ein Nachtrag ohne Rohlog, Kit-BL-380)"),
    "rollen-abschluss": ("rollen-abschluss --kaskade N --domaene D "
                         "[--logs DIR] [--pfad P] [--archivieren] [--notiz T | --notiz-datei P] "
                         "[--nur-pruefen]"),
    "ralph-abschluss": "ralph-abschluss  … (Argumente wie rollen-abschluss)",
}

# Welche Verben etwas in den Ledger SCHREIBEN. Sie stehen in der Nutzungszeile
# unter eigener Ueberschrift: Der Fund von BL-253 ist nicht, dass Verben
# fehlten, sondern dass ausgerechnet diese fehlten.
BUCHENDE_VERBEN = ("architekt-abschluss", "akteur-abschluss",
                   "rollen-abschluss", "ralph-abschluss")


def nutzung(strom=None):
    """Druckt JEDES Verb — abfragende zuerst, buchende darunter benannt."""
    strom = strom or sys.stderr
    print("Nutzung: kosten.py <verb> [argumente]", file=strom)
    for verb, zeile in VERBEN.items():
        if verb in BUCHENDE_VERBEN:
            continue
        print(f"    kosten.py {zeile}", file=strom)
    print("  Bucht in den Ledger (das Closeout):", file=strom)
    for verb in BUCHENDE_VERBEN:
        print(f"    kosten.py {VERBEN[verb]}", file=strom)


# BL-329: Die drei Schreibweisen der Hilfe, wie bei den Entrypoints (BL-223).
# Nur exakte Tokens: Die Bibliotheken rufen dieses Werkzeug maschinell auf.
HILFE_SCHALTER = ("--hilfe", "--help", "-h")


def _main(argv):
    if not argv:
        nutzung()
        return 1

    # BL-329: Die Hilfe endet mit 0, ein Bedienfehler mit 1 — nicht mit 2, das
    # heisst bei `sitzung-messen` "ungeeicht, nicht buchen". Bis hierher
    # beantwortete keins der 17 Verben einen der drei Schalter: `--help` wurde
    # als Transkriptpfad gelesen (Traceback), `ledger -h` druckte `0.0000`,
    # und `sitzung-messen --projekt . --help` mass voll und druckte eine
    # Buchungszeile.
    if argv[0] in HILFE_SCHALTER:
        nutzung(sys.stdout)
        return 0

    befehl, rest = argv[0], argv[1:]

    # BL-238: Nennt der Aufruf ein Projekt, liegt DORT seine Konfiguration.
    global _KONFIG_WURZEL
    if "--projekt" in rest:
        stelle = rest.index("--projekt")
        if stelle + 1 < len(rest):
            _KONFIG_WURZEL = rest[stelle + 1]

    # Der Riegel aus BL-253: Erreichbar ist nur, was in VERBEN steht. Ohne ihn
    # koennte ein elftes Verb wieder unterhalb der Hilfe existieren.
    if befehl not in VERBEN:
        print(f"Unbekannter Befehl: {befehl}", file=sys.stderr)
        nutzung()
        return 1

    # BL-329: hinter dem Verb, an jeder Stelle — die Nutzungszeile aus der
    # einen Quelle `VERBEN` (BL-253), und sonst nichts: kein Messen, kein
    # Buchen.
    if any(arg in HILFE_SCHALTER for arg in rest):
        print(f"Nutzung: kosten.py {VERBEN[befehl]}")
        return 0

    if befehl == "summe":
        split = False
        since = None
        while rest:
            if rest[0] == "--split":
                split = True
                rest = rest[1:]
            elif rest[0] == "--since":
                if len(rest) < 2:
                    print("Fehler: --since braucht einen EPOCH-Wert",
                          file=sys.stderr)
                    return 1
                try:
                    since = float(rest[1])
                except ValueError:
                    print(f"Fehler: --since-Wert '{rest[1]}' ist keine Zahl",
                          file=sys.stderr)
                    return 1
                rest = rest[2:]
            else:
                break
        if split:
            abo, api = log_kosten(rest, split=True, since=since)
            print(f"{abo:.4f}\t{api:.4f}")
        else:
            print(f"{log_kosten(rest, since=since):.4f}")
        # BL-46: Dies ist der STILLE Pfad -- Live-Kontostand, --budget und die
        # Pro-Lauf-/Pro-Stufe-Deckel lesen hier. Ein verworfener Versuch trug
        # bisher 0.0000 bei und war von "hat nichts gekostet" nicht zu
        # unterscheiden. Die Zahl auf stdout bleibt unveraendert (Aufrufer
        # parsen sie); der Hinweis geht nach stderr, damit die Luecke sichtbar
        # ist, ohne einen einzigen Aufrufer zu brechen.
        hinweis = verworfen_hinweis(verworfene_versuche(rest, since=since))
        if hinweis:
            print(hinweis, file=sys.stderr)
        return 0

    if befehl == "verweigert":
        # BL-292: Abgelehnte Schreibversuche IM erlaubten Bereich aus dem
        # Ergebnis-JSON einer Rolle. Exit 3 = es gibt welche — dann stehen
        # Funde womoeglich nur im `result` des Logs.
        if not rest or rest[0].startswith("--"):
            print("Nutzung: kosten.py verweigert LOG --ordner ORDNER...",
                  file=sys.stderr)
            return 1
        log, ordner = rest[0], []
        i = 1
        while i < len(rest):
            if rest[i] == "--ordner":
                i += 1
                while i < len(rest) and not rest[i].startswith("--"):
                    ordner.append(rest[i])
                    i += 1
            else:
                print(f"Fehler: unbekanntes Argument '{rest[i]}'", file=sys.stderr)
                return 1
        funde = abgelehnte_schreibversuche(log, ordner)
        for werkzeug, pfad in funde:
            print(f"{werkzeug}\t{pfad}")
        return 3 if funde else 0

    if befehl == "modelle":
        # BL-264: Welches Modell lief je Rolle, und ist es das neueste seiner
        # Familie, das die Preistabelle kennt? Mit --cli zusaetzlich die
        # Version der CLI, die der Loop ruft, neben der IDE-gebuendelten.
        # Exit 3 = es gibt eine WARNUNG; der Bericht laeuft trotzdem durch.
        cli = None
        dirs = []
        i = 0
        while i < len(rest):
            if rest[i] == "--cli":
                if i + 1 >= len(rest):
                    print("Fehler: --cli braucht einen Befehl", file=sys.stderr)
                    return 1
                cli = rest[i + 1]
                i += 2
            elif rest[i].startswith("--"):
                print(f"Fehler: unbekanntes Argument '{rest[i]}'", file=sys.stderr)
                return 1
            else:
                dirs.append(rest[i])
                i += 1
        zeilen, warnungen = modell_bericht(
            team_log_dateien(dirs or [".ralph-logs", ".team-logs"]), cli=cli)
        for z in zeilen + warnungen:
            print(z)
        return 3 if warnungen else 0

    if befehl == "turns":
        # BL-37 (c): Turn-Profil des Laufs — die Diagnose, ob der Stufenschnitt
        # stimmte. Viele kurze Turns = Nacharbeit, wenige lange = Urteilsarbeit.
        # BL-240: `--since EPOCH` schneidet auf die Logs EINES Laufs zu. Ohne
        # ihn listete der Abschlussbericht, was im Ralph-Ordner lag — aus
        # welchem Lauf auch immer —, zwei Zeilen unter einem Betrag, der eine
        # andere Menge meinte (alle Rollen dieses Laufs).
        since = None
        if "--since" in rest:
            stelle = rest.index("--since")
            if stelle + 1 >= len(rest):
                print("Fehler: --since braucht einen Zeitstempel (Epoch)",
                      file=sys.stderr)
                return 1
            try:
                since = float(rest[stelle + 1])
            except ValueError:
                print(f"Fehler: --since-Wert '{rest[stelle + 1]}' ist keine Zahl",
                      file=sys.stderr)
                return 1
            rest = rest[:stelle] + rest[stelle + 2:]
        dirs = [a for a in rest if not a.startswith("--")] or [".ralph-logs"]
        files = team_log_dateien(dirs, since=since)
        anzahl, gesamt, zeilen = turn_profil(dirs, files=files)
        # BL-352: Programm-Stufen haben keine Turns — sie stehen darunter,
        # mit Weg und Dauer, statt als Lauf mit 0 Turns den Schnitt zu druecken.
        programme = programm_stufen(files)
        if not anzahl and not programme:
            print("Keine Logs mit num_turns gefunden.")
            return 0
        if programme:
            # BL-354: Laufen auch Pruefrollen ueber ihr Programm, heissen die
            # Zeilen Laeufe — eine Stufe ist nur der Bau.
            if all(p[4] is not None for p in programme):
                programm_zeilen = [f"{len(programme)} Programm-Stufe(n), ohne "
                                   f"Turns (Kit-BL-352):"]
            else:
                programm_zeilen = [f"{len(programme)} Programm-Lauf/Laeufe, ohne "
                                   f"Turns (Kit-BL-352, Kit-BL-354):"]
            for datei, weg, sekunden, usd, _stufe, _rolle in programme:
                dauer = f"{sekunden:.0f} s" if isinstance(sekunden, (int, float)) \
                    else "Dauer unbekannt"
                betrag = f"{usd:.4f} USD" if usd is not None else "Kosten unbekannt"
                programm_zeilen.append(f"  {weg:>8}  {dauer:>10}  {betrag:>18}  "
                                     f"{os.path.basename(datei)}")
        if not anzahl:
            print("\n".join(programm_zeilen))
            return 0
        print(f"{anzahl} Lauf/Laeufe, {gesamt} Turns "
              f"(Schnitt {gesamt / anzahl:.1f}).")
        for datei, turns, usd, spaet in zeilen:
            betrag = f"{usd:.4f} USD" if usd is not None else "Kosten unbekannt"
            # BL-337: Eine Sitzung, die nach ihrem Ergebnis noch einmal
            # geantwortet hat, steht als solche da — sonst liest sich die
            # Summe wie ein gewoehnlicher Lauf.
            merker = (f"  ← mit später Antwort auf eine Hintergrundmeldung "
                      f"({spaet + 1} Ergebnisse, Kit-BL-337)" if spaet else "")
            print(f"  {turns:4d} Turns  {betrag:>18}  "
                  f"{os.path.basename(datei)}{merker}")
        if programme:
            print("\n".join(programm_zeilen))
        return 0

    if befehl == "lesen-verweigert":
        # BL-319: abgelehnte Aufrufe, die kein Schreibversuch sind — fuer den
        # Bericht des Sweeps. Exit 0 immer: ein Hinweis zum Gegenlesen.
        if len(rest) != 1:
            print("Nutzung: kosten.py lesen-verweigert LOG", file=sys.stderr)
            return 1
        for werkzeug, was in abgelehnte_lesebefehle(rest[0]):
            print(f"{werkzeug}: {was}")
        return 0

    if befehl == "fehlergrund":
        # BL-316: der Grund eines gescheiterten Aufrufs, fuer lib.sh.
        if len(rest) != 1:
            print("Nutzung: kosten.py fehlergrund LOG", file=sys.stderr)
            return 1
        grund = abo_fehlergrund(_json_oder_none(rest[0]))
        if grund:
            print(grund)
        return 0

    if befehl == "normalisieren":
        # BL-337: der Abschlussschritt des CLI-Aufrufs (team_claude_abschluss,
        # Team-ClaudeAbschluss) — aus dem Rohstrom das EINE Ergebnisobjekt.
        rolle = "team"
        if "--rolle" in rest:
            stelle = rest.index("--rolle")
            if stelle + 1 >= len(rest):
                print("Fehler: --rolle braucht einen Namen", file=sys.stderr)
                return 1
            rolle = rest[stelle + 1]
            rest = rest[:stelle] + rest[stelle + 2:]
        if len(rest) != 2:
            print(f"Nutzung: kosten.py {VERBEN['normalisieren']}",
                  file=sys.stderr)
            return 1
        return ergebnis_normalisieren(rest[0], rest[1], rolle=rolle)

    if befehl == "fallbacks":
        # BL-316: die API-Fallbacks eines Laufs, mit Grund und Betrag — fuer
        # den Abschlussbericht. Die Kosten stehen danach unter `api`; ohne
        # diese Zeilen sagte niemand, warum.
        since = None
        if "--since" in rest:
            stelle = rest.index("--since")
            try:
                since = float(rest[stelle + 1])
            except (IndexError, ValueError):
                print("Fehler: --since braucht einen Zeitstempel (Epoch)",
                      file=sys.stderr)
                return 1
            rest = rest[:stelle] + rest[stelle + 2:]
        dirs = [a for a in rest if not a.startswith("--")] or [
            ".ralph-logs", ".team-logs"]
        for zeile in fallback_bericht(dirs, since=since):
            print(zeile)
        return 0

    if befehl == "abdeckung":
        # BL-299: Die Abdeckungszeilen der Sweeps (`ABDECKUNG <Nr>: …`) aus dem
        # `result` ihrer Logs — fuer den Abschlussbericht. Ohne sie hinterliess
        # ein Fokus-Punkt ohne Fund keine Spur, und „nichts gefunden" war von
        # „zu vage gefragt" nicht zu unterscheiden.
        since = None
        if "--since" in rest:
            stelle = rest.index("--since")
            try:
                since = float(rest[stelle + 1])
            except (IndexError, ValueError):
                print("Fehler: --since braucht einen Zeitstempel (Epoch)",
                      file=sys.stderr)
                return 1
            rest = rest[:stelle] + rest[stelle + 2:]
        dirs = [a for a in rest if not a.startswith("--")] or [".team-logs"]
        for datei in sorted(team_log_dateien(dirs, since=since)):
            name = os.path.basename(datei)
            if not name.startswith(("harry-", "marv-")):
                continue
            try:
                with open(datei, encoding="utf-8-sig") as fh:
                    data = json.load(fh)
            except (OSError, ValueError):
                continue
            # BL-337: aus JEDEM Ergebnis der Sitzung — eine spaete Antwort auf
            # eine Hintergrundmeldung schoebe die Zeilen sonst aus dem Bericht.
            zeilen = [z.strip() for text in ergebnis_texte(data)
                      for z in text.splitlines()
                      if z.strip().upper().startswith("ABDECKUNG")]
            if zeilen:
                print(f"{name}:")
                for z in zeilen:
                    # BL-319: Was nicht oder nur teilweise geprueft ist,
                    # faellt im Bericht auf, statt zwischen den anderen zu
                    # stehen.
                    klein = z.lower()
                    # BL-354: Ein lokaler Sweep nennt einen Punkt, der auch in
                    # Teilen ohne Antwort blieb, "an Max" — er wartet auf den
                    # Menschen (Entscheid des Owners 2026-12-06).
                    marke = "⚠ " if ("nicht gepr" in klein
                                     or "teilweise gepr" in klein
                                     or ": an max" in klein) else ""
                    print(f"  {marke}{z}")
                # BL-319: Abgelehnte Lesebefehle — welche Zeile sie betreffen,
                # steht nirgends; ein "geprueft, ohne Befund" daneben ist
                # deshalb gegenzulesen, nicht zu glauben.
                lesen = abgelehnte_lesebefehle(datei)
                if lesen:
                    print(f"  ⚠ {len(lesen)} Lesebefehl(e) abgelehnt — Zeilen "
                          f"'geprüft, ohne Befund' im result gegenlesen "
                          f"(Kit-BL-319)")
        return 0

    if befehl == "ledger":
        pfad = None
        domaene = None
        rolle = None
        kaskade = None
        split = False
        anzahl = False
        i = 0
        while i < len(rest):
            if rest[i] == "--split":
                split = True
                i += 1
            elif rest[i] == "--anzahl":
                anzahl = True
                i += 1
            elif rest[i] == "--domaene":
                if i + 1 >= len(rest):
                    print("Fehler: --domaene braucht einen Wert (siehe TEAM_DOMAENEN)",
                          file=sys.stderr)
                    return 1
                domaene = rest[i + 1]
                i += 2
            elif rest[i] == "--rolle":
                if i + 1 >= len(rest):
                    print("Fehler: --rolle braucht einen Wert", file=sys.stderr)
                    return 1
                rolle = rest[i + 1]
                i += 2
            elif rest[i] == "--kaskade":
                if i + 1 >= len(rest):
                    print("Fehler: --kaskade braucht einen Wert", file=sys.stderr)
                    return 1
                kaskade = rest[i + 1]
                i += 2
            elif not rest[i].startswith("--") and pfad is None:
                pfad = rest[i]
                i += 1
            else:
                print(f"Fehler: unbekanntes Argument '{rest[i]}'", file=sys.stderr)
                return 1
        # LESEPFAD: keine Validierung. Ein Ledger kann historische Zeilen mit
        # Domaenen enthalten, die heute nicht mehr konfiguriert sind — die muss
        # man weiterhin filtern und summieren koennen. Ein unbekannter Filter
        # liefert schlicht 0. Validiert wird nur beim SCHREIBEN.
        if anzahl:
            print(ledger_anzahl(pfad or '.budget-ledger', domaene=domaene,
                                 rolle=rolle, kaskade=kaskade))
        elif split:
            abo, api, gemischt = ledger_split(
                pfad or '.budget-ledger', domaene=domaene, rolle=rolle,
                kaskade=kaskade)
            print(f"{abo:.4f}\t{api:.4f}\t{gemischt:.4f}")
        else:
            print(f"{ledger_summe(pfad or '.budget-ledger', domaene=domaene, rolle=rolle, kaskade=kaskade):.4f}")
        return 0

    # Skizze D: Konsistenzpruefung. Exit 4 (nicht 1) bei Warnbefunden --
    # 1 bleibt dem Bedienfehler vorbehalten, damit ein Aufrufer "Werkzeug
    # falsch benutzt" von "Ledger unvollstaendig" unterscheiden kann. Bewusst
    # KEIN hartes Gate im Closeout: Eine Kaskade mit legitim fehlender Zeile
    # duerfte sonst nicht abschliessen, und ein Gate, das man regelmaessig
    # umgehen muss, wird umgangen. Der Befund laeuft stattdessen bei jedem
    # --budget ungefragt mit.
    if befehl == "ledger-pruefen":
        pfad = ".budget-ledger"
        repo = "."
        ralph_logs = ".ralph-logs"
        team_logs = ".team-logs"
        kaskade = None
        nur_kaskade = None
        i = 0
        while i < len(rest):
            if rest[i] == "--pfad":
                if i + 1 >= len(rest):
                    print("Fehler: --pfad braucht einen Wert", file=sys.stderr)
                    return 1
                pfad = rest[i + 1]
                i += 2
            elif rest[i] == "--repo":
                if i + 1 >= len(rest):
                    print("Fehler: --repo braucht einen Pfad", file=sys.stderr)
                    return 1
                repo = rest[i + 1]
                i += 2
            elif rest[i] == "--ralph-logs":
                if i + 1 >= len(rest):
                    print("Fehler: --ralph-logs braucht einen Pfad",
                          file=sys.stderr)
                    return 1
                ralph_logs = rest[i + 1]
                i += 2
            elif rest[i] == "--team-logs":
                if i + 1 >= len(rest):
                    print("Fehler: --team-logs braucht einen Pfad",
                          file=sys.stderr)
                    return 1
                team_logs = rest[i + 1]
                i += 2
            elif rest[i] == "--kaskade":
                if i + 1 >= len(rest):
                    print("Fehler: --kaskade braucht einen Wert",
                          file=sys.stderr)
                    return 1
                kaskade = rest[i + 1]
                nur_kaskade = kaskade     # BL-380: ausdruecklich gefragt
                i += 2
            else:
                print(f"Fehler: unbekanntes Argument '{rest[i]}'",
                      file=sys.stderr)
                return 1

        ledger_pfad = pfad if os.path.isabs(pfad) or repo == "." \
            else os.path.join(repo, pfad)
        # BL-307: Zeiger und Plandateien gehoeren zu dem Projekt, dessen
        # Ledger geprueft wird (die Regel aus BL-226) -- nicht zu dem, in dem
        # der Prozess gerade steht. Im echten Aufruf ist das dasselbe; in
        # einem Test mit Wegwerf-Ledger hielt P1b/P4 sonst die Kaskaden des
        # umgebenden PROJEKTS gegen ein Ledger, das sie nie kennen kann.
        plan_repo = os.path.dirname(ledger_pfad) or "."
        if kaskade is None:
            kaskade = kaskade_aus_plan(plan_repo)
        befunde = ledger_pruefen(ledger_pfad, ralph_logs=ralph_logs,
                                  team_logs=team_logs,
                                  aktuelle_kaskade=kaskade, repo=plan_repo,
                                  nur_kaskade=nur_kaskade)
        warnungen = [b for b in befunde if b["schwere"] == "warnung"]
        if nur_kaskade is not None:
            print(f"Vollstaendigkeit je Quelle geprueft fuer Kaskade "
                  f"{nur_kaskade} (--kaskade, Kit-BL-380); ohne --kaskade "
                  f"ueber das ganze Ledger.")
        if not befunde:
            print("Ledger konsistent: keine Befunde.")
            return 0
        for b in befunde:
            marke = "WARNUNG" if b["schwere"] == "warnung" else "Hinweis"
            print(f"[{marke}] {b['text']}")
        print(f"-- {len(warnungen)} Warnung(en), "
              f"{len(befunde) - len(warnungen)} Hinweis(e).")
        return 4 if warnungen else 0

    if befehl == "sitzung-messen":
        # BL-141: der Weg, den das Architekten-Briefing verlangt und den bis
        # hierher kein Werkzeug des Kits gehen konnte.
        pfade = []
        projekt = None
        alle = False
        von = bis = None        # BL-279: Zeitfenster der Messung
        ledger = None
        # BL-356: messen UND buchen in einem Aufruf — der Mensch kennt Betrag,
        # Kennung und Fensterende nicht und soll sie nicht abschreiben.
        buchen_domaene = buchen_kaskade = None
        buchen_notiz = None
        buchen_bestand = None
        i = 0
        while i < len(rest):
            if rest[i] in ("--buchen", "--kaskade", "--notiz"):
                if i + 1 >= len(rest):
                    print(f"Fehler: {rest[i]} braucht einen Wert",
                          file=sys.stderr)
                    return 1
                if rest[i] == "--buchen":
                    buchen_domaene = rest[i + 1]
                elif rest[i] == "--kaskade":
                    buchen_kaskade = rest[i + 1]
                else:
                    buchen_notiz = rest[i + 1]
                i += 2
            elif rest[i] in ("--addieren", "--ersetzen"):
                buchen_bestand = rest[i][2:]
                i += 1
            elif rest[i] == "--projekt":
                if i + 1 >= len(rest):
                    print("Fehler: --projekt braucht einen Pfad", file=sys.stderr)
                    return 1
                projekt = rest[i + 1]
                i += 2
            elif rest[i] == "--alle":
                alle = True
                i += 1
            elif rest[i] in ("--von", "--bis"):
                if i + 1 >= len(rest):
                    print(f"Fehler: {rest[i]} braucht einen Zeitpunkt",
                          file=sys.stderr)
                    return 1
                try:
                    zeit = zeitpunkt_lesen(rest[i + 1])
                except ValueError:
                    print(f"Fehler: {rest[i]} '{rest[i + 1]}' ist kein "
                          f"Zeitpunkt (ISO 8601, ohne Zone als Ortszeit, oder "
                          f"Sekunden seit der Epoche)", file=sys.stderr)
                    return 1
                if rest[i] == "--von":
                    von = zeit
                else:
                    bis = zeit
                i += 2
            elif rest[i] == "--ledger":
                if i + 1 >= len(rest):
                    print("Fehler: --ledger braucht einen Pfad", file=sys.stderr)
                    return 1
                ledger = rest[i + 1]
                i += 2
            elif rest[i].startswith("-"):
                # BL-329: Eine unbekannte Option ist kein Transkriptpfad — im
                # Feld endete `--bsi` (vertippt) mit einem Traceback.
                print(f"Fehler: unbekanntes Argument '{rest[i]}'",
                      file=sys.stderr)
                print(f"Nutzung: kosten.py {VERBEN['sitzung-messen']}",
                      file=sys.stderr)
                return 1
            else:
                pfade.append(rest[i])
                i += 1
        # BL-356: Ohne --buchen gelten die Buchungsschalter nicht, und mit
        # --buchen ist die Kaskade Pflicht. Ein Rueckfall auf `.ralph-plan`
        # buchte vor dem Zeigerwechsel auf die VORIGE Kaskade — eine zweite
        # Art, die Aushaertung zu verlieren (Kit-BL-330).
        if buchen_domaene is None and (buchen_kaskade is not None
                                       or buchen_notiz is not None
                                       or buchen_bestand is not None):
            print("Fehler: --kaskade, --notiz, --addieren und --ersetzen "
                  "gelten nur mit --buchen DOMAENE (Kit-BL-356).",
                  file=sys.stderr)
            return 1
        if buchen_domaene is not None and not buchen_kaskade:
            print("Fehler: --buchen braucht --kaskade N — `.ralph-plan` zeigt "
                  "vor dem Zeigerwechsel noch auf die vorige Kaskade "
                  "(Kit-BL-330, Kit-BL-356).", file=sys.stderr)
            return 1
        # BL-329, zweiter Feldfall: `sitzung_messen` oeffnet jeden Pfad
        # ungeprueft — ein Transkript, das es nicht gibt, endete mit
        # `FileNotFoundError`. Geprueft wird VOR der Eichung.
        for pfad in pfade:
            if not os.path.isfile(pfad):
                print(f"Fehler: Transkript nicht gefunden: {pfad}",
                      file=sys.stderr)
                return 1
        if von is not None and bis is not None and von >= bis:
            print("Fehler: --von liegt nicht vor --bis", file=sys.stderr)
            return 1
        if projekt:
            gefunden = transkripte_aus_projekt(projekt)
            if not gefunden:
                print(f"Fehler: kein Transkript zu {projekt} gefunden",
                      file=sys.stderr)
                return 1
            # BL-186: `sitzung-messen` misst EINE Sitzung — das bleibt der
            # Default. Neu ist, dass der Rest nicht mehr verschwiegen wird:
            # Eine Kaskade laeuft regelmaessig ueber mehrere Sitzungen, und
            # wer das nicht weiss, bucht zu wenig und merkt es nie.
            # BL-291/BL-272: Rollen-Laeufe schreiben in DIESELBE Ablage. Wer
            # die Planungssitzung erst nach dem Start der Vollautomatik misst,
            # traf sonst den letzten Rollen-Lauf — und `--alle` zaehlte die
            # schon ueber `--rollen-abschluss` gebuchten Laeufe ein zweites
            # Mal. Erkannt wird die Herkunft am Transkript (ist_rollenlauf).
            rollen = [p for p in gefunden if ist_rollenlauf(p) is True]
            sitzungen = [p for p in gefunden if p not in rollen]
            if alle:
                pfade = sitzungen
                if rollen:
                    print(f"  {len(rollen)} Rollen-Lauf/Laeufe der Ablage NICHT "
                          f"mitgezaehlt — sie sind ueber --rollen-abschluss "
                          f"gebucht (Kit-BL-291).", file=sys.stderr)
            else:
                pfade = sitzungen[:1] or gefunden[:1]
                if len(sitzungen) > 1:
                    print(f"  ! {len(sitzungen)} Transkripte von Sitzungen zu diesem Projekt, "
                          f"gemessen wird die ZULETZT geaenderte. Erstreckt "
                          f"sich die Kaskade ueber mehrere Sitzungen, fehlen "
                          f"{len(sitzungen) - 1} davon — dann --alle nehmen "
                          f"oder die Transkripte einzeln benennen.",
                          file=sys.stderr)
                # BL-251, Richtung (3): Die Auswahl NENNEN. Bis hierher stand
                # bei genau einem Kandidaten gar nichts da — und der Mensch
                # konnte nicht wissen, dass ueberhaupt gewaehlt wurde.
                uebersprungen = sum(1 for p in rollen
                                    if os.path.getmtime(p)
                                    > os.path.getmtime(pfade[0]))
                zusatz = (f"; {uebersprungen} juengere(r) Rollen-Lauf/Laeufe "
                          f"uebersprungen (Kit-BL-291)") if uebersprungen else ""
                print(f"  gewaehlt: 1 von {len(gefunden)} Transkript(en) der "
                      f"Ablage (die zuletzt geaenderte Sitzung{zusatz}).",
                      file=sys.stderr)
        if not pfade:
            print(f"Nutzung: kosten.py {VERBEN['sitzung-messen']}",
                  file=sys.stderr)
            return 1

        # BL-251: Der teuerste Fall dieses Befehls ist nicht die falsche Zahl,
        # sondern die RICHTIGE Zahl eines fremden Laufs. `--projekt` waehlt das
        # zuletzt geaenderte Transkript der Ablage — dorthin schreibt aber
        # JEDER headless-Rollen-Lauf, und die sind unmittelbar davor ueber
        # `--rollen-abschluss` schon gebucht worden. Im Feld: 324 Rollen-Laeufe
        # gegen 55 interaktive Sitzungen, im Fenster einer Kaskade 14 zu 2.
        # Auffallen kann es nirgends — es entstehen zwei fuer sich plausible
        # Zeilen mit VERSCHIEDENER Rolle, der Kollisionsschutz von
        # `--akteur-abschluss` schlaegt nur bei derselben Rolle plus Kaskade an.
        # BL-272: Die Herkunft entscheidet, wo sie bekannt ist; die Zahl der
        # Prompts nur noch, wo das Transkript sie nicht verraet — und dann
        # als Frage, nicht als Verbot (unten). Die Falschrichtung ist
        # asymmetrisch: Eine Doppelbuchung faellt beim Ledger-Pruefen auf,
        # eine ausgelassene Buchung nirgends.
        herkunft = ist_rollenlauf(pfade[0]) if (projekt and not alle) else False
        unklar = (herkunft is None
                  and echte_nutzer_prompts(pfade) <= ZAEHLT_ALS_ROLLENLAUF)
        rollenlauf = herkunft is True
        if unklar:
            print("  ? Dieses Transkript hat genau EINEN Nutzer-Prompt und "
                  "verraet nicht, woher es stammt — es KANN ein headless "
                  "Rollen-Lauf sein. Prüfe vor dem Buchen, ob er über "
                  "`--rollen-abschluss` schon im Ledger steht (Kit-BL-272).",
                  file=sys.stderr)
        if rollenlauf:
            print("  ! Dieses Transkript ist das eines headless gefahrenen "
                  "ROLLEN-Laufs, nicht das einer interaktiven Sitzung: Es "
                  "beginnt mit einem Rollen-Briefing des Kits oder traegt "
                  "`entrypoint: sdk-cli` — und die Ablage enthaelt keine "
                  "Sitzung, auf die --projekt ausweichen koennte.",
                  file=sys.stderr)
            print("    Rollen-Laeufe sind ueber `--rollen-abschluss` in aller "
                  "Regel BEREITS gebucht; wer diese Zahl noch einmal bucht, "
                  "schreibt denselben Lauf ein zweites Mal in den Ledger "
                  "(Kit-BL-251).", file=sys.stderr)
            print("    Gemeint war vermutlich die Architekten-Sitzung — dann "
                  "das Transkript ausdruecklich benennen statt --projekt zu "
                  "nehmen.", file=sys.stderr)

        # ZUERST die Gegenprobe, dann die Zahl. Andersherum liest der Mensch
        # die Summe und ueberblaettert die Warnung darunter.
        eich_logs = logs_einsammeln(".")
        befunde = preise_nachrechnen(eich_logs)
        abweichend = [b for b in befunde if b[3] > PREIS_TOLERANZ]
        # BL-339 (b): dieselbe Nachrechnung je Modell — ein Modell, das nie
        # allein laeuft, verschwand sonst im Intervall eines anderen.
        eichung = eichung_je_modell(eich_logs)
        modell_abweichend = {m: s for m, s in eichung["je_modell"].items()
                             if s["abweichend"]}
        # BL-213/BL-218: Erst entscheiden, WORUEBER der Befund etwas aussagt.
        # Ein Buchungsverbot ist nur dann richtig, wenn die TABELLE die
        # plausible Ursache ist — sonst blockiert es eine Buchung, die mit
        # der Tabelle nichts zu tun hat.
        versatz, verdaechtige_modelle = preis_versatz(
            eich_logs, abweichend, len(befunde)) \
            if (abweichend or modell_abweichend) else (False, [])
        schief = versatz
        if befunde or eichung["geprueft"]:
            if versatz:
                schiefe_logs = {b[0] for b in abweichend} | {
                    a[0] for s in modell_abweichend.values()
                    for a in s["abweichend"]}
                print(f"  ! Preistabelle stimmt nicht mehr: {len(schiefe_logs)} "
                      f"von {max(len(befunde), eichung['geprueft'])} "
                      f"nachgerechneten Laeufen weichen ab.", file=sys.stderr)
                for pfad, gemeldet, gerechnet, rel in abweichend[:3]:
                    print(f"      {os.path.basename(pfad)}: abgerechnet "
                          f"{gemeldet:.4f}, gerechnet {gerechnet:.4f} "
                          f"({rel * 100:.1f} % daneben)", file=sys.stderr)
                # BL-339 (b): je Modell, damit die Zeile den Satz nennt, der
                # danebenliegt — auch fuer ein Modell, das nie allein lief.
                for modell in verdaechtige_modelle:
                    s = modell_abweichend.get(modell)
                    if s:
                        print(f"      {modell}: {len(s['abweichend'])} von "
                              f"{s['n']} Laeufen weichen ab, je Modell "
                              f"nachgerechnet (Kit-BL-339)", file=sys.stderr)
                # BL-166: sagen, WELCHER Satz danebenliegt. Ohne diese Zeilen
                # steht der Betreiber vor einer Tabelle mit elf Saetzen und
                # weiss nur, dass einer davon falsch ist.
                for modell, (lo, hi, tabelle, n) in sorted(
                        preis_diagnose(eich_logs).items()):
                    if tabelle is None:
                        continue
                    if lo <= tabelle <= hi:
                        continue            # dieser Satz traegt
                    naeher = lo if abs(lo - tabelle) < abs(hi - tabelle) else hi
                    weite = (naeher - tabelle) / tabelle * 100
                    spanne = (f"{lo:.2f}" if abs(hi - lo) < 0.005
                              else f"{lo:.2f}–{hi:.2f}")
                    belege = f"{n} Einmodell-Lauf" if n == 1 else \
                             f"{n} Einmodell-Laeufen"
                    print(f"      {modell}: Tabelle {tabelle:.2f}, "
                          f"abgerechnet entspricht {spanne} USD/Mio Input "
                          f"({weite:+.0f} %, aus {belege})", file=sys.stderr)
                # BL-211, Richtung (3): den Satz NENNEN, den der Bestand
                # trifft, statt nur "stimmt nicht mehr" zu melden. Ohne diese
                # Zeile steht der Betreiber vor einer richtigen Diagnose und
                # muss den Wert von Hand ausrechnen — und die Tabelle im Kit
                # ist ohnehin die falsche Stelle, wenn zwei Projekte gegen
                # verschiedene Vertraege abrechnen.
                vorschlag = []
                for modell, (lo, hi, tabelle, _n) in sorted(
                        preis_diagnose(eich_logs).items()):
                    if tabelle is None or lo <= tabelle <= hi:
                        continue
                    vorschlag.append(f"{modell}={(lo + hi) / 2:.2f}")
                if vorschlag:
                    print(f"    Projektlokal setzen (Kit-BL-211), ohne die "
                          f"Kit-Tabelle anzufassen — in team.config.*:",
                          file=sys.stderr)
                    print(f'      TEAM_PREISE="{" ".join(vorschlag)}"',
                          file=sys.stderr)
                print("    Die Zahl unten ist damit UNGEEICHT. Preistabelle in "
                      "kosten.py nachziehen (oder TEAM_PREISE setzen), bevor "
                      "du sie buchst.", file=sys.stderr)
            elif abweichend or modell_abweichend:
                # Streuung, kein Versatz: Die Tabelle traegt, einzelne Logs
                # reproduzieren sich nicht. Das ist eine Aussage ueber DIESE
                # Logs — nicht ueber die Tabelle, und kein Grund, die aus dem
                # TRANSKRIPT stammende Zahl unten zu verwerfen.
                einzeln = abweichend or [a for s in modell_abweichend.values()
                                         for a in s["abweichend"]]
                print(f"  ~ {len({b[0] for b in einzeln})} von "
                      f"{max(len(befunde), eichung['geprueft'])} "
                      f"nachgerechneten Laeufen reproduzieren sich nicht — "
                      f"die Preistabelle ist dafuer NICHT die Ursache "
                      f"(Kit-BL-213/Kit-BL-218):", file=sys.stderr)
                for pfad, gemeldet, gerechnet, rel in einzeln[:3]:
                    print(f"      {os.path.basename(pfad)}: abgerechnet "
                          f"{gemeldet:.4f}, erklaerbar bis {gerechnet:.4f} "
                          f"({rel * 100:.1f} % daneben)", file=sys.stderr)
                print("    Ein falscher Tabellensatz traefe JEDEN Lauf des "
                      "Modells, nicht einzelne; die Rueckrechnung der "
                      "Einmodell-Laeufe deckt die Tabelle. Die Zahl unten "
                      "bleibt geeicht — die genannten Logs sind verdaechtig, "
                      "nicht die Tabelle.", file=sys.stderr)
            else:
                print(f"  ✓ Preistabelle geeicht an "
                      f"{max(len(befunde), eichung['geprueft'])} "
                      f"abgerechneten Laeufen dieses Projekts")
        else:
            print("  ! Keine abgerechneten Laeufe zum Eichen gefunden — die "
                  "Zahl unten ruht allein auf der Preistabelle.",
                  file=sys.stderr)
        # BL-339 (c): Was nicht nachgerechnet werden konnte, wird genannt.
        # Im Feld fielen 38 von 86 Laeufen still aus der Eichung, weil jeder
        # einen kleinen Anteil eines Modells ohne Preis trug.
        if eichung["ohne_preis"]:
            namen = ", ".join(f"{m} ({n})" for m, n
                              in sorted(eichung["ohne_preis"].items()))
            print(f"  ~ {eichung['logs_ohne_preis']} von {eichung['logs']} "
                  f"abgerechneten Laeufen nicht ganz nachgerechnet — ohne "
                  f"Preis: {namen}. Deren Anteil fehlt der Eichung; die "
                  f"uebrigen Modelle dieser Laeufe sind je Modell geprueft "
                  f"(Kit-BL-339).", file=sys.stderr)

        # BL-279: `jetzt` VOR dem Lesen festhalten. Die Buchungszeile traegt
        # es als --bis, und die Buchung misst damit genau die Antworten nach,
        # die hier gezaehlt wurden — auch wenn die Sitzung inzwischen
        # weiterlief. Was danach entsteht, ist der Zuwachs der naechsten
        # Messung, nicht verloren.
        jetzt = jetzt_utc()
        # BL-305: Was ein Subagent verbraucht, steht in einem eigenen
        # Transkript neben dem der Sitzung.
        dateien = [d for p in pfade for d in sitzungs_dateien(p)]
        info = {}
        je_modell, antworten, doppelt = sitzung_messen(dateien, von=von,
                                                       bis=bis, info=info)
        if not antworten:
            if von is not None or bis is not None:
                print("Fehler: keine Antworten in diesem Fenster",
                      file=sys.stderr)
            else:
                print("Fehler: keine Nutzungsdaten im Transkript",
                      file=sys.stderr)
            return 1
        gesamt, zeilen, unbekannt = sitzung_kosten(je_modell)
        for pfad in dateien:
            zusatz = "" if pfad in pfade else "  (Subagent, Kit-BL-305)"
            print(f"  gelesen: {pfad}{zusatz}")
        if von is not None or bis is not None:
            print(f"  Fenster: {zeitpunkt_text(von) if von else 'Anfang'} bis "
                  f"{zeitpunkt_text(bis) if bis else 'Ende'} (UTC, Kit-BL-279)")
            if info.get("ohne_zeit"):
                print(f"  ! {info['ohne_zeit']} Antwort(en) ohne lesbaren "
                      f"Zeitstempel — in keinem Fenster gezaehlt.",
                      file=sys.stderr)
        print(f"  Antworten: {antworten}  (Duplikate verworfen: {doppelt})")
        for modell, preis, kuebel, usd in zeilen:
            print(f"    {modell}  ({preis:.2f} USD/Mio Input)")
            for art in ("input", "output", "cache_read",
                        "cache_write_5m", "cache_write_1h"):
                print(f"      {art:<15} {kuebel[art]:>12,} Tok")
            print(f"      {'= Summe':<15} {usd:>12.4f} USD")
        ohne_preis_token = 0
        for modell in unbekannt:
            n = sum(je_modell[modell].values())
            ohne_preis_token += n
            print(f"  ! Modell '{modell}' steht nicht in der Preistabelle — "
                  f"seine {n:,} Token sind in der Summe NICHT enthalten.",
                  file=sys.stderr)
        print(f"  GESAMT: {gesamt:.4f} USD")
        print("  Im Abo ist das ein Abo-Gegenwert, kein abgerechneter Betrag.")

        # BL-252, Richtung (2): Die teuersten Sitzungen des Projekts sind die,
        # die nach ihrer Buchung WEITERLIEFEN — im Feld eine einzelne ueber
        # 118,99 USD bei 539 Antworten und 152,3 Mio. Cache-Read-Token. Beide
        # Zahlen liegen hier ohnehin vor; sie kosten nichts und sie sind das
        # einzige Signal, das eine zu lang gewordene Sitzung ueberhaupt gibt.
        cache_read = sum(k["cache_read"] for k in je_modell.values())
        if (antworten >= LANGE_SITZUNG_ANTWORTEN
                or cache_read >= LANGE_SITZUNG_CACHE_READ):
            print(f"  ! Lange Sitzung: {antworten} Antworten, "
                  f"{cache_read / 1_000_000:.1f} Mio. Cache-Read-Token. "
                  f"Gemessene Faelle dieser Groesse waren regelmaessig "
                  f"MEHRERE Kaskaden in EINEM Fenster (Kit-BL-252).",
                  file=sys.stderr)
            print("    Ist hier schon einmal gebucht worden, deckt diese Zahl "
                  "den Zuwachs SEIT der Buchung nicht ab — sie ist die Summe "
                  "des ganzen Transkripts.", file=sys.stderr)

        buchen_rc = 0
        if rollenlauf:
            # Die Buchungszeile eines fremden Laufs ist der teuerste Satz, den
            # dieses Werkzeug drucken kann — er wird kopiert und ausgefuehrt.
            print("  NICHT buchen: Dieser Lauf traegt die Signatur eines "
                  "Rollen-Laufs (siehe oben) und ist ueber "
                  "`--rollen-abschluss` sehr wahrscheinlich schon im Ledger "
                  "(Kit-BL-251).", file=sys.stderr)
            buchen_rc = 1
        elif schief or unbekannt:
            # BL-334/BL-371: Exit 2 heisst "nicht buchen" — dann steht hier
            # keine Zeile, die man kopiert und ausfuehrt. Bis hierher kam sie
            # trotzdem, und Ausgabe und Exit-Code widersprachen sich.
            gruende = []
            if schief:
                gruende.append("die Preistabelle ist ungeeicht (siehe oben)")
            if unbekannt:
                gruende.append(f"{ohne_preis_token:,} Token ohne Preis "
                               f"({', '.join(unbekannt)}) fehlen in der Summe")
            print(f"  NICHT buchen: {' und '.join(gruende)}. Erst die "
                  f"Preistabelle nachziehen, dann neu messen — dann steht "
                  f"hier die Buchungszeile (Kit-BL-334, Kit-BL-371).",
                  file=sys.stderr)
        else:
            # BL-252/BL-298: Was aus DIESEM Transkript schon gebucht ist, steht
            # seit BL-247 in der Zeile — also sagt das Werkzeug selbst, was
            # noch fehlt, statt die Rueckrechnung dem Menschen zu lassen.
            ledger_pfad = ledger or os.path.join(projekt or ".",
                                                 ".budget-ledger")
            vorab = ((gesamt, antworten) if len(pfade) == 1 and von is None
                     and bis is None else None)
            buchen = None
            if buchen_domaene is not None:
                notiz = buchen_notiz or f"Kaskade {buchen_kaskade} geplant"

                def buchen(v, erste):
                    # BL-356: derselbe Weg wie `akteur-abschluss --rolle
                    # architekt` — mit dessen Pruefungen (Kollision, BL-116,
                    # Zuwachs BL-298) und dessen Meldung samt Achse (BL-143).
                    argumente = ["akteur-abschluss", "--rolle", "architekt",
                                 "--auth", "abo",
                                 "--usd", f"{v['betrag']:.4f}",
                                 "--domaene", buchen_domaene,
                                 "--kaskade", buchen_kaskade,
                                 "--notiz", notiz,
                                 "--transkript", v["pfad"],
                                 "--pfad", os.path.abspath(ledger_pfad),
                                 "--repo", projekt or "."]
                    if v["von"] is not None:
                        argumente += ["--von", zeitpunkt_text(v["von"])]
                    argumente += ["--bis", zeitpunkt_text(v["bis"])]
                    if not erste:
                        argumente.append("--addieren")
                    elif buchen_bestand:
                        argumente.append(f"--{buchen_bestand}")
                    return _main(argumente)
            buchen_rc = _buchungen_drucken(
                buchungsvorschlaege(pfade, ledger_pfad, von, bis or jetzt,
                                    vorab=vorab), buchen) or 0
            if buchen_domaene is not None and buchen_rc == 0:
                _protokolle_aufheben(projekt or ".")
        print("  Erst NACH dem letzten Schritt messen — mittendrin gemessen "
              "untertreibt der Wert systematisch.")
        # BL-252, Richtung (1): Der Satz, der die Lage ueberhaupt erst
        # entstehen laesst, steht nirgends im Werkzeug — nur als Regel im
        # Architekten-Briefing. Eine Regel ohne Ausloeser greift nicht: Im Feld
        # hat sie an EINEM Tag zweimal nicht gegriffen, bei jemandem, der sie
        # zitieren konnte. Das Closeout hat einen Ausloeser, das Weiterarbeiten
        # hat keinen — also bekommt es hier einen.
        print("  Was du in DIESER Sitzung weiterarbeitest, waechst im selben "
              "Transkript weiter und ist nach der Buchung nicht mehr "
              "erfassbar: fuer die naechste Kaskade eine NEUE Sitzung "
              "oeffnen (Kit-BL-252).")
        if schief or unbekannt:
            return 2
        return buchen_rc if buchen_domaene is not None else 0

    if befehl == "sitzungen-pruefen":
        # BL-279/BL-193 (Weg 2): Die Gegenprobe stand im Architekten-Briefing
        # — "die Transkript-Ablage gegen das Ledger halten" — und ist im Feld
        # dreimal ausgefallen: eine Gedaechtnisleistung ohne Mechanik. Im
        # selben Closeout fehlten 273,83 USD, und kein Werkzeug zeigte es.
        projekt = "."
        ledger = None
        seit = None
        kaskade = None
        i = 0
        while i < len(rest):
            if rest[i] in ("--projekt", "--ledger", "--seit", "--kaskade"):
                if i + 1 >= len(rest):
                    print(f"Fehler: {rest[i]} braucht einen Wert",
                          file=sys.stderr)
                    return 1
                wert = rest[i + 1]
                if rest[i] == "--projekt":
                    projekt = wert
                elif rest[i] == "--ledger":
                    ledger = wert
                elif rest[i] == "--kaskade":
                    kaskade = wert
                else:
                    try:
                        seit = zeitpunkt_lesen(wert)
                    except ValueError:
                        print(f"Fehler: --seit '{wert}' ist kein Zeitpunkt",
                              file=sys.stderr)
                        return 1
                i += 2
            else:
                print(f"Fehler: unbekanntes Argument '{rest[i]}'",
                      file=sys.stderr)
                return 1
        if not transkripte_aus_projekt(projekt):
            print(f"Fehler: kein Transkript zu {projekt} gefunden",
                  file=sys.stderr)
            return 1
        bericht = sitzungen_pruefen(projekt, ledger, seit, kaskade=kaskade)
        sitzungen = bericht["sitzungen"]
        if kaskade is not None:
            return _kaskade_bericht(bericht["kaskade"])
        fenster = (f"ab {bericht['seit'].astimezone():%Y-%m-%d %H:%M}"
                   if bericht["seit"] else "ohne Grenze")
        print(f"Sitzungen zu {projekt}, {fenster}: {len(sitzungen)} — "
              f"{bericht['rollen']} Rollen-Lauf/Laeufe ausgenommen "
              f"(Kit-BL-279).")
        marke = {"gebucht": "gebucht", "zuwachs": "ZUWACHS",
                 "nicht gebucht": "NICHT gebucht",
                 "erwaehnt": "nur in einer Notiz erwaehnt",
                 "ohne zuordnung": "ohne Zuordnung",
                 "laeuft": "laeuft noch (vermutlich diese Sitzung)"}
        for s in sitzungen:
            text = marke[s["status"]]
            if s["status"] == "laeuft" and s.get("diese") == "sicher":
                text = "laeuft noch (diese Sitzung)"
            if s["gebucht_wo"]:
                text += (f" ({s['gebucht_usd']:.4f} USD, "
                         f"{', '.join(s['gebucht_wo'])})")
            if s["zuwachs_antworten"]:
                text += (f" — seither +{s['zuwachs_usd']:.4f} USD in "
                         f"{s['zuwachs_antworten']} Antwort(en)")
            print(f"  {s['erste'].astimezone():%Y-%m-%d %H:%M} bis "
                  f"{s['letzte'].astimezone():%Y-%m-%d %H:%M}  "
                  f"{s['kennung'][:8]}  {s['usd']:>10.4f} USD  {text}")
            if s["unbekannt"]:
                print(f"      ! ohne Preis, nicht im Betrag: "
                      f"{', '.join(s['unbekannt'])}", file=sys.stderr)
        fehlend = [s for s in sitzungen if s["status"] == "nicht gebucht"]
        zuwachs = [s for s in sitzungen if s["status"] == "zuwachs"]
        ohne = [s for s in sitzungen if s["status"] == "ohne zuordnung"]
        if fehlend:
            print(f"-- {len(fehlend)} Sitzung(en) NICHT gebucht, zusammen "
                  f"{sum(s['usd'] for s in fehlend):.4f} USD (Kit-BL-193):")
            for s in fehlend:
                print(f"     {s['pfad']}")
        if zuwachs:
            print(f"-- {len(zuwachs)} Sitzung(en) nach ihrer Buchung "
                  f"weitergelaufen, zusammen +"
                  f"{sum(s['zuwachs_usd'] for s in zuwachs):.4f} USD "
                  f"(Kit-BL-252):")
            for s in zuwachs:
                print(f"     {s['pfad']}")
        if fehlend or zuwachs:
            print("   Je Sitzung druckt `kosten.py sitzung-messen <pfad>` die "
                  "Buchungszeile — bei einer schon gebuchten nur den Zuwachs.")
        if ohne:
            print(f"-- {len(ohne)} Sitzung(en) ohne Zuordnung: Das Ledger "
                  f"traegt bis {bericht['grenze']} Akteur-Buchungen ohne "
                  f"Transkript-Kennung (vor Kit-BL-247). Ob diese Sitzungen "
                  f"darin stecken, sagt nur ein Abgleich von Hand; was ab "
                  f"jetzt ueber `sitzung-messen` gebucht wird, traegt die "
                  f"Kennung.")
        erwaehnt = [s for s in sitzungen if s["status"] == "erwaehnt"]
        if erwaehnt:
            print(f"-- {len(erwaehnt)} Sitzung(en) nur in einer Notiz "
                  f"erwaehnt — den Betrag von Hand gegen die Zeile halten.")
        weg = bericht["verschwunden"]
        if weg:
            print(f"-- {len(weg)} Buchung(en), deren Sitzungsprotokoll es "
                  f"nicht mehr gibt, die juengste vom {max(weg)}: Ob die "
                  f"Sitzung danach noch etwas gekostet hat, misst niemand "
                  f"mehr. Die Agenten-CLI loescht Protokolle nach 30 Tagen; "
                  f"was ueber `sitzung-messen --buchen` gebucht wird, bleibt "
                  f"unter .team-protokolle/ liegen (Kit-BL-398).")
        if not (fehlend or zuwachs or ohne or erwaehnt):
            print("-- Keine Luecke" + (" in dem, was noch da ist" if weg else "")
                  + ": jede Sitzung im Fenster ist gebucht oder laeuft noch.")
        return 3 if (fehlend or zuwachs) else 0

    if befehl == "architekt-schaetzung":
        seit = None
        repo = "."
        pfade = []
        i = 0
        while i < len(rest):
            if rest[i] == "--since":
                if i + 1 >= len(rest):
                    print("Fehler: --since braucht eine Git-Referenz",
                          file=sys.stderr)
                    return 1
                seit = rest[i + 1]
                i += 2
            elif rest[i] == "--repo":
                if i + 1 >= len(rest):
                    print("Fehler: --repo braucht einen Pfad", file=sys.stderr)
                    return 1
                repo = rest[i + 1]
                i += 2
            elif rest[i].startswith("-"):
                # BL-329: dasselbe `else` wie bei `sitzung-messen` — eine
                # unbekannte Option landete still in der Pfadliste.
                print(f"Fehler: unbekanntes Argument '{rest[i]}'",
                      file=sys.stderr)
                print(f"Nutzung: kosten.py {VERBEN['architekt-schaetzung']}",
                      file=sys.stderr)
                return 1
            else:
                pfade.append(rest[i])
                i += 1
        if not seit:
            print("Fehler: --since REF ist Pflicht", file=sys.stderr)
            return 1
        try:
            _, usd = architekt_schaetzung(seit, pfade=pfade or ("plans", "CLAUDE.md"),
                                           repo=repo)
        except RuntimeError as exc:
            print(f"Fehler: {exc}", file=sys.stderr)
            return 1
        print(f"{usd:.4f}")
        return 0

    if befehl in ("architekt-abschluss", "akteur-abschluss"):
        usd_raw = None
        domaene = None
        kaskade = None
        rolle = "architekt" if befehl == "architekt-abschluss" else None
        # BL-143: Hier stand `"api" if befehl == "architekt-abschluss"`. Der
        # Alias buchte damit FEST die API-Achse — gegen die Regel, die seit der
        # Abo-Umstellung in CLAUDE.md und im Architekten-Briefing steht: "Auch
        # Axel und Der Architekt laufen Abo-first — KEINE Rolle ist mehr fest
        # api", und der Architektenwert sei "als Abo-Gegenwert zu buchen und NIE
        # stillschweigend als abgerechneter Betrag auszugeben".
        #
        # Im Feld (Feld B, Kaskade 1) landeten so 16,3990 USD in der
        # Zeile "real via API abgerechnet" des Kontostands — echtes Geld, das
        # nie geflossen ist. Gemerkt hat es niemand beim Buchen, sondern erst
        # beim Lesen der geschriebenen Ledger-Zeile: Die Erfolgsmeldung nannte
        # die Auth-Achse nicht (siehe unten, dieselbe BL-Nummer).
        #
        # Vorbelegung statt Festlegung: --auth bleibt ueberschreibbar, damit ein
        # Architekt, der TATSAECHLICH ueber einen API-Key gearbeitet hat, das
        # sagen kann. Der haeufige Fall ist die Vorgabe, der seltene der Schalter.
        auth = "abo" if befehl == "architekt-abschluss" else None
        notiz = ""
        pfad = ".budget-ledger"
        repo = "."
        bestand = "abbrechen"   # BL-25: nie stillschweigend ueberschreiben
        transkript = None       # BL-247: die Messung hinter dem Betrag
        fenster_von = fenster_bis = None
        i = 0
        while i < len(rest):
            if rest[i] == "--addieren":
                bestand = "addieren"
                i += 1
            elif rest[i] == "--ersetzen":
                bestand = "ersetzen"
                i += 1
            elif rest[i] == "--usd":
                if i + 1 >= len(rest):
                    print("Fehler: --usd braucht einen Wert", file=sys.stderr)
                    return 1
                usd_raw = rest[i + 1]
                i += 2
            elif rest[i] == "--domaene":
                if i + 1 >= len(rest):
                    print("Fehler: --domaene braucht einen Wert (siehe TEAM_DOMAENEN)",
                          file=sys.stderr)
                    return 1
                domaene = rest[i + 1]
                i += 2
            elif rest[i] == "--kaskade":
                if i + 1 >= len(rest):
                    print("Fehler: --kaskade braucht einen Wert", file=sys.stderr)
                    return 1
                kaskade = rest[i + 1]
                i += 2
            elif befehl == "akteur-abschluss" and rest[i] == "--rolle":
                if i + 1 >= len(rest):
                    print("Fehler: --rolle braucht einen Wert", file=sys.stderr)
                    return 1
                rolle = rest[i + 1]
                i += 2
            elif rest[i] == "--auth":   # BL-143: beide Befehle, nicht nur akteur
                if i + 1 >= len(rest):
                    print("Fehler: --auth braucht einen Wert (abo|api|lokal)",
                          file=sys.stderr)
                    return 1
                auth = rest[i + 1]
                i += 2
            elif rest[i] == "--notiz":
                if i + 1 >= len(rest):
                    print("Fehler: --notiz braucht einen Wert", file=sys.stderr)
                    return 1
                notiz = rest[i + 1]
                i += 2
            elif rest[i] == "--notiz-datei":   # BL-249/BL-245
                if i + 1 >= len(rest):
                    print("Fehler: --notiz-datei braucht einen Pfad",
                          file=sys.stderr)
                    return 1
                notiz = _notiz_aus_datei(rest[i + 1])
                if notiz is None:
                    return 1
                i += 2
            elif rest[i] == "--transkript":    # BL-247/BL-252
                if i + 1 >= len(rest):
                    print("Fehler: --transkript braucht eine Kennung oder "
                          "einen Pfad", file=sys.stderr)
                    return 1
                transkript = rest[i + 1]
                i += 2
            elif rest[i] in ("--von", "--bis"):
                if i + 1 >= len(rest):
                    print(f"Fehler: {rest[i]} braucht einen Zeitpunkt",
                          file=sys.stderr)
                    return 1
                try:
                    zeit = zeitpunkt_lesen(rest[i + 1])
                except ValueError:
                    print(f"Fehler: {rest[i]} '{rest[i + 1]}' ist kein "
                          f"Zeitpunkt", file=sys.stderr)
                    return 1
                if rest[i] == "--von":
                    fenster_von = zeit
                else:
                    fenster_bis = zeit
                i += 2
            elif rest[i] == "--pfad":
                if i + 1 >= len(rest):
                    print("Fehler: --pfad braucht einen Wert", file=sys.stderr)
                    return 1
                pfad = rest[i + 1]
                i += 2
            elif rest[i] == "--repo":
                if i + 1 >= len(rest):
                    print("Fehler: --repo braucht einen Pfad", file=sys.stderr)
                    return 1
                repo = rest[i + 1]
                i += 2
            else:
                print(f"Fehler: unbekanntes Argument '{rest[i]}'", file=sys.stderr)
                return 1

        if usd_raw is None:
            print("Fehler: --usd USD ist Pflicht", file=sys.stderr)
            return 1
        try:
            usd = float(usd_raw)
        except ValueError:
            print(f"Fehler: --usd-Wert '{usd_raw}' ist keine Zahl", file=sys.stderr)
            return 1
        if domaene is None:
            print("Fehler: --domaene <domaene> ist Pflicht", file=sys.stderr)
            return 1
        if befehl == "akteur-abschluss":
            if not rolle:
                print("Fehler: --rolle ist Pflicht", file=sys.stderr)
                return 1
            if auth is None:
                print("Fehler: --auth abo|api|lokal ist Pflicht", file=sys.stderr)
                return 1
        if kaskade is None:
            kaskade = kaskade_aus_plan(repo)

        ledger_pfad = pfad if os.path.isabs(pfad) or repo == "." \
            else os.path.join(repo, pfad)
        # BL-247/BL-252: Mit --transkript misst die Buchung das Fenster selbst
        # nach und legt die Messung neben den Betrag — Token je Modell und
        # Sorte, die Kennung des Transkripts und wo das Fenster endet. Ohne
        # bleibt alles wie gestern: eine dollargeborene Sieben-Feld-Zeile.
        quelle = None
        if transkript is None and (fenster_von or fenster_bis):
            print("Fehler: --von/--bis gelten einem Transkript — ohne "
                  "--transkript gibt es nichts nachzumessen.", file=sys.stderr)
            return 1
        if transkript is not None:
            datei = transkript_finden(transkript, repo)
            if datei is None:
                print(f"Fehler: Transkript '{transkript}' nicht gefunden — "
                      f"weder als Pfad noch in der Ablage zu "
                      f"{os.path.abspath(repo)}.", file=sys.stderr)
                return 1
            ende = fenster_bis or jetzt_utc()
            je, antworten_m, _ = sitzung_messen(sitzungs_dateien(datei),
                                                von=fenster_von, bis=ende)
            gemessen, zeilen_m, unbekannt_m = sitzung_kosten(je)
            quelle = {"transkript": transkript_kennung(datei)}
            if fenster_von is not None:
                quelle["von"] = zeitpunkt_text(fenster_von)
            quelle["bis"] = zeitpunkt_text(ende)
            quelle["antworten"] = antworten_m
            quelle["tokens"] = tokens_kompakt(je)
            quelle["preise"] = {m: p for m, p, _k, _u in zeilen_m}
            if unbekannt_m:
                quelle["ohne_preis"] = unbekannt_m
            if abs(gemessen - usd) >= 0.0001:
                quelle["usd_gemessen"] = round(gemessen, 4)
        try:
            ersetzt = akteur_abschluss(usd, domaene, kaskade, rolle, auth,
                                        notiz=notiz, pfad=ledger_pfad,
                                        bestand=bestand, quelle=quelle)
        except ValueError as exc:
            print(f"Fehler: {exc}", file=sys.stderr)
            return 1
        if not ersetzt:
            aktion = "angelegt"
        else:
            aktion = "addiert" if bestand == "addieren" else "ersetzt"
        # BL-143: Die Achse GEHOERT in die Meldung. Vorher las sich ein
        # Fehlgriff nicht — "Architekt-Zeile Kaskade 1 (produkt) angelegt:
        # 16.3990 USD" ist wahr und verschweigt genau das Feld, in dem der
        # Fehler sass. Die Roles-/Ralph-Zeilen nennen ihre Achse laengst
        # ("abo 4.5571 / api 0.0000"); ausgerechnet diese nicht.
        print(f"{rolle.capitalize()}-Zeile Kaskade {kaskade} ({domaene}) "
              f"{aktion}: {usd:.4f} USD ({auth})")
        if quelle:
            print(f"  Beleg in der Zeile: Transkript {quelle['transkript']}, "
                  f"{quelle['antworten']} Antwort(en) bis {quelle['bis']}, "
                  f"Token je Modell (Kit-BL-247).")
            if "usd_gemessen" in quelle:
                print(f"  ! Im Fenster gemessen: {quelle['usd_gemessen']:.4f} "
                      f"USD, gebucht: {usd:.4f} USD — die Zeile traegt beide. "
                      f"Stammt der Betrag aus einer anderen Messung, gehoert "
                      f"deren Fenster dazu (--von/--bis aus der Buchungszeile "
                      f"von sitzung-messen).", file=sys.stderr)
        # BL-252, Richtung (1): Die Buchung ist der EINZIGE Zeitpunkt, an dem
        # sicher jemand hinsieht — also sagt sie selbst, was jetzt gilt. Die
        # Regel dazu steht seit langem im Architekten-Briefing und hat im Feld
        # trotzdem an einem Tag zweimal nicht gegriffen: Ein Closeout hat einen
        # Ausloeser, das Weiterarbeiten in derselben Sitzung hat keinen.
        # Gemessener Preis der vier bekannten Faelle: 66,84 / 26,65 / 3,27 /
        # 43,90 USD, die nach der Buchung entstanden und nie gebucht wurden.
        if rolle == "architekt":
            print("  Diese Sitzung ist abgerechnet. Fuer die naechste Kaskade "
                  "eine NEUE Sitzung oeffnen — was in dieser hier noch "
                  "entsteht, waechst im gebuchten Transkript weiter und faellt "
                  "aus der Abrechnung (Kit-BL-252).")
        return 0

    # BL-4: ralph-abschluss ist derselbe Mechanismus mit anderer Quelle und
    # anderer Zielzeile — .ralph-logs statt .team-logs, rolle=ralph statt
    # roles. Bewusst ein eigener Verb statt einer Erweiterung von
    # rollen-abschluss: zwei getrennte Ledger-Zeilen halten die Trennung
    # Bau <-> Sweep/Fix, an der im Feld ueberhaupt auffiel, dass Ralph fehlte.
    # Die EINE Bedienhandlung stellt team-status.sh --rollen-abschluss her,
    # das beide Verben nacheinander aufruft.
    if befehl in ("rollen-abschluss", "ralph-abschluss"):
        ist_ralph = befehl == "ralph-abschluss"
        rolle_ziel = "ralph" if ist_ralph else "roles"
        logs_default = ".ralph-logs" if ist_ralph else ".team-logs"
        kaskade = None
        domaene = None
        notiz = ""
        logs = None
        pfad = ".budget-ledger"
        repo = "."
        archivieren = False
        bestand = "abbrechen"   # BL-5: nie stillschweigend ueberschreiben
        trotzdem = False        # BL-220: Plan-Gegenprobe uebersteuern
        auch_aeltere = False    # BL-221: zu alte Logs bewusst mitbuchen
        auch_neuere = False     # BL-266: zu neue Logs bewusst mitbuchen
        nur_pruefen = False     # BL-239: alle Riegel, aber nichts schreiben
        haelfte = ("Bau-Haelfte (.ralph-logs)" if ist_ralph
                   else "Rollen-Haelfte (.team-logs)")
        i = 0
        while i < len(rest):
            if rest[i] == "--kaskade":
                if i + 1 >= len(rest):
                    print("Fehler: --kaskade braucht einen Wert", file=sys.stderr)
                    return 1
                kaskade = rest[i + 1]
                i += 2
            elif rest[i] == "--notiz-datei":
                if i + 1 >= len(rest):
                    print("Fehler: --notiz-datei braucht einen Pfad",
                          file=sys.stderr)
                    return 1
                notiz = _notiz_aus_datei(rest[i + 1])
                if notiz is None:
                    return 1
                i += 2
            elif rest[i] == "--nur-pruefen":
                nur_pruefen = True
                i += 1
            elif rest[i] == "--domaene":
                if i + 1 >= len(rest):
                    print("Fehler: --domaene braucht einen Wert (siehe TEAM_DOMAENEN)",
                          file=sys.stderr)
                    return 1
                domaene = rest[i + 1]
                i += 2
            elif rest[i] == "--notiz":
                if i + 1 >= len(rest):
                    print("Fehler: --notiz braucht einen Wert", file=sys.stderr)
                    return 1
                notiz = rest[i + 1]
                i += 2
            elif rest[i] == "--logs":
                logs = []
                i += 1
                while i < len(rest) and not rest[i].startswith("--"):
                    logs.append(rest[i])
                    i += 1
            elif rest[i] == "--pfad":
                if i + 1 >= len(rest):
                    print("Fehler: --pfad braucht einen Wert", file=sys.stderr)
                    return 1
                pfad = rest[i + 1]
                i += 2
            elif rest[i] == "--repo":
                if i + 1 >= len(rest):
                    print("Fehler: --repo braucht einen Pfad", file=sys.stderr)
                    return 1
                repo = rest[i + 1]
                i += 2
            elif rest[i] == "--archivieren":
                archivieren = True
                i += 1
            elif rest[i] == "--addieren":
                bestand = "addieren"
                i += 1
            elif rest[i] == "--ersetzen":
                bestand = "ersetzen"
                i += 1
            elif rest[i] == "--trotzdem":
                trotzdem = True
                i += 1
            elif rest[i] == "--auch-aeltere":
                auch_aeltere = True
                i += 1
            elif rest[i] == "--auch-neuere":
                auch_neuere = True
                i += 1
            else:
                print(f"Fehler: unbekanntes Argument '{rest[i]}'", file=sys.stderr)
                return 1

        if domaene is None:
            print("Fehler: --domaene <domaene> ist Pflicht", file=sys.stderr)
            return 1
        # BL-220: Die UEBERGEBENE Nummer gegen die aus .ralph-plan halten,
        # BEVOR gebucht wird. Im Feld wurde fuer <kaskade> die Stufennummer
        # (der RALPH_CAP der Kaskade, 59) statt der Kaskadennummer (11)
        # eingesetzt -- beide stehen im Plankopf untereinander, beide sind
        # zweistellig. Gebucht wurden zwei Zeilen mit korrekten Betraegen
        # unter einer Kaskade, die es nicht gibt; nichts hat das gemeldet,
        # und der Pruefer schwieg zu Kaskade 11 vollstaendig, weil es zu ihr
        # nichts gab.
        #
        # Nur bei einer REIN NUMERISCHEN Uebergabe: `vor-10` & Co. sind
        # legitime benannte Kaskaden und werden bewusst gesetzt, also nie
        # gegen den Plan gehalten. Fehlt der Plan-Zeiger oder passt sein
        # Muster nicht, wird NICHT geraten (kaskade_aus_plan gibt None).
        #
        # BL-226 -- WOHER der Plan gelesen wird, entscheidet das LEDGER und
        # nicht der Prozess. Der erste Wurf las `.ralph-plan` aus `repo`, also
        # aus dem Arbeitsverzeichnis. In einem Feldprojekt mit laufender
        # Kaskade hat das 25 fremde Testfaelle rot gemacht: Sie buchen in ein
        # Wegwerf-Ledger unter /tmp und uebergeben dabei die Kaskadennummer
        # ihres Szenarios (1, 3, 16) -- gegengehalten wurde der Plan des
        # PROJEKTS (13). Zwei Dinge, die nichts miteinander zu tun haben.
        # Der Plan gehoert zu dem Projekt, dessen Ledger geschrieben wird;
        # liegt das Ledger woanders, gibt es hier keinen Sollwert und damit
        # keine Gegenprobe. Die Wirkung im echten Closeout bleibt voll
        # erhalten: Dort liegt `.budget-ledger` neben `.ralph-plan`.
        ledger_pfad = pfad if os.path.isabs(pfad) or repo == "." \
            else os.path.join(repo, pfad)
        plan_repo = os.path.dirname(ledger_pfad) or "."
        if kaskade is None:
            kaskade = kaskade_aus_plan(repo)
        elif not trotzdem and str(kaskade).isdigit():
            aus_plan = kaskade_aus_plan(plan_repo)
            if aus_plan is not None and str(aus_plan) != str(kaskade):
                print(
                    f"Fehler: .ralph-plan sagt Kaskade {aus_plan}, uebergeben "
                    f"wurde {kaskade} -- nicht gebucht (Kit-BL-220).\n"
                    f"  Verwechslung mit der STUFENnummer (RALPH_CAP)? Beide "
                    f"stehen im Plankopf untereinander.\n"
                    f"  Ist {kaskade} wirklich gemeint, erzwingt `--trotzdem` "
                    f"die Buchung.",
                    file=sys.stderr)
                return 1
        # Skizze H, Welle S6 — der Rueckkanal als Pflicht: Der Closeout
        # verlangt im Abschluss-Doc die Zeile "Kit-Meldungen dieser Kaskade:"
        # (gemeldet, abgelegt oder keine; Entscheid des Owners vor S6). Liegt
        # das Doc der Kaskade neben dem Plan und fehlt ihm die Zeile, wird
        # nicht gebucht — der Kostenabschluss ist Schritt 2 des Closeouts,
        # nach dem Doc. Fehlt das Doc noch, bleibt es still: `vor-N` und
        # Buchungen ausserhalb eines Closeouts haben keines.
        if str(kaskade).isdigit():
            abschluss_doc = os.path.join(plan_repo, plan_ordner(),
                                         f"kaskade-{kaskade}-abschluss.md")
            if os.path.isfile(abschluss_doc):
                import kit_stand
                with open(abschluss_doc, encoding="utf-8", errors="replace") as fh:
                    doc_text = fh.read()
                if kit_stand.zeile_wert(doc_text) is None:
                    print(
                        f"Fehler: {abschluss_doc} traegt die Zeile "
                        f"„{kit_stand.ZEILE}:“ nicht -- nicht gebucht "
                        f"(Skizze H, Welle S6).\n"
                        f"  Der Closeout nennt dort, was diese Kaskade ans Kit "
                        f"gemeldet hat: gemeldet (Datei), abgelegt (Datei) "
                        f"oder keine. Eine geaenderte Kit-Datei nennt "
                        f"`kit_stand.py abweichend --ziel .`; danach noch "
                        f"einmal.",
                        file=sys.stderr)
                    return 1
        if not logs:
            logs = [logs_default]

        # EIN Snapshot S1 fuer Zaehlen UND (optionales) Archivieren — der
        # HM-39/AX-4-Fix. Eine Datei, die NACH diesem glob() neu in logs
        # entsteht, ist weder in S1 noch in der Archiv-Menge; sie bleibt
        # liegen und wird vom naechsten rollen-abschluss korrekt erfasst.
        files = team_log_dateien(logs)
        (abo, api), geparst = log_kosten(logs, split=True, files=files,
                                          return_geparst=True)
        # HM-41/HM-44: nur Dateien, die log_kosten() auch tatsaechlich als
        # gueltig gewertet hat, duerfen archiviert werden -- eine
        # nicht-parsebare ODER eine mit negativem/nicht-endlichem
        # total_cost_usd (0.0 gezaehlt, aber ggf. ein realer, bereits
        # bezahlter Aufruf bzw. ein manipulierter Wert) bleibt liegen statt
        # spurlos im Archiv zu verschwinden.
        nicht_geparst = [f for f in files if f not in geparst]
        # BL-46: Ein Ersatzzettel ueber einen verworfenen Versuch ist gerade
        # KEIN Kostenbeleg -- er kann nicht doppelt zaehlen, und liegen zu
        # bleiben hilft ihm nicht: Im Feld hat genau das den Dauer-Fehlalarm
        # von ledger-pruefen erzeugt, ohne dass es einen dokumentierten Weg
        # heraus gab. Er wird deshalb MIT archiviert und dabei benannt. Nur
        # wirklich unlesbare Dateien bleiben liegen (dort koennte echtes,
        # bezahltes Geld drinstehen) -- und die Meldung nennt jetzt den Weg
        # heraus, statt den Menschen mit der Datei allein zu lassen.
        verworfen_liste = [f for f in nicht_geparst
                           if _ist_verworfener_versuch(f)]
        kaputt = [f for f in nicht_geparst if f not in verworfen_liste]
        for datei, dauer in verworfene_versuche(files=verworfen_liste):
            # BL-326: Der Stub eines abgebrochenen Aufrufs geht denselben Weg
            # ins Archiv, aber er kennt seine Sitzung -- und ueber die laesst
            # sich die Luecke nachmessen.
            stub = _versuch_daten(datei) or {}
            if stub.get("team_versuch") == "abgebrochen":
                print(f"Hinweis: '{datei}' ist ein abgebrochener Rollenaufruf "
                      f"({_abgebrochen_angabe(stub)}, Kosten UNBEKANNT) -- er "
                      f"fehlt in dieser Summe und wird nicht geschaetzt. Der "
                      f"Betrag dieser Kaskade ist damit nachweislich "
                      f"UNVOLLSTAENDIG; nachmessen mit "
                      f"{_messweg(stub.get('session_id'))} (Kit-BL-326).",
                      file=sys.stderr)
                continue
            zeit = f"{dauer} s" if isinstance(dauer, (int, float)) else "unbekannter Dauer"
            print(f"Hinweis: '{datei}' ist ein verworfener Versuch ({zeit}, "
                  f"Kosten UNBEKANNT) -- er fehlt in dieser Summe und wird "
                  f"nicht geschaetzt. Der Betrag dieser Kaskade ist damit "
                  f"nachweislich UNVOLLSTAENDIG (Kit-BL-46).", file=sys.stderr)
        for datei in kaputt:
            print(f"Warnung: '{datei}' konnte nicht als JSON gelesen werden "
                  f"oder enthaelt ein unplausibles total_cost_usd (negativ "
                  f"oder nicht-endlich) -- die Datei fehlt in dieser Summe "
                  f"und bleibt UNARCHIVIERT liegen. Weg heraus: Inhalt "
                  f"ansehen; steht ein echter Betrag darin, ihn mit "
                  f"`akteur-abschluss` nachbuchen, sonst die Datei von Hand "
                  f"nach {os.path.join(os.path.dirname(datei) or '.', 'archiv')}/ "
                  f"verschieben", file=sys.stderr)
        # HM-43: files leer + abo==api==0 ist von "diese Kaskade hatte
        # wirklich keine Team-Kosten" nicht zu unterscheiden, wenn .team-logs
        # bereits archiviert wurde (z. B. durch einen frueheren
        # --archivieren-Lauf) -- team_log_dateien() globbt bewusst nicht
        # rekursiv und sieht archiv/ daher nie. Ohne diese Warnung wurde
        # genau das bei Kaskade 17 real gebucht und war nur per Zufall aus
        # einem Abschluss-Doc rekonstruierbar (siehe Beutebuch HM-43).
        # Nichts zu addieren ist ein No-Op, keine Buchung: Beim Nachlauf einer
        # EINZELNEN Rolle ist die jeweils andere Quelle regulaer leer (Frank
        # laeuft nach, Ralph nicht). Ohne diesen Zweig schrieb --addieren dort
        # "+0.0000" und ueberschrieb dabei Datum und Notiz der bestehenden
        # Zeile mit dem Text des fremden Nachlaufs — plus einer Warnung, die
        # in genau diesem Fall in die Irre fuehrt. Beim manuellen Durchlauf
        # aufgefallen. Nur im addieren-Modus: Ohne bestehende Zeile ist die
        # 0.0000-Buchung samt HM-43-Warnung weiterhin richtig.
        # BL-45: Zeitraum-Abgleich VOR dem Buchen. Deckt zugleich den zweiten
        # Befund aus BL-27 ab: Logs aus mehr als einem Lauf werden hier
        # benannt, statt still der falschen Kaskade zugeschlagen zu werden.
        #
        # BL-221: Bis 2.13.1 war das ein blosser HINWEIS -- der Befund wurde
        # gedruckt und die Fehlzuordnung im selben Zug vollzogen, samt
        # Archivierung der Rohlogs. Der Zustand danach war schlechter als
        # vorher: Die Kosten standen unter der falschen Kaskade UND die
        # Belege waren weg, sodass ein zweiter Aufruf sie nicht mehr fand.
        # Ein Werkzeug, das eine Fehlzuordnung sicher genug erkennt, um sie
        # zu benennen, darf sie nicht ausfuehren. Jetzt: Abbruch vor dem
        # Buchen und vor dem Archivieren, Exit 1, benannte Uebersteuerung
        # `--auch-aeltere` fuer den Fall, dass die Zuordnung wirklich stimmt.
        #
        # Der Fall ist der Regelfall, nicht der Ausreisser: Zwischen zwei
        # Kaskaden liegen Out-of-Loop-Fixe (Frank, `--kaskade vor-N`), und
        # ein Lauf, der nach der letzten Buchung und vor dem naechsten
        # Kaskadenbeginn endet, faellt zwangslaeufig in diese Luecke.
        #
        # BL-307: Die Plandateien kommen aus `plan_repo`, nicht aus `repo` --
        # dieselbe Regel wie BL-226 oben, und sie fehlte hier, weil dieser
        # Riegel sie nie brauchte: Frische Logs sind nie AELTER als ein
        # Kaskadenbeginn. Der Spiegel darunter (BL-266) faengt dagegen JEDES
        # frische Log, sobald im Arbeitsverzeichnis eine Kaskade N+1 liegt.
        # Im Feld war das der erste Update-Selbsttest nach BL-266: ein
        # Wegwerf-Ledger unter /tmp, `--kaskade 1`, und gegengehalten wurde
        # der Beginn der Kaskade 2 des PROJEKTS.
        _beginn, _zu_alt = logs_vor_kaskadenbeginn(files, kaskade, plan_repo)
        if _zu_alt:
            from datetime import datetime as _dt
            marke = "Hinweis" if auch_aeltere else "WARNUNG"
            schluss = ("und werden auf `--auch-aeltere` hin trotzdem unter "
                       "dieser Nummer gebucht:") if auch_aeltere else \
                      ("-- es wird NICHTS gebucht und NICHTS archiviert:")
            print(f"{marke}: {len(_zu_alt)} Log(s) sind AELTER als der Beginn "
                  f"der Kaskade {kaskade} "
                  f"({_dt.fromtimestamp(_beginn).isoformat(timespec='minutes')}) "
                  f"{schluss}",
                  file=sys.stderr)
            for datei, mtime in _zu_alt[:5]:
                print(f"  {datei} ({_dt.fromtimestamp(mtime).isoformat(timespec='minutes')})",
                      file=sys.stderr)
            if len(_zu_alt) > 5:
                print(f"  … und {len(_zu_alt) - 5} weitere", file=sys.stderr)
            print("  Gehoeren sie zu einer Out-of-Loop-Runde zwischen zwei "
                  "Kaskaden, gehoeren sie unter eine eigene benannte Nummer "
                  "(`--kaskade vor-N`) — sonst traegt diese Kaskade fremde "
                  "Kosten (Kit-BL-45).", file=sys.stderr)
            # BL-239 (a): Die Meldung sagt, fuer WELCHE Haelfte sie gilt. Im
            # Feld war die andere Haelfte schon gebucht, als diese Zeile
            # "NICHTS gebucht" sagte — der Wrapper prueft beide jetzt vorher.
            print(f"  Betrifft die {haelfte}.", file=sys.stderr)
            if not auch_aeltere:
                print("  Gehoeren sie doch zu dieser Kaskade, bucht "
                      "`--auch-aeltere` sie mit (Kit-BL-221).", file=sys.stderr)
                return 1

        # BL-266: Dieselbe Pruefung in die ANDERE Richtung -- und sie fehlte
        # ausgerechnet in dem Fall, fuer den `vor-N` erfunden wurde. Der
        # Riegel oben haelt jedes Log gegen den BEGINN EINER KASKADE; eine
        # benannte Nummer hat keinen, also war `_zu_alt` dort immer leer und
        # JEDES Log galt als zugehoerig. Im Feld buchte
        # `--rollen-abschluss vor-15` deshalb alle 14 unarchivierten Logs
        # statt der drei gemeldeten Altlogs (17,68 USD unter der falschen
        # Nummer, Rohlogs im selben Zug archiviert).
        #
        # Die Reihenfolge macht es schlimmer, und deshalb ist ein Hinweis
        # hier zu wenig: Die BL-221-Warnung erscheint NACH einem Lauf, also
        # genau dann, wenn die frischen Laufkosten unarchiviert daneben
        # liegen. Der von ihr empfohlene Befehl trifft damit immer den
        # unguenstigsten Zeitpunkt -- der empfohlene Ausweg war selbst eine
        # Fehlbuchung. Gegen eine Anweisung, die in die Falle fuehrt, hilft
        # kein weiterer Satz im Handbuch, sondern nur ein Riegel.
        #
        # Dieselbe Luecke hat eine NUMERISCHE Kaskade (`Feld B`): Bleibt ein
        # Closeout aus, liegen beim Nachbuchen die Logs der naechsten Kaskade
        # daneben, und `--rollen-abschluss 28` haette beide Saetze unter 28
        # gebucht. Das Ende von N ist der Beginn von N+1 —
        # `fenster_schliessende_kaskade` kennt beide Faelle.
        _ende, _zu_neu = logs_nach_fenster_ende(files, kaskade, plan_repo)
        if _zu_neu:
            from datetime import datetime as _dt
            naechste = fenster_schliessende_kaskade(kaskade)
            vorlauf = kaskade_vorlauf_von(kaskade) is not None
            ziel = (f"die Out-of-Loop-Runde {kaskade}" if vorlauf
                    else f"die Kaskade {kaskade}")
            marke = "Hinweis" if auch_neuere else "WARNUNG"
            schluss = (", werden auf `--auch-neuere` hin aber trotzdem "
                       "unter dieser Nummer gebucht:") if auch_neuere else \
                      (" -- es wird NICHTS gebucht und NICHTS archiviert:")
            print(f"{marke}: {len(_zu_neu)} Log(s) sind JUENGER als der "
                  f"Beginn der Kaskade {naechste} "
                  f"({_dt.fromtimestamp(_ende).isoformat(timespec='minutes')}) "
                  f"und gehoeren damit nicht in {ziel}{schluss}",
                  file=sys.stderr)
            for datei, mtime in _zu_neu[:5]:
                print(f"  {datei} ({_dt.fromtimestamp(mtime).isoformat(timespec='minutes')})",
                      file=sys.stderr)
            if len(_zu_neu) > 5:
                print(f"  … und {len(_zu_neu) - 5} weitere", file=sys.stderr)
            if vorlauf:
                print(f"  Sie gehoeren unter die Kaskadennummer selbst "
                      f"(`--kaskade {naechste}`); buche die Out-of-Loop-Runde "
                      f"VOR dem Lauf oder nach dessen Abschluss (Kit-BL-266).",
                      file=sys.stderr)
            else:
                print(f"  Sie gehoeren zur Kaskade {naechste} (oder zu "
                      f"`vor-{naechste}`). Lege sie beiseite, buche Kaskade "
                      f"{kaskade}, lege sie zurueck und buche danach "
                      f"{naechste} (Kit-BL-266).", file=sys.stderr)
            print(f"  Betrifft die {haelfte}.", file=sys.stderr)
            if not auch_neuere:
                print(f"  Gehoeren sie doch zu {ziel}, bucht "
                      "`--auch-neuere` sie mit (Kit-BL-266).", file=sys.stderr)
                return 1

        # BL-244: `--ersetzen` ohne Logs ersetzte eine korrekte Zeile durch
        # 0.0000 USD — im Feld 6,7523 USD, nach dem halben Abbruch aus BL-239,
        # mit einer Warnung, die NACH der Entscheidung kam. Wer `--ersetzen`
        # schreibt, hat einen Betrag vor Augen; eine Ersetzung durch Null ist
        # nie gemeint. Die Haelfte bleibt deshalb unveraendert (Exit 0, damit
        # die andere Haelfte derselben Bedienhandlung ihre Korrektur bekommt).
        # Beim ERSTaufruf kann 0.0000 richtig sein — dort bleibt die Warnung.
        if bestand == "ersetzen" and not files and abo == 0.0 and api == 0.0:
            print(f"Hinweis: {rolle_ziel.capitalize()}-Zeile Kaskade {kaskade} "
                  f"bleibt UNVERAENDERT — `--ersetzen`, aber in "
                  f"{', '.join(logs)} liegen keine Logs; ersetzt wird nie "
                  f"durch 0.0000 USD (Kit-BL-244). Wurden die Logs schon "
                  f"archiviert (siehe {logs_default}/archiv/), steht ihr "
                  f"Betrag sehr wahrscheinlich schon in der Zeile.",
                  file=sys.stderr)
            return 0
        if nur_pruefen:
            # BL-239: Die Vorpruefung des Wrappers. Alle Riegel oben sind
            # gelaufen; uebrig sind Domaene und Bestand (BL-5), die sonst erst
            # die Buchung selbst meldet — nach der ANDEREN Haelfte. Die
            # Vorpruefung muss genau das vorhersagen, was die Buchung tut,
            # sonst entsteht der halbe Zustand an einer neuen Stelle.
            try:
                pruefe_domaene(domaene)
            except ValueError as exc:
                print(f"Fehler: {exc}", file=sys.stderr)
                return 1
            if bestand == "abbrechen":
                for z in ledger_zeilen(ledger_pfad):
                    if z.get("kaskade") == str(kaskade) and \
                            z.get("rolle") == rolle_ziel:
                        print(f"Fehler: "
                              f"{_bestand_meldung(kaskade, rolle_ziel, z['usd'], abo + api)}",
                              file=sys.stderr)
                        print(f"  Betrifft die {haelfte}.", file=sys.stderr)
                        return 1
            return 0

        if bestand == "addieren" and not files and abo == 0.0 and api == 0.0:
            print(f"{rolle_ziel.capitalize()}-Zeile Kaskade {kaskade} "
                  f"({domaene}) unveraendert: nichts hinzuzufuegen "
                  f"(keine neuen Logs in {', '.join(logs)}).")
            return 0
        if not files and abo == 0.0 and api == 0.0:
            archiv_belegt = any(
                glob.glob(os.path.join(d, "archiv", "*.json")) for d in logs
            )
            print(
                "Warnung: keine Log-Dateien in "
                f"{', '.join(logs)} gefunden -- es wird 0.0000 USD gebucht. "
                "Pruefe VOR dem Buchen, ob diese Kaskade wirklich keine "
                "Kosten hatte oder ob die Logs bereits archiviert "
                f"wurden (siehe {logs_default}/archiv/)"
                + (" -- Archiv enthaelt bereits Dateien!" if archiv_belegt else "")
                + ".",
                file=sys.stderr,
            )
        # BL-247: Die Logs tragen je Aufruf die Token je Modell — gemessen
        # ist alles, es fehlte nur das Mitschreiben.
        je_log, ohne_log = log_tokens(geparst)
        # BL-352, BL-247 (4): je Programm-Stufe Weg, Sekunden und Token ins
        # Quellenfeld; waren alle Logs lokal, traegt die Zeile `auth` `lokal`.
        stufen = programm_quellen(geparst)
        lokal = sum(1 for s in stufen if s["weg"] == "lokal")
        # Welle S3: die Laeufe ueber OpenRouter, mit und ohne Betrag.
        fern = sum(1 for s in stufen if s["weg"] in FERN_WEGE)
        unbekannt = sum(1 for s in stufen if s.get("usd_unbekannt"))
        quelle = None
        if je_log or stufen:
            quelle = {"logs": len(geparst)}
            if je_log:
                quelle["tokens"] = tokens_kompakt(je_log)
                if ohne_log:
                    quelle["ohne_tokens"] = ohne_log
            if stufen:
                # BL-354: Die Zeile der Rollen nennt ihre Laeufe, die des Baus
                # seine Stufen.
                quelle["stufen" if rolle_ziel == "ralph" else "laeufe"] = stufen
        try:
            angefasst = rollen_abschluss(kaskade, abo, api, domaene,
                                          notiz=notiz, pfad=ledger_pfad,
                                          bestand=bestand, rolle=rolle_ziel,
                                          quelle=quelle, lokal=lokal,
                                          logs=len(geparst), fern=fern,
                                          unbekannt=unbekannt)
        except ValueError as exc:
            print(f"Fehler: {exc}", file=sys.stderr)
            return 1
        if not angefasst:
            aktion = "angelegt"
        else:
            aktion = "addiert" if bestand == "addieren" else "ersetzt"
        # BL-266, Weg (3): Die Erfolgsmeldung nennt die ZEITSPANNE der
        # gebuchten Logs. `9 Log(s) archiviert` war von `3 Log(s)` nur an der
        # Zahl zu unterscheiden; im Feld ist die Fehlbuchung nur deshalb
        # aufgefallen, weil der Mensch die erwartete Summe aus der Warnung
        # noch im Kopf hatte. Die Spanne ist unabhaengig vom Riegel nuetzlich
        # -- sie zeigt JEDE Fehlzuordnung, auch die, fuer die es keinen
        # Zeitfenster-Riegel gibt.
        _von, _bis = log_zeitspanne(geparst)
        spanne_hinweis = ""
        if _von is not None:
            from datetime import datetime as _dt2
            spanne_hinweis = (
                f", Logs von {_dt2.fromtimestamp(_von).isoformat(timespec='minutes')}"
                f" bis {_dt2.fromtimestamp(_bis).isoformat(timespec='minutes')}")
        archiv_hinweis = ""
        if archivieren:
            verschoben = _archiviere_dateien(geparst + verworfen_liste)
            archiv_hinweis = f", {len(verschoben)} Log(s) archiviert"
            if verworfen_liste:
                archiv_hinweis += (f" (davon {len(verworfen_liste)} verworfene"
                                    f"(r) Versuch(e) ohne Kostenbeleg)")
            if kaputt:
                archiv_hinweis += (f", {len(kaputt)} nicht-parsebare "
                                    f"Log(s) NICHT archiviert")
        # Bei "addiert" ist abo+api der ZUGANG, nicht der neue Zeilenwert —
        # das Vorzeichen macht den Unterschied sichtbar (BL-5).
        betrag = f"{'+' if aktion == 'addiert' else ''}{abo + api:.4f}"
        print(f"{rolle_ziel.capitalize()}-Zeile Kaskade {kaskade} "
              f"({domaene}) {aktion}: "
              f"{betrag} USD (abo {abo:.4f} / api {api:.4f})"
              f"{spanne_hinweis}{archiv_hinweis}")
        return 0

    # Unerreichbar, seit der Riegel oben jedes unbekannte Verb abfaengt — und
    # genau deshalb ist ein Verb, das in VERBEN steht und keinen Zweig hat, hier
    # sichtbar statt still erfolgreich (BL-253).
    print(f"Befehl '{befehl}' ist angekuendigt, aber nicht gebaut.",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
