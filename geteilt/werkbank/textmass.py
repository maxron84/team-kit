import os
import re
import subprocess
import sys
from pathlib import Path

import bauauftrag
import kitpfade
import bausteine
GRENZE_DATEI = 8192  # ein Viertel des 32K-Fensters (K14); fest, seit das Fenster wächst (K19)
GRENZE_KURZ = GRENZE_DATEI // 2
SATZ_WOERTER = 20

_LIST_RE = re.compile(r'^([-*+]|\d+[.)])\s+(.*)')
_TABLE_SEP_RE = re.compile(r'^[\s|:-]+$')
_WORT_RE = re.compile(r'\w+')
_SATZ_RE = re.compile(r'[.!?](?=\s|$)')


def einheiten(text):
    text = text.replace('\r\n', '\n')
    zeilen = text.split('\n')
    info = bauauftrag._zeilen_mit_zaun(zeilen)
    einheit = ""
    ergebnis = []

    for zeile, zustand, oeffnet in info:
        s = zeile.strip()
        if s.startswith('>'):
            s = s[1:].strip()

        if zustand is not None or s == '' or s.startswith('#') or _TABLE_SEP_RE.match(s):
            if einheit:
                e = ' '.join(einheit.split())
                if e:
                    ergebnis.append(e)
                einheit = ""
        else:
            m = _LIST_RE.match(s)
            if m:
                if einheit:
                    e = ' '.join(einheit.split())
                    if e:
                        ergebnis.append(e)
                    einheit = ""
                einheit = m.group(2)
            elif s.startswith('|'):
                if einheit:
                    e = ' '.join(einheit.split())
                    if e:
                        ergebnis.append(e)
                    einheit = ""
                einheit = s.replace('|', ' ')
            else:
                if einheit:
                    einheit += ' ' + s
                else:
                    einheit = s

    if einheit:
        e = ' '.join(einheit.split())
        if e:
            ergebnis.append(e)

    return ergebnis


def mass(text):
    tokens = bauauftrag.schaetze(text)
    einheiten_liste = einheiten(text)

    woerter = 0
    for e in einheiten_liste:
        woerter += len(_WORT_RE.findall(e))

    saetze = 0
    for e in einheiten_liste:
        saetze += len(_SATZ_RE.findall(e))
        if not e.endswith(('.', '!', '?')):
            saetze += 1

    woerter_je_satz = round(woerter / saetze, 1) if saetze else 0.0

    return {"token": tokens, "woerter": woerter, "saetze": saetze, "woerter_je_satz": woerter_je_satz}


def _plaene():
    """Der Plan-Ordner aus TEAM_PLAN_ORDNER (Welle S5c; in `Feld H` fest plans/), fuer ein Muster."""
    return re.escape(kitpfade.planordner())


def kaskade(pfad):
    pfad = pfad.replace('\\', '/')
    m = re.match(rf"{_plaene()}/(?:team-|ralph-)?kaskade-(\d+)-", pfad)
    if m:
        return int(m.group(1))
    return None


def juengste(pfade):
    max_n = 0
    for pfad in pfade:
        pfad = pfad.replace('\\', '/')
        m = re.fullmatch(rf"{_plaene()}/kaskade-(\d+)-abschluss\.md", pfad)
        if m:
            max_n = max(max_n, int(m.group(1)))
    return max_n


def art(pfad, archiv_bis=0):
    pfad = pfad.replace('\\', '/')
    name = pfad.rsplit('/', 1)[-1]
    if name.endswith('-archiv.md'):
        return "archiv"
    if pfad.startswith('pruefstand/material/') or pfad.startswith('pruefstand/ergebnisse/'):
        return "archiv"
    k = kaskade(pfad)
    if k is not None and k < archiv_bis:
        return "archiv"
    if pfad == 'CLAUDE.md' or pfad == 'TEAM.md' or pfad.startswith('team/'):
        return "kit"
    plaene = kitpfade.planordner() + '/'
    if pfad.startswith('notizen/') or pfad.startswith(plaene + 'kit-meldungen/'):
        return "kurz"
    if pfad.startswith(plaene) and re.fullmatch(r'kaskade-\d+-abschluss.*\.md', name):
        return "kurz"
    return "wissen"


def grenze(art):
    if art == "archiv":
        return None
    if art == "kurz":
        return GRENZE_KURZ
    return GRENZE_DATEI


def hinweise(pfad, m, archiv_bis=0):
    a = art(pfad, archiv_bis)
    g = grenze(a)
    result = []
    if g is not None and m["token"] > g:
        result.append(f"{pfad}: {m['token']} Token, höchstens {g}")
    if a != "archiv" and m["woerter_je_satz"] > SATZ_WOERTER:
        result.append(f"{pfad}: {m['woerter_je_satz']} Wörter je Satz, höchstens {SATZ_WOERTER}")
    if a == "kit":
        result = [r + " (gehört dem Kit: nur per Meldung)" for r in result]
    return result


class TextmassFalsch(Exception):
    pass


def dateien(wurzel):
    out = bausteine.git(wurzel, "ls-files", "-z", "--", "*.md")
    alt = kitpfade.altes_projekt(wurzel)  # Welle S120 (Kit-BL-763): Dessen Texte misst es nicht
    pfade = [p for p in out.split("\0") if p and not (alt and kitpfade.unter(p, kitpfade.LEGACY))]
    return sorted(pfade)


def bericht(wurzel, pfade=None, uebersprungen=None):
    # Ohne genannte Dateien (Übersicht) wird eine fehlende oder nicht lesbare Datei übersprungen
    # und in `uebersprungen` vermerkt (HM-79); genannte Dateien bleiben ein Fehler.
    uebersicht = pfade is None
    if uebersicht:
        pfade = dateien(wurzel)

    wurzel_resolved = Path(wurzel).resolve()
    ergebnis = []
    archiv_bis = juengste(dateien(wurzel))

    for pfad in pfade:
        pfad = pfad.replace("\\", "/")
        if pfad.startswith("./"):
            pfad = pfad[2:]

        voll = (Path(wurzel) / pfad).resolve()
        try:
            voll.relative_to(wurzel_resolved)
        except ValueError:
            raise TextmassFalsch(f"Pfad außerhalb des Repos: {pfad}")
        # Art und Grenze hängen an der Repo-relativen Schreibweise (HM-80): `..`, absolute
        # Pfade und Groß-/Kleinschreibung werden hier vereinheitlicht.
        pfad = voll.relative_to(wurzel_resolved).as_posix()

        if not voll.is_file():
            if uebersicht and uebersprungen is not None:
                uebersprungen.append(f"{pfad}: übersprungen, Datei fehlt")
                continue
            raise TextmassFalsch(f"Datei fehlt: {pfad}")

        try:
            text = voll.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            if uebersicht and uebersprungen is not None:
                uebersprungen.append(f"{pfad}: übersprungen, kein UTF-8")
                continue
            raise
        a = art(pfad, archiv_bis)
        g = grenze(a)
        m = mass(text)
        ergebnis.append({
            "pfad": pfad,
            "art": a,
            "token": m["token"],
            "grenze": g,
            "woerter_je_satz": m["woerter_je_satz"],
            "hinweise": hinweise(pfad, m, archiv_bis),
        })

    return ergebnis


def wachstum(wurzel, seit):
    try:
        bausteine.git(wurzel, "rev-parse", "--verify", "--quiet", f"{seit}^{{commit}}")
    except bausteine.BausteinFehler:
        raise TextmassFalsch(f"Stand unbekannt: {seit}")

    out = bausteine.git(wurzel, "diff", "-z", "--name-only", "--no-renames", seit, "HEAD", "--", "*.md")
    pfade = [p for p in out.split("\0") if p]

    ergebnis = []
    for pfad in pfade:
        pfad_norm = pfad.replace("\\", "/")
        if pfad_norm.startswith("./"):
            pfad_norm = pfad_norm[2:]

        try:
            vorher_text = bausteine.git(wurzel, "show", f"{seit}:{pfad}")
            vorher = bauauftrag.schaetze(vorher_text)
        except bausteine.BausteinFehler:
            vorher = 0

        try:
            nachher_text = bausteine.git(wurzel, "show", f"HEAD:{pfad}")
            nachher = bauauftrag.schaetze(nachher_text)
        except bausteine.BausteinFehler:
            nachher = 0

        ergebnis.append({
            "pfad": pfad_norm,
            "vorher": vorher,
            "nachher": nachher,
            "zuwachs": nachher - vorher,
        })

    ergebnis.sort(key=lambda x: (-x["zuwachs"], x["pfad"]))
    return ergebnis


def verb(pfade=(), seit=None):
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if r.returncode != 0:
            raise TextmassFalsch("Wurzel nicht gefunden")
        wurzel = r.stdout.strip()

        uebersprungen = []
        zeilen = bericht(wurzel, list(pfade) or None, uebersprungen)
        wachstums_zeilen = wachstum(wurzel, seit) if seit else None

        ausgabe = []
        ausgabe.append("| Datei | Art | Token | Grenze | Wörter je Satz |")
        ausgabe.append("|---|---|---:|---:|---:|")
        for z in zeilen:
            g = z["grenze"]
            g_str = str(g) if g is not None else "-"
            ausgabe.append(f"| {z['pfad']} | {z['art']} | {z['token']} | {g_str} | {z['woerter_je_satz']} |")

        if seit:
            ausgabe.append("")
            ausgabe.append(f"Wachstum seit {seit}:")
            ausgabe.append("| Datei | vorher | nachher | Zuwachs |")
            ausgabe.append("|---|---:|---:|---:|")
            summe = 0
            for w in wachstums_zeilen:
                ausgabe.append(f"| {w['pfad']} | {w['vorher']} | {w['nachher']} | {w['zuwachs']:+d} |")
                summe += w["zuwachs"]
            ausgabe.append(f"Summe: {summe:+d} Token")

        hinweis_zeilen = []
        for z in zeilen:
            for h in z["hinweise"]:
                hinweis_zeilen.append(h)

        hinweis_zeilen.extend(uebersprungen)

        for h in hinweis_zeilen:
            ausgabe.append(f"Hinweis: {h}")

        if hinweis_zeilen:
            ausgabe.append(f"Textmaß: {len(hinweis_zeilen)} Hinweis(e), kürzen oder archivieren, nie still")
            exit_code = 7
        else:
            ausgabe.append("Textmaß: in Grenzen")
            exit_code = 0

        sys.stdout.write("\n".join(ausgabe) + "\n")
        return exit_code

    except TextmassFalsch as e:
        sys.stderr.write(f"werkbank: textmass: {e}\n")
        return 3
    except ValueError as e:
        sys.stderr.write(f"werkbank: textmass: Eingabe nicht lesbar: {e}\n")
        return 3
    except (bausteine.BausteinFehler, OSError) as e:
        sys.stderr.write(f"werkbank: textmass: {e}\n")
        return 1
    except KeyboardInterrupt:
        sys.stderr.write("werkbank: textmass: abgebrochen (Strg+C)\n")
        return 130
