#!/usr/bin/env python3
"""startpruefung.py — die gemeinsame Startpruefung der Vollautomatik und der
Plan-Riegel von Ralph (Kit-BL-330, Kit-BL-333, Kit-BL-336).

WAS FEHLTE
    Drei Meldungen aus `Feld G` beschreiben, was die Vollautomatik beim Start
    nicht prueft. Sie startete mit einem Plan, der nicht im Git lag — Ralph
    baute acht Stufen darauf, und weil der Beginn einer Kaskade der
    Add-Commit ihres Plans ist, fielen danach alle Logs des Laufs aus der
    Kaskade (BL-333). Sie startete ohne Red-Team-Fokus und sagte es erst im
    Abschlussbericht — beide Sweeps liefen am Auftrag des Plans vorbei
    (BL-336). Und sie startete, obwohl die Aushaertungs-Sitzung der Kaskade
    nicht gebucht war (BL-330). Das ist EIN Haken, nicht drei: Erst werden
    alle Befunde gesammelt, dann wird entschieden — ein Neustart genuegt.

DIE PRUEFUNGEN, IN DIESER REIHENFOLGE
    Davor, in den Bahnen: Optionen, Phasenlage und Sperre (Exit 2) und der
    Wiederanlauf aus BL-326 (Exit 42) — halbe Arbeit wuerde sonst als
    geaenderter Plan oder schmutziger Baum fehlgedeutet.

    3. Phase 1 faellig: Der aktive Plan liegt im Git und gleicht dem HEAD.
       Sonst ABBRUCH. Fehlt der Plan ganz, bleibt das Ralphs eigener Fehler.
       Dazu der Weg des Baus (BL-352, BL-354): `TEAM_WEG_RALPH` ist
       `entfernt` (die CLI, Default) oder `lokal`; `lokal` braucht
       `TEAM_PROGRAMM_BAU`, und `TEAM_PROGRAMM_BAU_FRIST` ist eine Zahl.
       Sonst ABBRUCH — `gemischt` mit dem Hinweis, dass es spaeter kommt.
    3b. Die Wege der Pruefrollen, deren Phase ansteht (BL-354, Welle S2):
       `TEAM_WEG_HARRY`, `_MARV`, `_FRANK`, `_AXEL` sind `entfernt` oder
       `lokal`; `lokal` braucht `TEAM_PROGRAMM_<ROLLE>` mit seinen
       Platzhaltern, und das Projekt muss zu den festen Pfaden des Programms
       passen (`src/`, `tests/`, `plans/`, das Beutebuch, `notizen/` in der
       .gitignore, fuer Frank `CHANGELOG.md` mit `### Fixes` und
       `fix(uat)`). Sonst ABBRUCH.
    4. Phase 2 oder 3 faellig: Ohne `TEAM_REDTEAM_FOCUS` ABBRUCH — ausser
       mit `TEAM_REDTEAM_OHNE_FOKUS=1`. Den Fokus eines unterbrochenen Laufs
       setzt die Bahn vorher selbst und sagt es mit `--fokus-uebernommen`.
       Ein Fokus, der wortgleich zu einem anderen Plan gehoerte, wird
       gewarnt (BL-284). Sweept eine Rolle lokal, verlangt sie statt der
       Variablen genau einen `fokus`-Zaun im aktiven Plan (Entscheid des
       Owners 2026-12-06); `TEAM_REDTEAM_FOCUS_2` wird dann gewarnt.
    5. Phase 1 faellig: Uebrige schmutzige Pfade, ohne Laufzeitdateien und
       Ignoriertes, werden einmal gewarnt.
    6. Phase 1 faellig, Kaskade N nummeriert, Transkripte vorhanden: Steht die
       juengste interaktive Sitzung nicht unter Kaskade N im Ledger, wird
       gewarnt (`sitzungen-pruefen --kaskade N`, BL-332). Ohne Transkript
       bleibt es still; eine Sitzung aus der Zeit der Buchungen ohne Kennung
       ist keine Luecke.

    Der Abbruch kostet nichts, und der Mensch ist da — die Begruendung aus
    BL-31 ("ein Werkzeug, das den Lauf verweigert, wird umgangen") gilt fuer
    den Sweep, nicht fuer diesen Zeitpunkt. Die Buchung dagegen laesst sich
    ueber den Transkriptpfad nachholen; sie warnt nur (Entscheid des Owners,
    2026-12-04).

DIE AUSGABE
    Je Befund ein Block auf stdout, die erste Zeile mit "✗" (Abbruch) oder
    "⚠" (Warnung). Die letzte Zeile nennt die Fokuslage ("Red-Team-Fokus beim
    Start: …") — danach steht im Lauf-Log, wie gestartet wurde. Die Bahnen
    loggen jede Zeile, wiederholen die Warnungen im Abschlussbericht und
    bilden den Exit-Code nur ab.

NUTZUNG
    startpruefung.py vollautomatik --ab-phase N [--fokus-uebernommen]
    startpruefung.py plan
    startpruefung.py --hilfe

    Welche Pfade als Laufzeitdateien und Ignoriertes gelten, sagen
    TEAM_GUARD_LAUFZEIT und TEAM_GUARD_IGNORIERT in der Umgebung — die
    Bibliothek setzt sie fuer diesen einen Aufruf, ebenso TEAM_WEG_RALPH,
    TEAM_PROGRAMM_BAU und TEAM_PROGRAMM_BAU_FRIST, die Wege und Programme
    der Pruefrollen samt TEAM_PROGRAMM_ROLLEN_FRIST und die Ordner, die mit
    den festen Pfaden des Programms verglichen werden. Bewusst nicht als
    Argument: Unter Windows kann der Interpreter ein .bat-Shim sein, und
    cmd.exe zerlegte ein `|` oder `^` im Muster.

    Exit 0 = nichts zu melden · 3 = Warnungen · 2 = Abbruch, kein Lauf
    gestartet · 1 = Bedienfehler
"""
import os
import re
import subprocess
import sys
from pathlib import Path

# BL-133: Die Ausgabe ist UTF-8 — unabhaengig von der Locale des Wirts.
for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

ABBRUCH, WARNUNG = "✗", "⚠"
FOKUS_ZEILE = "Red-Team-Fokus beim Start:"
ROLLEN = ("harry", "marv")


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def _plan_zeiger():
    """Der Inhalt von .ralph-plan, wie redteam.* ihn ins Fokus-Protokoll
    schreibt; "-" ohne Zeiger."""
    try:
        return Path(".ralph-plan").read_text(encoding="utf-8-sig").strip() or "-"
    except OSError:
        return "-"


def _plan_datei():
    zeiger = _plan_zeiger()
    if zeiger == "-":
        return None
    return re.sub(r"\s", "", zeiger.splitlines()[0])


def plan_befunde():
    """3. Der aktive Plan liegt im Git und gleicht dem HEAD (BL-333)."""
    plan = _plan_datei()
    if not plan or not os.path.isfile(plan):
        return []
    commit = (f'git add -- {plan} && git commit -m "plan: aktiver Plan '
              f'committet"')
    if _git("ls-files", "--error-unmatch", "--", plan).returncode != 0:
        return [(ABBRUCH, [
            f"Der aktive Plan {plan} liegt nicht im Git (Kit-BL-333).",
            "  Ralph baute auf einem Plan, den ein Stash oder Checkout "
            "wegnimmt, und die Kaskade beginnt erst mit dem Commit ihres "
            "Plans — die Logs des Laufs fielen danach aus ihrer Abrechnung.",
            f"  Committen, dann erneut starten: {commit}"])]
    if _git("diff", "--quiet", "HEAD", "--", plan).returncode != 0:
        return [(ABBRUCH, [
            f"Der aktive Plan {plan} weicht vom letzten Commit ab "
            f"(Kit-BL-333).",
            "  Gebaut wuerde nach einem Stand, den kein Commit festhaelt.",
            f"  Committen, dann erneut starten: {commit}"])]
    return []


WEGE = ("entfernt", "lokal")


def weg_befunde(umgebung):
    """3. Der Weg des Baus (BL-352, BL-354 Ebene 1). Ein Abbruch vor jedem
    Start, auch bei Ralph allein: Ein unbekannter Weg fiele sonst still auf
    die CLI zurueck, und `lokal` ohne Befehl wuesste nicht, was es ruft."""
    weg = (umgebung.get("TEAM_WEG_RALPH") or "entfernt").strip()
    befehl = (umgebung.get("TEAM_PROGRAMM_BAU") or "").strip()
    frist = (umgebung.get("TEAM_PROGRAMM_BAU_FRIST") or "").strip()
    setzen = ("  Setzen in team.config.*, dann erneut starten: "
              "TEAM_WEG_RALPH=entfernt (die Agenten-CLI) oder "
              "TEAM_WEG_RALPH=lokal mit TEAM_PROGRAMM_BAU.")
    if weg == "gemischt":
        return [(ABBRUCH, [
            "TEAM_WEG_RALPH='gemischt' gibt es noch nicht — die Auswahl je "
            "Stufe kommt spaeter (Skizze H); heute gelten 'entfernt' und "
            "'lokal' (Kit-BL-354).", setzen])]
    if weg not in WEGE:
        return [(ABBRUCH, [
            f"TEAM_WEG_RALPH='{weg}' ist unbekannt — erlaubt sind 'entfernt' "
            f"und 'lokal' (Kit-BL-354).", setzen])]
    befunde = []
    if weg == "lokal" and not befehl:
        befunde.append((ABBRUCH, [
            "TEAM_WEG_RALPH='lokal', aber TEAM_PROGRAMM_BAU ist leer — der Bau "
            "wuesste nicht, welches Programm er ruft (Kit-BL-352).",
            "  Eintragen in team.config.*: TEAM_PROGRAMM_BAU mit dem Befehl, "
            "{plan} und {stufe} darin — oder TEAM_WEG_RALPH=entfernt."]))
    if weg == "lokal" and frist and not (frist.isdigit() and int(frist) > 0):
        befunde.append((ABBRUCH, [
            f"TEAM_PROGRAMM_BAU_FRIST='{frist}' ist keine Zahl in Sekunden "
            f"(Kit-BL-352).", "  Leer lassen heisst 10800 (drei Stunden)."]))
    return befunde


# BL-354, Welle S2: die Pruefrollen. Welche Phase eine Rolle hat — eine
# Rolle, deren Phase nicht ansteht, wird nicht geprueft (wie der Bau).
ROLLEN_PHASE = (("harry", 2), ("marv", 3), ("frank", 4), ("axel", 4))
PLATZHALTER = {"harry": ("{plan}", "{von}"), "marv": ("{plan}", "{von}"),
               "frank": ("{hm}",), "axel": ("{hm}",)}


def _programmstufe():
    """Das Werkzeug der Programm-Stufe, fuer die festen Pfade und den
    fokus-Zaun — eine Fassung fuer beide Pruefungen. None, wenn es fehlt."""
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        import programmstufe
    except ImportError:
        return None
    return programmstufe


def rollen_wege(umgebung, ab_phase):
    """{rolle: weg} der Pruefrollen, deren Phase ansteht."""
    return {rolle: (umgebung.get(f"TEAM_WEG_{rolle.upper()}") or "entfernt").strip()
            for rolle, phase in ROLLEN_PHASE if ab_phase <= phase}


def rollen_weg_befunde(umgebung, ab_phase):
    """Die Wege der Pruefrollen (BL-354, Welle S2), wie der des Baus: ein
    unbekannter Weg, `lokal` ohne Befehl oder ohne Platzhalter und die festen
    Pfade des Programms sind ein Abbruch vor jedem Start."""
    befunde, lokale = [], []
    for rolle, weg in rollen_wege(umgebung, ab_phase).items():
        name = f"TEAM_WEG_{rolle.upper()}"
        programm = f"TEAM_PROGRAMM_{rolle.upper()}"
        if weg not in WEGE:
            befunde.append((ABBRUCH, [
                f"{name}='{weg}' ist unbekannt — erlaubt sind 'entfernt' und "
                f"'lokal'; die Auswahl je Stufe gibt es nur beim Bau "
                f"(Kit-BL-354).",
                f"  Setzen in team.config.*, dann erneut starten: {name}="
                f"entfernt (die Agenten-CLI) oder {name}=lokal mit {programm}."]))
            continue
        if weg != "lokal":
            continue
        lokale.append(rolle)
        befehl = (umgebung.get(programm) or "").strip()
        if not befehl:
            befunde.append((ABBRUCH, [
                f"{name}='lokal', aber {programm} ist leer — die Rolle wuesste "
                f"nicht, welches Programm sie ruft (Kit-BL-354).",
                f"  Eintragen in team.config.*: {programm} mit "
                f"{' und '.join(PLATZHALTER[rolle])} darin — oder {name}="
                f"entfernt."]))
            continue
        fehlt = [p for p in PLATZHALTER[rolle] if p not in befehl]
        if fehlt:
            befunde.append((ABBRUCH, [
                f"{programm} traegt {' und '.join(fehlt)} nicht — ohne "
                f"Platzhalter arbeitete das Programm an etwas anderem, als das "
                f"Kit zaehlt (Kit-BL-354)."]))
    frist = (umgebung.get("TEAM_PROGRAMM_ROLLEN_FRIST") or "").strip()
    if lokale and frist and not (frist.isdigit() and int(frist) > 0):
        befunde.append((ABBRUCH, [
            f"TEAM_PROGRAMM_ROLLEN_FRIST='{frist}' ist keine Zahl in Sekunden "
            f"(Kit-BL-354).", "  Leer lassen heisst 10800 (drei Stunden)."]))
    werkzeug = _programmstufe()
    if lokale and werkzeug is not None:
        saetze = werkzeug.feste_pfade_befunde(lokale, umgebung)
        if saetze:
            befunde.append((ABBRUCH, [
                "Die lokalen Rollen passen nicht zu den festen Pfaden ihres "
                "Programms — die Werkbank liest die Ordner des Kits nicht, bis "
                "S5 sie aus der Konfiguration nimmt (Kit-BL-354):"]
                + [f"    {satz}" for satz in saetze]
                + ["  Angleichen oder die Rolle entfernt fahren "
                   "(TEAM_WEG_<ROLLE>=entfernt), dann erneut starten."]))
    return befunde


def zaun_befunde(lokale_sweeps, fokus2):
    """Der Fokus eines lokalen Sweeps ist der fokus-Zaun des Plans (Entscheid
    des Owners 2026-12-06) — verlangt wird er statt TEAM_REDTEAM_FOCUS."""
    if not lokale_sweeps:
        return []
    namen = ", ".join(r.capitalize() for r in lokale_sweeps)
    befunde = []
    plan = _plan_datei()
    werkzeug = _programmstufe()
    grund = None
    if not plan or not os.path.isfile(plan):
        grund = (f"kein aktiver Plan ({plan or '.ralph-plan fehlt'}) — der lokale "
                 f"Sweep nimmt seinen Fokus aus dessen fokus-Zaun")
    elif werkzeug is not None:
        try:
            werkzeug.fokus_zaun(Path(plan).read_text(encoding="utf-8-sig"))
        except (ValueError, OSError) as fehler:
            grund = f"{plan}: {fehler}"
    if grund:
        befunde.append((ABBRUCH, [
            f"Lokal sweepen {namen} nach dem fokus-Zaun des Plans, nicht nach "
            f"TEAM_REDTEAM_FOCUS (Kit-BL-354) — {grund}.",
            "  Im Plan genau einen Zaun ```fokus mit Zeilen naht: (Pflicht), "
            "bewusst: und marv: anlegen und committen, dann erneut starten."]))
    if fokus2:
        befunde.append((WARNUNG, [
            f"TEAM_REDTEAM_FOCUS_2 bestellt einen zweiten Durchgang — lokal gibt "
            f"es ihn nicht ({namen}): Der Fokus des Programms ist der Zaun des "
            f"Plans, den der erste Durchgang prueft (Kit-BL-296, Kit-BL-354)."]))
    return befunde


def _fokus_protokoll(rolle):
    """(plan, fokus) aus .team-logs/fokus-<rolle>.txt, oder None."""
    pfad = Path(".team-logs") / f"fokus-{rolle}.txt"
    try:
        zeilen = pfad.read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return None
    if len(zeilen) < 2:
        return None
    return zeilen[1].strip(), "\n".join(zeilen[2:]).strip()


def fokus_befunde(fokus, fokus2, uebernommen, ohne):
    """4. Der Red-Team-Fokus (BL-336). Gibt (befunde, fokuslage)."""
    befunde = []
    if fokus and uebernommen:
        lage = "aus dem unterbrochenen Lauf übernommen (Kit-BL-336)"
    elif fokus:
        lage = "gesetzt (TEAM_REDTEAM_FOCUS)"
    elif ohne:
        lage = ("ohne Fokus auf Ansage (TEAM_REDTEAM_OHNE_FOKUS=1) — die "
                "Sweeps laufen mit dem Grundauftrag")
    else:
        lage = "FEHLT"
        zweiter = (" TEAM_REDTEAM_FOCUS_2 bestellt nur den zweiten "
                   "Durchgang; der erste braeuchte TEAM_REDTEAM_FOCUS."
                   if fokus2 else "")
        befunde.append((ABBRUCH, [
            "Kein Red-Team-Fokus: Harry und Marv liefen mit dem Grundauftrag "
            "an den Naehten vorbei, die der Plan benennt (Kit-BL-336)."
            + zweiter,
            "  Setzen, dann erneut starten: TEAM_REDTEAM_FOCUS='<Naehte des "
            "Plans>' (bash) bzw. $env:TEAM_REDTEAM_FOCUS = '<Naehte des "
            "Plans>' (pwsh).",
            "  Bewusst ohne Fokus: TEAM_REDTEAM_OHNE_FOKUS=1."]))
    if fokus and not uebernommen:
        plan = _plan_zeiger()
        for rolle in ROLLEN:
            alt = _fokus_protokoll(rolle)
            if alt and alt[1] == fokus.strip() and alt[0] != plan:
                befunde.append((WARNUNG, [
                    f"Der gesetzte Fokus ist wortgleich der Fokus zu {alt[0]} "
                    f"— vermutlich aus der vorigen Kaskade stehengeblieben "
                    f"(Kit-BL-284).",
                    f"  Gilt er wirklich fuer {plan}, ist nichts zu tun; "
                    f"sonst TEAM_REDTEAM_FOCUS neu setzen."]))
                break
    return befunde, lage


def schmutz_befunde(laufzeit, ignoriert):
    """5. Uebrige schmutzige Pfade, einmal gewarnt (BL-333)."""
    r = _git("status", "--porcelain")
    if r.returncode != 0:
        return []
    pfade = []
    for zeile in r.stdout.splitlines():
        pfad = zeile[3:]
        if not pfad:
            continue
        if laufzeit and re.search(laufzeit, pfad):
            continue
        if ignoriert and re.search(ignoriert, pfad):
            continue
        pfade.append(pfad)
    if not pfade:
        return []
    zeilen = [f"Der Arbeitsbaum ist beim Start NICHT sauber — {len(pfade)} "
              f"Pfad(e) (Kit-BL-333):"]
    zeilen += [f"    {p}" for p in pfade[:20]]
    if len(pfade) > 20:
        zeilen.append(f"    … und {len(pfade) - 20} weitere")
    zeilen.append("  Diese Pfade werden keiner Rolle angelastet, solange sie "
                  "unveraendert bleiben — ein Commit, der sie mitnimmt, ist "
                  "von fremder Arbeit nicht mehr zu trennen. Bitte committen.")
    return [(WARNUNG, zeilen)]


def buchungs_befunde():
    """6. Die Aushaertung der Kaskade ist gebucht (BL-330)."""
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        import kosten
    except ImportError:
        return []
    kaskade = kosten.kaskade_aus_plan(".")
    if kaskade is None or not kosten.transkripte_aus_projekt("."):
        return []
    try:
        urteil = kosten.sitzungen_pruefen(".", kaskade=kaskade)["kaskade"]
    except Exception as fehler:  # noqa: BLE001 — eine Warnung, kein Absturz
        return [(WARNUNG, [f"Die Buchung der Kaskade {kaskade} liess sich "
                           f"nicht pruefen ({fehler}) — NICHT geprueft "
                           f"(Kit-BL-330)."])]
    s = urteil["sitzung"]
    if s is None or urteil["status"] == "gebucht":
        return []
    if s.get("status") == "ohne zuordnung":
        return []
    wer = (f"die juengste Sitzung {s['kennung']} "
           f"({s['letzte'].astimezone():%Y-%m-%d %H:%M}, {s['usd']:.4f} USD)")
    if urteil["status"] == "andere kaskade":
        was = (f"ist unter Kaskade {', '.join(urteil['unter'])} gebucht, "
               f"NICHT unter Kaskade {kaskade}")
    else:
        was = "ist NICHT gebucht"
    return [(WARNUNG, [
        f"Kaskade {kaskade}: {was} — {wer}. Vermutlich die Aushaertung "
        f"(Kit-BL-330).",
        f"  Der Lauf startet trotzdem; nachholen ueber den Transkriptpfad: "
        f"kosten.py sitzung-messen {s['pfad']} --buchen <domaene> "
        f"--kaskade {kaskade}"])]


def _drucken(befunde, fokuslage):
    for marke, zeilen in befunde:
        print(f"{marke} {zeilen[0]}")
        for zeile in zeilen[1:]:
            print(zeile)
    if fokuslage:
        print(f"{FOKUS_ZEILE} {fokuslage}")


def _ergebnis(befunde):
    if any(m == ABBRUCH for m, _ in befunde):
        print("Kein Lauf gestartet — nichts gekostet (Kit-BL-330, "
              "Kit-BL-333, Kit-BL-336).")
        return 2
    return 3 if befunde else 0


def vollautomatik(ab_phase, uebernommen=False, umgebung=None):
    umgebung = os.environ if umgebung is None else umgebung
    laufzeit = umgebung.get("TEAM_GUARD_LAUFZEIT") or ""
    ignoriert = umgebung.get("TEAM_GUARD_IGNORIERT") or ""
    befunde = []
    fokuslage = "nicht noetig (Start bei Phase 4)"
    if ab_phase <= 1:
        befunde += plan_befunde()
        befunde += weg_befunde(umgebung)
    befunde += rollen_weg_befunde(umgebung, ab_phase)
    if ab_phase <= 3:
        fokus = (umgebung.get("TEAM_REDTEAM_FOCUS") or "").strip()
        fokus2 = (umgebung.get("TEAM_REDTEAM_FOCUS_2") or "").strip()
        ohne = (umgebung.get("TEAM_REDTEAM_OHNE_FOKUS") or "").strip() == "1"
        # BL-354: Ein lokaler Sweep nimmt seinen Fokus aus dem fokus-Zaun des
        # Plans; die Variable verlangt nur noch ein Sweep ueber die CLI.
        wege = rollen_wege(umgebung, ab_phase)
        sweeps = [r for r in ("harry", "marv") if r in wege]
        lokal = [r for r in sweeps if wege[r] == "lokal"]
        if len(lokal) < len(sweeps):
            neu, fokuslage = fokus_befunde(fokus, fokus2, uebernommen, ohne)
            befunde += neu
        if lokal:
            befunde += zaun_befunde(lokal, fokus2)
            zaun = ("fokus-Zaun des Plans (lokal: "
                    + ", ".join(r.capitalize() for r in lokal) + ", Kit-BL-354)")
            fokuslage = (zaun if len(lokal) == len(sweeps)
                         else f"{fokuslage}; {zaun}")
    if ab_phase <= 1:
        befunde += schmutz_befunde(laufzeit, ignoriert)
        befunde += buchungs_befunde()
    _drucken(befunde, fokuslage)
    return _ergebnis(befunde)


def plan(umgebung=None):
    umgebung = os.environ if umgebung is None else umgebung
    befunde = plan_befunde() + weg_befunde(umgebung)
    if befunde:
        befunde[-1][1].append("  Kein Aufruf, keine Kosten.")
    _drucken(befunde, None)
    return 2 if befunde else 0


def _hilfe():
    print(__doc__.strip())
    return 0


def main(argv):
    if not argv or argv[0] in ("--hilfe", "--help", "-h"):
        return _hilfe() if argv else _bedienfehler("Modus fehlt")
    modus, rest = argv[0], argv[1:]
    if any(a in ("--hilfe", "--help", "-h") for a in rest):
        return _hilfe()
    if modus == "plan":
        if rest:
            return _bedienfehler(f"unbekanntes Argument '{rest[0]}'")
        return plan()
    if modus != "vollautomatik":
        return _bedienfehler(f"unbekannter Modus '{modus}'")
    werte = {"--ab-phase": None}
    uebernommen = False
    i = 0
    while i < len(rest):
        if rest[i] == "--fokus-uebernommen":
            uebernommen = True
            i += 1
            continue
        if rest[i] not in werte:
            return _bedienfehler(f"unbekanntes Argument '{rest[i]}'")
        if i + 1 >= len(rest):
            return _bedienfehler(f"{rest[i]} braucht einen Wert")
        werte[rest[i]] = rest[i + 1]
        i += 2
    try:
        ab_phase = int(werte["--ab-phase"])
    except (TypeError, ValueError):
        return _bedienfehler("--ab-phase braucht 1, 2, 3 oder 4")
    if ab_phase not in (1, 2, 3, 4):
        return _bedienfehler("--ab-phase braucht 1, 2, 3 oder 4")
    return vollautomatik(ab_phase, uebernommen)


def _bedienfehler(text):
    print(f"startpruefung.py: {text} — Nutzung: startpruefung.py --hilfe",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
