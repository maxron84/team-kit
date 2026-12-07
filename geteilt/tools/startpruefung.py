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
       `entfernt` (die CLI, Default), `lokal` oder `openrouter` (dasselbe
       Programm ueber OpenRouter, Welle S3); `lokal` und `openrouter`
       brauchen `TEAM_PROGRAMM_BAU` mit `{plan}` und `{stufe}` (eine offene
       Klammer nennt ihre Ursache, BL-377), und `TEAM_PROGRAMM_BAU_FRIST` ist
       eine Zahl. Sonst ABBRUCH — `gemischt` mit dem Hinweis, dass es
       spaeter kommt.
    3b. Die Wege der Pruefrollen, deren Phase ansteht (BL-354, Welle S2):
       `TEAM_WEG_HARRY`, `_MARV`, `_FRANK`, `_AXEL` sind `entfernt`, `lokal`
       oder `openrouter`; die beiden Programm-Wege brauchen
       `TEAM_PROGRAMM_<ROLLE>` mit seinen Platzhaltern, und das Projekt muss
       zu den festen Pfaden des Programms passen (`src/`, `tests/`, `plans/`,
       das Beutebuch, `notizen/` in der .gitignore, fuer Frank
       `CHANGELOG.md` mit `### Fixes` und `fix(uat)`). Sonst ABBRUCH.
    3c. Der Weg ueber OpenRouter (Welle S3, Entscheid des Owners
       2026-12-06): `TEAM_PROGRAMM_OPENROUTER` sind Zuweisungen `NAME=WERT`
       (Vorgabe `WERKBANK_OPENROUTER=1`), und `OPENROUTER_API_KEY` steht in
       der Umgebung — sonst ABBRUCH. Den Betrag einer Pruefrolle ueber
       OpenRouter nennt das Programm nicht; das wird gewarnt. Laeuft ein Weg
       `lokal`, obwohl der Schalter in der Umgebung steht, wird gewarnt: Das
       Kit nimmt ihn dem Programm heraus.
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
       ist keine Luecke. BL-379: Steht unter N eine Architekten-Zeile mit
       einem Transkript, dessen Fenster nach dem Commit des Plans endet, ist
       die Planung gebucht, gleich aus welchem Ordner sie lief; die Zeile
       eines Programmlaufs des Architekten zaehlt nicht (sie traegt kein
       Transkript, Welle S4). Eine Sitzung, die unter einer anderen Kaskade
       steht, schlaegt die Warnung nie zum Buchen unter N vor.
    7. Bei jedem Start: Weicht eine Kit-Datei von `team/.kit-stand` ab, wird
       gewarnt — sie gehoert ans Kit (`kit-melden`), und der Closeout nennt
       die Meldung in der Zeile „Kit-Meldungen dieser Kaskade“ (Skizze H,
       Welle S6; Entscheid des Owners: warnen, nicht anhalten).

    Der Abbruch kostet nichts, und der Mensch ist da — die Begruendung aus
    BL-31 ("ein Werkzeug, das den Lauf verweigert, wird umgangen") gilt fuer
    den Sweep, nicht fuer diesen Zeitpunkt. Die Buchung dagegen laesst sich
    ueber den Transkriptpfad nachholen; sie warnt nur (Entscheid des Owners,
    2026-12-04).

DIE AUSGABE
    Je Befund ein Block auf stdout, die erste Zeile mit "✗" (Abbruch) oder
    "⚠" (Warnung). Laeuft ein Weg nicht ueber die CLI oder kommt einer nicht
    aus der Konfiguration, nennt die vorletzte Zeile die Wege mit ihrer
    Herkunft ("Wege beim Start: …" — Zuruf, Umgebung oder Konfiguration;
    Welle S3); im Normalfall fehlt sie (BL-14). Die letzte Zeile nennt die
    Fokuslage ("Red-Team-Fokus beim Start: …") — danach steht im Lauf-Log,
    wie gestartet wurde. Die Bahnen loggen jede Zeile, wiederholen die
    Warnungen im Abschlussbericht und bilden den Exit-Code nur ab.

NUTZUNG
    startpruefung.py vollautomatik --ab-phase N [--fokus-uebernommen]
    startpruefung.py plan
    startpruefung.py --hilfe

    Welche Pfade als Laufzeitdateien und Ignoriertes gelten, sagen
    TEAM_GUARD_LAUFZEIT und TEAM_GUARD_IGNORIERT in der Umgebung — die
    Bibliothek setzt sie fuer diesen einen Aufruf, ebenso TEAM_WEG_RALPH,
    TEAM_PROGRAMM_BAU und TEAM_PROGRAMM_BAU_FRIST, die Wege und Programme
    der Pruefrollen samt TEAM_PROGRAMM_ROLLEN_FRIST, TEAM_PROGRAMM_OPENROUTER,
    die Herkunft je Weg (TEAM_WEG_QUELLE_<ROLLE>: zuruf, umgebung oder
    konfiguration; TEAM_WEG_ZURUF: der zugerufene Weg) und die Ordner, die
    mit den festen Pfaden des Programms verglichen werden. Bewusst nicht als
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


WEGE = ("entfernt", "lokal", "openrouter")
# Die Wege, auf denen das Programm laeuft statt der Agenten-CLI (Welle S3:
# `openrouter` ist dasselbe Programm ueber OpenRouter).
PROGRAMM_WEGE = ("lokal", "openrouter")
ERLAUBT = "erlaubt sind 'entfernt', 'lokal' und 'openrouter'"
ZURUFEN = ("  Fuer einen Lauf zurufen: --lokal, --openrouter oder --entfernt "
           "(Kit-BL-354, Welle S3).")
OPENROUTER_VORGABE = "WERKBANK_OPENROUTER=1"
OPENROUTER_SCHLUESSEL = "OPENROUTER_API_KEY"
ZUWEISUNG = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=\S*$")
# BL-377: Eine Klammer, die nicht schliesst — so kommt ein Befehl an, der in
# der Vorgabeform `${NAME:-…}` von team.config.sh steht: bash beendet die
# Expansion an der ersten `}` und haengt den Rest woertlich an
# (`bau {plan {stufe}}`).
OFFENE_KLAMMER = re.compile(r"\{(plan|stufe|von|hm)(?!\})")


def weg_quelle(umgebung, rolle):
    """Woher der Weg der Rolle kommt (Welle S3): 'Zuruf --<weg>', 'Umgebung
    (TEAM_WEG_<ROLLE>)' oder 'Konfiguration'. Die Bahn sagt es in
    TEAM_WEG_QUELLE_<ROLLE>; ohne die Angabe (ein Aufruf von Hand) gilt die
    Konfiguration."""
    quelle = (umgebung.get(f"TEAM_WEG_QUELLE_{rolle.upper()}") or "").strip()
    if quelle == "zuruf":
        weg = (umgebung.get("TEAM_WEG_ZURUF") or
               umgebung.get(f"TEAM_WEG_{rolle.upper()}") or "").strip()
        return f"Zuruf --{weg}"
    if quelle == "umgebung":
        return f"Umgebung, TEAM_WEG_{rolle.upper()}"
    return "Konfiguration"


def _herkunft(umgebung, rolle):
    """' (Zuruf --lokal)' fuer eine Meldung — leer bei der Konfiguration."""
    quelle = weg_quelle(umgebung, rolle)
    return "" if quelle == "Konfiguration" else f" ({quelle})"


def klammer_befunde(name, befehl, platzhalter):
    """BL-377: die Platzhalter eines Befehls — fehlende und zerbrochene. Ein
    Satz je Befund."""
    saetze = []
    offen = sorted({m.group(1) for m in OFFENE_KLAMMER.finditer(befehl)})
    if offen:
        saetze.append(
            f"{name} traegt eine offene Klammer ({', '.join('{' + o for o in offen)}"
            f" ohne '}}'): '{befehl}' — vermutlich steht der Befehl in "
            f"team.config.sh in der Vorgabeform NAME=\"${{NAME:-…}}\", und bash "
            f"beendet sie an der ersten '}}' (Kit-BL-377). Als einfache "
            f"Zuweisung eintragen: {name}=\"…\".")
    fehlt = [p for p in platzhalter if p not in befehl]
    if fehlt and not offen:
        saetze.append(f"{name} traegt {' und '.join(fehlt)} nicht — ohne "
                      f"Platzhalter arbeitete das Programm an etwas anderem, "
                      f"als das Kit zaehlt (Kit-BL-354).")
    return saetze


def openrouter_zuweisungen(wert):
    """[(name, wert)] aus TEAM_PROGRAMM_OPENROUTER, oder ValueError mit dem
    Grund. Leer heisst die Vorgabe."""
    wert = (wert or "").strip() or OPENROUTER_VORGABE
    paare = []
    for teil in wert.split():
        if not ZUWEISUNG.match(teil):
            raise ValueError(f"'{teil}' ist keine Zuweisung NAME=WERT")
        name, _, inhalt = teil.partition("=")
        paare.append((name, inhalt))
    return paare


def openrouter_befunde(umgebung, rollen):
    """3c. Der Weg ueber OpenRouter (Welle S3): die Zuweisungen fuer das
    Programm und der Schluessel. `rollen` sind die Namen, die ihn gehen."""
    if not rollen:
        return []
    namen = ", ".join(rollen)
    befunde = []
    try:
        openrouter_zuweisungen(umgebung.get("TEAM_PROGRAMM_OPENROUTER"))
    except ValueError as grund:
        befunde.append((ABBRUCH, [
            f"TEAM_PROGRAMM_OPENROUTER ist nicht lesbar: {grund} — damit "
            f"sagt das Kit dem Programm, dass es ueber OpenRouter laeuft "
            f"({namen}; Kit-BL-354, Welle S3).",
            f"  Leer lassen heisst {OPENROUTER_VORGABE} (die Werkbank); "
            f"mehrere Zuweisungen mit Leerzeichen trennen."]))
    if not (umgebung.get(OPENROUTER_SCHLUESSEL) or "").strip():
        befunde.append((ABBRUCH, [
            f"Ueber OpenRouter ({namen}), aber {OPENROUTER_SCHLUESSEL} fehlt "
            f"in der Umgebung — ohne Schluessel lehnte das Programm ab "
            f"(Kit-BL-354, Welle S3).",
            f"  Den Schluessel setzen oder ohne --openrouter starten."]))
    return befunde


def schalter_befunde(umgebung, lokale):
    """Ein Schalter fuer OpenRouter in der Umgebung, waehrend ein Weg `lokal`
    ist: Das Kit nimmt ihn dem Programm heraus — sonst liefe ein lokaler Lauf
    still ueber OpenRouter. Eine Warnung, kein Abbruch."""
    if not lokale:
        return []
    try:
        paare = openrouter_zuweisungen(umgebung.get("TEAM_PROGRAMM_OPENROUTER"))
    except ValueError:
        return []
    gesetzt = [n for n, _ in paare
               if (umgebung.get(n) or "").strip() not in ("", "0")]
    if not gesetzt:
        return []
    return [(WARNUNG, [
        f"{', '.join(gesetzt)} steht in der Umgebung, der Weg von "
        f"{', '.join(lokale)} ist aber lokal — das Kit nimmt den Schalter dem "
        f"Programm heraus, ebenso {OPENROUTER_SCHLUESSEL}; kein Weg wechselt "
        f"von selbst (Kit-BL-354, Welle S3).",
        "  Ueber OpenRouter laeuft ein Lauf nur auf Zuruf: --openrouter."])]


def weg_befunde(umgebung):
    """3. Der Weg des Baus (BL-352, BL-354 Ebene 1). Ein Abbruch vor jedem
    Start, auch bei Ralph allein: Ein unbekannter Weg fiele sonst still auf
    die CLI zurueck, und `lokal` ohne Befehl wuesste nicht, was es ruft."""
    weg = (umgebung.get("TEAM_WEG_RALPH") or "entfernt").strip()
    befehl = (umgebung.get("TEAM_PROGRAMM_BAU") or "").strip()
    frist = (umgebung.get("TEAM_PROGRAMM_BAU_FRIST") or "").strip()
    herkunft = _herkunft(umgebung, "ralph")
    setzen = ("  Setzen in team.config.*, dann erneut starten: "
              "TEAM_WEG_RALPH=entfernt (die Agenten-CLI), lokal oder "
              "openrouter mit TEAM_PROGRAMM_BAU.")
    if weg == "gemischt":
        return [(ABBRUCH, [
            "TEAM_WEG_RALPH='gemischt' gibt es noch nicht — die Auswahl je "
            f"Stufe kommt spaeter (Skizze H); heute gelten 'entfernt', "
            f"'lokal' und 'openrouter' (Kit-BL-354).", setzen, ZURUFEN])]
    if weg not in WEGE:
        return [(ABBRUCH, [
            f"TEAM_WEG_RALPH='{weg}' ist unbekannt — {ERLAUBT} (Kit-BL-354).",
            setzen, ZURUFEN])]
    befunde = []
    if weg in PROGRAMM_WEGE and not befehl:
        befunde.append((ABBRUCH, [
            f"TEAM_WEG_RALPH='{weg}'{herkunft}, aber TEAM_PROGRAMM_BAU ist "
            f"leer — der Bau wuesste nicht, welches Programm er ruft "
            f"(Kit-BL-352).",
            "  Eintragen in team.config.*: TEAM_PROGRAMM_BAU mit dem Befehl, "
            "{plan} und {stufe} darin — oder ueber die Agenten-CLI bauen "
            "(TEAM_WEG_RALPH=entfernt, fuer einen Lauf --entfernt)."]))
    elif weg in PROGRAMM_WEGE:
        saetze = klammer_befunde("TEAM_PROGRAMM_BAU", befehl,
                                 ("{plan}", "{stufe}"))
        if saetze:
            befunde.append((ABBRUCH, saetze))
    if weg in PROGRAMM_WEGE and frist and not (frist.isdigit() and int(frist) > 0):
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
    unbekannter Weg, ein Programm-Weg ohne Befehl oder ohne Platzhalter und
    die festen Pfade des Programms sind ein Abbruch vor jedem Start."""
    befunde, lokale = [], []
    for rolle, weg in rollen_wege(umgebung, ab_phase).items():
        name = f"TEAM_WEG_{rolle.upper()}"
        programm = f"TEAM_PROGRAMM_{rolle.upper()}"
        if weg not in WEGE:
            befunde.append((ABBRUCH, [
                f"{name}='{weg}' ist unbekannt — {ERLAUBT}; die Auswahl je "
                f"Stufe gibt es nur beim Bau (Kit-BL-354).",
                f"  Setzen in team.config.*, dann erneut starten: {name}="
                f"entfernt (die Agenten-CLI), lokal oder openrouter mit "
                f"{programm}.", ZURUFEN]))
            continue
        if weg not in PROGRAMM_WEGE:
            continue
        lokale.append(rolle)
        befehl = (umgebung.get(programm) or "").strip()
        if not befehl:
            befunde.append((ABBRUCH, [
                f"{name}='{weg}'{_herkunft(umgebung, rolle)}, aber {programm} "
                f"ist leer — die Rolle wuesste nicht, welches Programm sie "
                f"ruft (Kit-BL-354).",
                f"  Eintragen in team.config.*: {programm} mit "
                f"{' und '.join(PLATZHALTER[rolle])} darin — oder ueber die "
                f"Agenten-CLI ({name}=entfernt, fuer einen Lauf --entfernt)."]))
            continue
        saetze = klammer_befunde(programm, befehl, PLATZHALTER[rolle])
        if saetze:
            befunde.append((ABBRUCH, saetze))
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
                "Die Rollen ueber ihr Programm passen nicht zu dessen festen "
                "Pfaden — dieses Programm liest die Ordner des Kits nicht; die "
                "Werkbank des Kits (install --lokal) nimmt sie aus der "
                "Konfiguration (Kit-BL-354):"]
                + [f"    {satz}" for satz in saetze]
                + ["  Angleichen oder die Rolle ueber die Agenten-CLI fahren "
                   "(TEAM_WEG_<ROLLE>=entfernt, fuer einen Lauf --entfernt), "
                   "dann erneut starten."]))
    return befunde


def betrag_befunde(umgebung, ab_phase):
    """Den Betrag einer Pruefrolle ueber OpenRouter nennt das Programm nicht —
    die Werkbank schreibt ihn nur in den Commit des Baus (Trailer `*-USD`).
    Der Deckel des Laufs zaehlt ihn damit nicht. Eine Warnung: Der Weg ist
    zugerufen oder eingestellt, also gewollt; sagen muss es das Kit trotzdem
    (Welle S3)."""
    fern = [r.capitalize() for r, weg in rollen_wege(umgebung, ab_phase).items()
            if weg == "openrouter"]
    if not fern:
        return []
    return [(WARNUNG, [
        f"Ueber OpenRouter laufen {', '.join(fern)} — ihren Betrag nennt das "
        f"Programm nicht (die Werkbank schreibt ihn nur in den Commit des "
        f"Baus), der Deckel dieses Laufs zaehlt ihn also nicht "
        f"(Kit-BL-354, Welle S3).",
        "  Den Verbrauch bei OpenRouter nachsehen; im Ledger steht die Zeile "
        "mit `auth` `api` und \"Betrag unbekannt\"."])]


def wege_zeile(umgebung, ab_phase, mit_bau):
    """Die Zeile "Wege beim Start: …" — der wirksame Weg je Rolle, deren Phase
    ansteht, mit seiner Herkunft (Welle S3). None im Normalfall: alle ueber
    die Agenten-CLI, alle aus der Konfiguration (BL-14)."""
    eintraege = []
    if mit_bau:
        eintraege.append(("Bau", (umgebung.get("TEAM_WEG_RALPH") or "entfernt").strip(),
                          weg_quelle(umgebung, "ralph")))
    for rolle, weg in rollen_wege(umgebung, ab_phase).items():
        eintraege.append((rolle.capitalize(), weg, weg_quelle(umgebung, rolle)))
    if not eintraege or all(w == "entfernt" and q == "Konfiguration"
                            for _, w, q in eintraege):
        return None
    if len({(w, q) for _, w, q in eintraege}) == 1:
        _, weg, quelle = eintraege[0]
        return (f"Wege beim Start: alle {weg} ({quelle}) — "
                + ", ".join(n for n, _, _ in eintraege))
    return "Wege beim Start: " + ", ".join(f"{n} {w} ({q})" for n, w, q in eintraege)


def zaun_befunde(lokale_sweeps, fokus2):
    """Der Fokus eines Sweeps ueber sein Programm (lokal oder ueber
    OpenRouter) ist der fokus-Zaun des Plans (Entscheid des Owners
    2026-12-06) — verlangt wird er statt TEAM_REDTEAM_FOCUS."""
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
    if s is None or urteil["status"] in ("gebucht", "planung"):
        return []
    if s.get("status") == "ohne zuordnung":
        return []
    wer = (f"die juengste Sitzung {s['kennung']} "
           f"({s['letzte'].astimezone():%Y-%m-%d %H:%M}, {s['usd']:.4f} USD)")
    if urteil["status"] == "andere kaskade":
        # BL-379: Diese Sitzung gehoert zu der Kaskade, unter der sie steht —
        # sie unter N nachzubuchen, buchte jene doppelt. Die Planung von N lief
        # womoeglich in einem anderen Ordner.
        return [(WARNUNG, [
            f"Kaskade {kaskade}: Die Planung steht nicht im Ledger — {wer} ist "
            f"unter Kaskade {', '.join(urteil['unter'])} gebucht und gehoert "
            f"dorthin (Kit-BL-330, Kit-BL-379).",
            f"  Der Lauf startet trotzdem. Lief die Planung in einem anderen "
            f"Ordner: dort buchen, kosten.py sitzung-messen <Transkript der "
            f"Planung> --buchen <domaene> --kaskade {kaskade} — sie zaehlt, "
            f"wenn ihr Fenster nach dem Commit des Plans endet."])]
    return [(WARNUNG, [
        f"Kaskade {kaskade}: ist NICHT gebucht — {wer}. Vermutlich die "
        f"Aushaertung (Kit-BL-330).",
        f"  Der Lauf startet trotzdem; nachholen ueber den Transkriptpfad: "
        f"kosten.py sitzung-messen {s['pfad']} --buchen <domaene> "
        f"--kaskade {kaskade}"])]


def kit_stand_befunde(ziel="."):
    """7. Keine Kit-Datei weicht von `team/.kit-stand` ab (Skizze H, Welle S6).
    Eine Abweichung ist eine Aenderung am Kit, die ans Kit gehoert; gewarnt
    wird, angehalten nicht (Entscheid des Owners vor S6: „Warnen,
    Closeout-Pflicht (Recommended)“). Ohne Liste — ein Projekt vor Kit-BL-270
    — nichts."""
    werkzeuge = os.path.dirname(os.path.abspath(__file__))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    try:
        import kit_stand
        liste = kit_stand.abweichungen(ziel)
    except Exception:  # noqa: BLE001 — eine Warnung, nie ein Absturz der Startpruefung
        return []
    if not liste:
        return []
    zeilen = [f"Kit-Stand: {len(liste)} Kit-Datei(en) weichen von team/.kit-stand "
              f"ab — eine Aenderung am Kit gehoert ans Kit (Skizze H, Welle S6):"]
    zeilen += [f"    {art:<10} {rel}" for rel, art in liste[:10]]
    if len(liste) > 10:
        zeilen.append(f"    … und {len(liste) - 10} weitere")
    zeilen += ["  Der Lauf startet trotzdem. Melden: kit-melden neu --titel \"…\", "
               "ausfuellen, pruefen, dann ablegen oder senden; der Closeout nennt sie "
               "in der Zeile „Kit-Meldungen dieser Kaskade“. Ohne Meldung ersetzt "
               "das naechste Update die Aenderung (gesichert unter backups/)."]
    return [(WARNUNG, zeilen)]


def _drucken(befunde, fokuslage, wege=None):
    for marke, zeilen in befunde:
        print(f"{marke} {zeilen[0]}")
        for zeile in zeilen[1:]:
            print(zeile)
    if wege:
        print(wege)
    if fokuslage:
        print(f"{FOKUS_ZEILE} {fokuslage}")


def _wege_nach_art(umgebung, ab_phase, mit_bau):
    """({weg: [Namen]}) der faelligen Wege — fuer die Pruefungen 3c."""
    art = {}
    if mit_bau:
        art.setdefault((umgebung.get("TEAM_WEG_RALPH") or "entfernt").strip(),
                       []).append("Bau")
    for rolle, weg in rollen_wege(umgebung, ab_phase).items():
        art.setdefault(weg, []).append(rolle.capitalize())
    return art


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
    # Welle S3: der Weg ueber OpenRouter und ein stehengebliebener Schalter.
    art = _wege_nach_art(umgebung, ab_phase, ab_phase <= 1)
    befunde += openrouter_befunde(umgebung, art.get("openrouter", []))
    befunde += schalter_befunde(umgebung, art.get("lokal", []))
    befunde += betrag_befunde(umgebung, ab_phase)
    if ab_phase <= 3:
        fokus = (umgebung.get("TEAM_REDTEAM_FOCUS") or "").strip()
        fokus2 = (umgebung.get("TEAM_REDTEAM_FOCUS_2") or "").strip()
        ohne = (umgebung.get("TEAM_REDTEAM_OHNE_FOKUS") or "").strip() == "1"
        # BL-354: Ein Sweep ueber sein Programm nimmt seinen Fokus aus dem
        # fokus-Zaun des Plans; die Variable verlangt nur noch ein Sweep
        # ueber die CLI.
        wege = rollen_wege(umgebung, ab_phase)
        sweeps = [r for r in ("harry", "marv") if r in wege]
        lokal = [r for r in sweeps if wege[r] in PROGRAMM_WEGE]
        if len(lokal) < len(sweeps):
            neu, fokuslage = fokus_befunde(fokus, fokus2, uebernommen, ohne)
            befunde += neu
        if lokal:
            befunde += zaun_befunde(lokal, fokus2)
            je_weg = {}
            for r in lokal:
                je_weg.setdefault(wege[r], []).append(r.capitalize())
            zaun = ("fokus-Zaun des Plans ("
                    + "; ".join(f"{w}: {', '.join(n)}" for w, n in je_weg.items())
                    + ", Kit-BL-354)")
            fokuslage = (zaun if len(lokal) == len(sweeps)
                         else f"{fokuslage}; {zaun}")
    if ab_phase <= 1:
        befunde += schmutz_befunde(laufzeit, ignoriert)
        befunde += buchungs_befunde()
    befunde += kit_stand_befunde()
    _drucken(befunde, fokuslage, wege_zeile(umgebung, ab_phase, ab_phase <= 1))
    return _ergebnis(befunde)


def plan(umgebung=None):
    umgebung = os.environ if umgebung is None else umgebung
    befunde = plan_befunde() + weg_befunde(umgebung)
    weg = (umgebung.get("TEAM_WEG_RALPH") or "entfernt").strip()
    if weg == "openrouter":
        befunde += openrouter_befunde(umgebung, ["Bau"])
    abbruch = [b for b in befunde if b[0] == ABBRUCH]
    if abbruch:
        abbruch[-1][1].append("  Kein Aufruf, keine Kosten.")
    if weg == "lokal":
        # Eine Warnung haelt Ralph nicht an — sie steht vor dem Bau.
        befunde += schalter_befunde(umgebung, ["Bau"])
    _drucken(befunde, None)
    return 2 if abbruch else 0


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
