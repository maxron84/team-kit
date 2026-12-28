#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug, von beiden Installern aufgerufen)
"""kit_basis.py — was die Kit-Fassung beim letzten Update war, damit das
naechste Update Neues selbst nachtragen kann (Kit-BL-311).

DIE LAGE
    Ein `--update` ersetzt die Infrastruktur und laesst die Projektdateien
    stehen: `.gitignore`, `team.config.*`, `CLAUDE.md`. Was die Kit-Fassung
    dort Neues hatte, meldete es nur, und der Mensch trug es von Hand nach —
    im Feld (`Feld F`, 2026-10-04) eine `.gitignore`-Zeile, zwei
    Konfigurationswerte und achtzig Zeilen Regeln. Der Grund war richtig:
    Eine fehlende Zeile kann eine bewusst entfernte sein, eine Regel im
    Projekt kann bewusst anders lauten. Unterscheiden liess sich das nicht,
    weil niemand wusste, was die Kit-Fassung beim letzten Mal war.

DER WEG
    Das Update merkt es sich: `team/.kit-basis/` haelt die Kit-Seite der drei
    Dateien so, wie sie beim letzten Lauf war. Damit wird die Frage
    entscheidbar:
      - NEU seit dem letzten Update — das Projekt kann es nicht bewusst
        entfernt haben: wird eingetragen.
      - Damals schon da, im Projekt jetzt weg — bewusst entfernt: nur gemeldet,
        wie bisher (BL-109, BL-200).
      - CLAUDE.md: Dreiwege-Abgleich aus Projekt, Basis und jetziger
        Kit-Fassung (`git merge-file`). Ohne Konflikt wird eingearbeitet und
        die alte Fassung gesichert. Mit Konflikt bleibt die Datei, wie sie
        ist; der Vorschlag mit Konfliktmarken liegt daneben.
    Ohne Basis — ein Projekt aus der Zeit davor — bleibt es fuer `.gitignore`
    und Konfiguration beim Melden. Fuer die CLAUDE.md wird die Basis aus der
    Geschichte des Kits geschaetzt; dann gibt es nur einen Vorschlag, nie
    einen Schreibzugriff.

    Die Basis rueckt nur vor, wenn das Projekt die Kit-Fassung aufgenommen
    hat. Bleibt ein Konflikt offen, bleibt sie stehen — das naechste Update
    bietet dieselben Regeln noch einmal an, statt sie zu vergessen.

    AUFGENOMMEN HEISST AUCH VON HAND (Kit-BL-344). Ein Konflikt endet mit
    einem Vorschlag; loest der Mensch ihn auf und uebernimmt, erkannte das
    naechste Update das nicht — die Basis blieb stehen, und jede bewusst
    anders formulierte Stelle kam als Konflikt wieder, mit ihr der Stillstand
    der ganzen Datei. Darum liegt neben jedem Vorschlag die gerenderte
    Kit-Fassung als `CLAUDE.md.ausstehend`, dazu die Pruefsumme der CLAUDE.md
    von damals. Das naechste Update macht sie zur Basis, wenn ALLE DREI
    gelten: Die CLAUDE.md ist seither geaendert; sie traegt keine
    Konfliktmarken; und der Dreiwege-Abgleich aus CLAUDE.md, alter Basis und
    ausstehender Fassung mit `--ours` ergibt die CLAUDE.md unveraendert —
    jede Aenderung des Vorschlags ist also uebernommen oder bewusst anders.
    Ohne das dritte Kriterium gaelte eine aus anderem Grund bearbeitete Datei
    als Uebernahme, und die neuen Regeln fielen danach als "bewusst entfernt"
    heraus. Gilt eins nicht, bleibt alles wie zuvor.

    EINE ZEILE, DIE DAS KIT NICHT MEHR TRAEGT (Kit-BL-367). Nachgetragen
    wurden nur neue Zeilen; eine geaenderte (`backups/` -> `/backups/`) kam
    dazu, die alte blieb und griff weiter. Steht eine Zeile der alten Basis,
    die die Kit-Fassung nicht mehr traegt, unveraendert im Kit-Block des
    Projekts (ab der Kopfzeile `T.E.A.M.-Loop-Laufzeitartefakte`), wird sie
    dort entfernt und gemeldet. Eine gleichlautende Zeile davor, im eigenen
    Teil des Projekts, bleibt.

NUTZUNG (aus den Installern, nicht von Hand)
    kit_basis.py schreiben --ziel Z --kit K [--claude DATEI]
    kit_basis.py gitignore --ziel Z --kit K
    kit_basis.py konfig    --ziel Z --kit K
    kit_basis.py claude    --ziel Z --kit K --neu DATEI --sicherung ORDNER
                           --ablage ORDNER --bahn sh|ps1
    kit_basis.py briefing  --ziel Z --kit K --neu DATEI --ablage ORDNER
                           --bahn sh|ps1

    Ausgabe je Zeile "<marke> <text>", Marke `ok`, `!` oder `-`; der Installer
    faerbt sie. `claude` endet mit 0 (nichts offen), 10 (ein Vorschlag wartet
    auf den Menschen) oder 11 (keine Basis — der Installer meldet wie bisher).
    `briefing` ebenso, fuer `.clinerules/consultant.md` (Kit-BL-389).

    `schreiben --claude DATEI` ist auch der Weg von Hand: Wer einen Vorschlag
    uebernommen hat, vermerkt damit die gerenderte Kit-Fassung sofort als
    Basis; eine ausstehende Fassung entfaellt dann.
"""
import difflib
import hashlib
import os
import re
import subprocess
import sys
import tempfile

# BL-133: Die Ausgabe ist UTF-8 — unabhaengig von der Locale des Wirts.
for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

BASIS = os.path.join("team", ".kit-basis")
KONFIGS = (("team.config.sh", "sh", os.path.join("bash", "entry", "team.config.sh")),
           ("team.config.ps1", "ps1", os.path.join("pwsh", "entry", "team.config.ps1")))
VORLAGE_CLAUDE = "bootstrap/CLAUDE.md.vorlage"
VORLAGE_BRIEFING = "bootstrap/consultant.md"
PLATZHALTER = re.compile(r"\{\{([A-Z_]+)\}\}")
OFFEN, OHNE_BASIS = 10, 11
# BL-344: die Kit-Fassung des letzten Vorschlags und die Pruefsumme der
# CLAUDE.md von damals.
AUSSTEHEND, AUSSTEHEND_STAND = "CLAUDE.md.ausstehend", "CLAUDE.md.ausstehend.stand"
# Die Marken von `git merge-file` (auch diff3). `=======` allein zaehlt nicht:
# So sieht auch eine Setext-Ueberschrift aus.
KONFLIKTMARKE = re.compile(r"^(<{7}|>{7}|\|{7})( |$)", re.M)
# BL-367: Ab dieser Kopfzeile steht der Kit-Block der .gitignore.
KIT_BLOCK = "T.E.A.M.-Loop-Laufzeitartefakte"


# --- Dateien lesen und schreiben, wie sie sind --------------------------------

def lesen(pfad):
    """(Text mit LF, BOM?, CRLF?) — geschrieben wird spaeter in derselben Art."""
    with open(pfad, "rb") as fh:
        roh = fh.read()
    bom = roh.startswith(b"\xef\xbb\xbf")
    text = roh.decode("utf-8-sig")
    return text.replace("\r\n", "\n"), bom, "\r\n" in text


def schreiben_wie(pfad, text, bom=False, crlf=False):
    if crlf:
        text = text.replace("\n", "\r\n")
    with open(pfad, "wb") as fh:
        fh.write((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))


def _basis(ziel, name):
    return os.path.join(ziel, BASIS, name)


# --- Bausteine ----------------------------------------------------------------

def fragment_zeilen(text):
    return [z for z in text.split("\n") if z.strip() and not z.lstrip().startswith("#")]


def _zuweisung(name, bahn):
    return (re.compile(rf"^{re.escape(name)}=") if bahn == "sh"
            else re.compile(rf"^\${re.escape(name)}\s*="))


def konfig_schluessel(text, bahn):
    """Die Namen, die eine Konfiguration SETZT, in ihrer Reihenfolge — dieselbe
    Lesart wie konfig_schluessel/Konfig-Schluessel in den Installern."""
    muster = (r"^(TEAM_[A-Z0-9_]+)=" if bahn == "sh"
              else r"^\$(TEAM_[A-Z0-9_]+)\s*=")
    namen = []
    for m in re.finditer(muster, text, flags=re.M):
        if m.group(1) not in namen:
            namen.append(m.group(1))
    return namen


def _nachlauf(name, bahn):
    return (re.compile(rf"^export {re.escape(name)}\b") if bahn == "sh"
            else re.compile(rf"^\$env:{re.escape(name)}\s*="))


def vorlagen_block(text, name, bahn):
    """Kommentar darueber, die Zuweisung, ein `export`/`$env:` dazu — oder None,
    wenn der Wert Projekt- oder Maschinensache ist (Platzhalter)."""
    zeilen = text.split("\n")
    zuweisung, nachlauf = _zuweisung(name, bahn), _nachlauf(name, bahn)
    for i, z in enumerate(zeilen):
        if zuweisung.match(z):
            break
    else:
        return None
    if "{{" in zeilen[i]:
        return None
    j = i
    while j > 0 and zeilen[j - 1].startswith("#"):
        j -= 1
    block = zeilen[j:i + 1]
    block += [z for z in zeilen if nachlauf.match(z) and "{{" not in z]
    return block


# --- schreiben ------------------------------------------------------------------

def basis_schreiben(ziel, kit, claude=None):
    """Die Kit-Seite fuer das naechste Update ablegen: Fragment und
    Schluessel immer, die CLAUDE.md nur, wenn sie uebergeben wird."""
    os.makedirs(os.path.join(ziel, BASIS), exist_ok=True)
    fragment = os.path.join(kit, "bootstrap", "gitignore.fragment")
    if os.path.isfile(fragment):
        schreiben_wie(_basis(ziel, "gitignore.fragment"), lesen(fragment)[0])
    zeilen = []
    for _datei, bahn, vorlage in KONFIGS:
        pfad = os.path.join(kit, vorlage)
        if os.path.isfile(pfad):
            zeilen += [f"{bahn} {n}" for n in konfig_schluessel(lesen(pfad)[0], bahn)]
    schreiben_wie(_basis(ziel, "konfig-schluessel"), "\n".join(zeilen) + "\n")
    if claude:
        schreiben_wie(_basis(ziel, "CLAUDE.md"), lesen(claude)[0])
        _ausstehend_weg(ziel)
    return 0


# --- .gitignore -----------------------------------------------------------------

def _ausgemustert(text, alt, jetzt):
    """(Text, entfernte Zeilen) — Zeilen der alten Basis, die die Kit-Fassung
    nicht mehr traegt, aus dem Kit-Block des Projekts, wenn sie dort
    unveraendert stehen (BL-367). Der eigene Teil davor bleibt."""
    weg = {z.strip() for z in alt} - {z.strip() for z in jetzt}
    zeilen = text.split("\n")
    kopf = next((i for i, z in enumerate(zeilen) if KIT_BLOCK in z), None)
    if not weg or kopf is None:
        return text, []
    behalten, entfernt = zeilen[:kopf + 1], []
    for z in zeilen[kopf + 1:]:
        if z.strip() in weg and z == z.strip():
            entfernt.append(z)
        else:
            behalten.append(z)
    return "\n".join(behalten), entfernt


def gitignore(ziel, kit):
    basis = _basis(ziel, "gitignore.fragment")
    datei = os.path.join(ziel, ".gitignore")
    fragment = os.path.join(kit, "bootstrap", "gitignore.fragment")
    if not (os.path.isfile(basis) and os.path.isfile(datei) and os.path.isfile(fragment)):
        return 0
    jetzt = lesen(fragment)[0]
    alt_zeilen = fragment_zeilen(lesen(basis)[0])
    alt = set(alt_zeilen)
    text, bom, crlf = lesen(datei)
    text, entfernt = _ausgemustert(text, alt_zeilen, fragment_zeilen(jetzt))
    if entfernt:
        schreiben_wie(datei, text, bom, crlf)
        print(f"ok .gitignore: {len(entfernt)} Zeile(n), die die Kit-Fassung nicht "
              f"mehr traegt, aus dem Kit-Block entfernt (Kit-BL-367):")
        for z in entfernt:
            print(f"-       {z}")
    da = {z.strip() for z in text.split("\n")}
    neu = [z for z in fragment_zeilen(jetzt) if z.strip() not in da and z not in alt]
    if not neu:
        return 0
    zeilen = jetzt.split("\n")
    anhang = []
    for z in neu:
        i = zeilen.index(z)
        j = i
        while j > 0 and zeilen[j - 1].lstrip().startswith("#"):
            j -= 1
        anhang += zeilen[j:i + 1]
    if text and not text.endswith("\n"):
        text += "\n"
    schreiben_wie(datei, text + "\n".join(anhang) + "\n", bom, crlf)
    print(f"ok .gitignore: {len(neu)} neue Zeile(n) der Kit-Fassung eingetragen (Kit-BL-311):")
    for z in neu:
        print(f"-       {z}")
    return 0


# --- Konfiguration --------------------------------------------------------------

def _basis_schluessel(ziel):
    pfad = _basis(ziel, "konfig-schluessel")
    if not os.path.isfile(pfad):
        return None
    schluessel = {}
    for z in lesen(pfad)[0].split("\n"):
        teile = z.split()
        if len(teile) == 2:
            schluessel.setdefault(teile[0], set()).add(teile[1])
    return schluessel


def _einfuegen(text, block, name, reihenfolge, bahn):
    """Hinter den Wert, der in der Vorlage davor steht — sonst ans Ende."""
    zeilen = text.split("\n")
    stelle = None
    for vorher in reversed(reihenfolge[:reihenfolge.index(name)]):
        zuweisung, nachlauf = _zuweisung(vorher, bahn), _nachlauf(vorher, bahn)
        treffer = [i for i, z in enumerate(zeilen) if zuweisung.match(z)]
        if treffer:
            stelle = treffer[-1] + 1
            while stelle < len(zeilen) and nachlauf.match(zeilen[stelle]):
                stelle += 1
            break
    if stelle is None:
        while zeilen and zeilen[-1] == "":
            zeilen.pop()
        return "\n".join(zeilen + [""] + block) + "\n"
    return "\n".join(zeilen[:stelle] + [""] + block + zeilen[stelle:])


def konfig(ziel, kit):
    alt = _basis_schluessel(ziel)
    if alt is None:
        return 0
    for datei, bahn, vorlage in KONFIGS:
        pfad, vpfad = os.path.join(ziel, datei), os.path.join(kit, vorlage)
        if not (os.path.isfile(pfad) and os.path.isfile(vpfad)):
            continue
        vtext = lesen(vpfad)[0]
        text, bom, crlf = lesen(pfad)
        soll = konfig_schluessel(vtext, bahn)
        ist = set(konfig_schluessel(text, bahn))
        eingetragen = []
        for name in soll:
            if name in ist or name in alt.get(bahn, set()):
                continue
            block = vorlagen_block(vtext, name, bahn)
            if block is None:
                continue        # Projekt- oder Maschinensache: BL-200 meldet ihn
            text = _einfuegen(text, block, name, soll, bahn)
            eingetragen.append(name)
        if eingetragen:
            schreiben_wie(pfad, text, bom, crlf)
            print(f"ok {datei}: {len(eingetragen)} neue(r) Wert(e) der Kit-Fassung "
                  f"eingetragen, mit dem Vorgabewert der Vorlage (Kit-BL-311):")
            print(f"-       {', '.join(eingetragen)}")
    return 0


# --- CLAUDE.md ------------------------------------------------------------------

def _zaehlen(a, b):
    plus = minus = 0
    for z in difflib.unified_diff(a.split("\n"), b.split("\n"), lineterm="", n=0):
        if z.startswith("+") and not z.startswith("+++"):
            plus += 1
        elif z.startswith("-") and not z.startswith("---"):
            minus += 1
    return plus, minus


def dreiwege(projekt, basis, kit_jetzt, ours=False):
    """(Ergebnis, Zahl der Konflikte) — `git merge-file`, so wie git selbst
    zusammenfuehrt. Konfliktstellen tragen die ueblichen Marken; mit
    `ours=True` gewinnt dort das Projekt, und es bleibt keine stehen."""
    with tempfile.TemporaryDirectory() as tmp:
        pfade = []
        for name, text in (("projekt", projekt), ("basis", basis), ("kit", kit_jetzt)):
            p = os.path.join(tmp, name)
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            pfade.append(p)
        r = subprocess.run(
            ["git", "merge-file", "-p", *(["--ours"] if ours else []),
             "-L", "Projekt", "-L", "Kit-Fassung beim letzten Update",
             "-L", "Kit-Fassung jetzt", *pfade], capture_output=True)
    if r.returncode < 0 or r.returncode > 127:
        raise RuntimeError(r.stderr.decode("utf-8", "replace"))
    return r.stdout.decode("utf-8"), r.returncode


# --- die ausstehende Fassung (BL-344) -------------------------------------------

def _pruefsumme(text):
    """Ueber den Text mit LF: Ein Editor, der CRLF schreibt, aendert nichts."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _ausstehend_weg(ziel):
    for name in (AUSSTEHEND, AUSSTEHEND_STAND):
        try:
            os.remove(_basis(ziel, name))
        except OSError:
            pass


def _ausstehend_merken(ziel, kit_jetzt, projekt):
    os.makedirs(os.path.join(ziel, BASIS), exist_ok=True)
    schreiben_wie(_basis(ziel, AUSSTEHEND), kit_jetzt)
    schreiben_wie(_basis(ziel, AUSSTEHEND_STAND), _pruefsumme(projekt) + "\n")


def ausstehend_aufgenommen(ziel, projekt, basis):
    """Die Kit-Fassung des letzten Vorschlags, wenn das Projekt sie
    aufgenommen hat — sonst None. Die drei Kriterien stehen im Kopf."""
    pfad, stand = _basis(ziel, AUSSTEHEND), _basis(ziel, AUSSTEHEND_STAND)
    if not (os.path.isfile(pfad) and os.path.isfile(stand)):
        return None
    if lesen(stand)[0].strip() == _pruefsumme(projekt):
        return None                     # (1) seit dem Vorschlag unveraendert
    if KONFLIKTMARKE.search(projekt):
        return None                     # (2) Konfliktmarken stehen noch darin
    ausstehend = lesen(pfad)[0]
    if dreiwege(projekt, basis, ausstehend, ours=True)[0] != projekt:
        return None                     # (3) eine Aenderung des Vorschlags fehlt
    return ausstehend


def _werte(vorlage, gerendert):
    """Platzhalter -> Wert, gelesen an ausgerichteten Zeilenpaaren der
    jetzigen Vorlage und ihrer gerenderten Fassung."""
    v, g = vorlage.split("\n"), gerendert.split("\n")
    werte = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
            None, v, g, autojunk=False).get_opcodes():
        if tag != "replace":
            continue
        for zv in v[i1:i2]:
            teile = PLATZHALTER.split(zv)
            if len(teile) == 1:
                continue
            regex = "^" + "".join(re.escape(t) if k % 2 == 0 else "(.*?)"
                                  for k, t in enumerate(teile)) + "$"
            for zg in g[j1:j2]:
                m = re.match(regex, zg)
                if m:
                    for name, wert in zip(teile[1::2], m.groups()):
                        werte.setdefault(name, wert)
                    break
    return werte


def basis_schaetzen(kit, kit_jetzt, projekt, vorlage_rel=VORLAGE_CLAUDE):
    """(Basis, Commit, Datum) — die historische Kit-Fassung, die dem Projekt am
    naechsten liegt, mit den Werten des Projekts gerendert. None, wenn das
    Kit kein Git-Klon ist. vorlage_rel: die Vorlage im Kit, Vorgabe die der
    CLAUDE.md (das Briefing des Beraters, Kit-BL-389)."""
    def git(*args):
        return subprocess.run(["git", "-C", kit, *args], capture_output=True,
                              text=True, encoding="utf-8", errors="replace")
    vorlage = os.path.join(kit, *vorlage_rel.split("/"))
    if git("rev-parse", "--is-inside-work-tree").returncode != 0 \
            or not os.path.isfile(vorlage):
        return None
    werte = _werte(lesen(vorlage)[0], kit_jetzt)
    beste = None
    log = git("log", "--follow", "--format=@%h %ad", "--date=short",
              "--name-only", "--", vorlage_rel).stdout.split("\n")
    kopf = None
    for z in log:
        if z.startswith("@"):
            kopf = z[1:].split(" ", 1)
            continue
        if not z.strip() or not kopf:
            continue
        alt = git("show", f"{kopf[0]}:{z.strip()}")
        if alt.returncode != 0:
            continue
        text = alt.stdout.replace("\r\n", "\n")
        for name, wert in werte.items():
            text = text.replace("{{" + name + "}}", wert)
        abstand = sum(_zaehlen(text, projekt))
        if beste is None or abstand < beste[0]:
            beste = (abstand, text, kopf[0], kopf[1])
    return None if beste is None else beste[1:]


def claude(ziel, kit, neu, sicherung, ablage, bahn):
    pfad = os.path.join(ziel, "CLAUDE.md")
    if not (os.path.isfile(pfad) and os.path.isfile(neu)):
        return OHNE_BASIS
    projekt, bom, crlf = lesen(pfad)
    kit_jetzt = lesen(neu)[0]
    basis_pfad = _basis(ziel, "CLAUDE.md")
    geschaetzt = None

    def basis_setzen(text):
        os.makedirs(os.path.dirname(basis_pfad), exist_ok=True)
        schreiben_wie(basis_pfad, text)
        _ausstehend_weg(ziel)

    if os.path.isfile(basis_pfad):
        basis = lesen(basis_pfad)[0]
        aufgenommen = ausstehend_aufgenommen(ziel, projekt, basis)
        if aufgenommen is not None:
            basis = aufgenommen
            basis_setzen(basis)
            print("ok CLAUDE.md: Den Vorschlag des letzten Updates hast du "
                  "aufgenommen — seine Kit-Fassung ist jetzt die Basis, deine "
                  "Entscheidungen von damals kommen nicht wieder (Kit-BL-344).")
    else:
        schaetzung = basis_schaetzen(kit, kit_jetzt, projekt)
        if schaetzung is None:
            return OHNE_BASIS
        basis, commit, datum = schaetzung
        geschaetzt = (commit, datum)

    if kit_jetzt == basis:
        print("ok CLAUDE.md: seit dem letzten Update keine neue Regel in der "
              "Kit-Fassung — was abweicht, ist deine Anpassung (Kit-BL-311).")
        basis_setzen(kit_jetzt)
        return 0
    ergebnis, konflikte = dreiwege(projekt, basis, kit_jetzt)
    if not konflikte and ergebnis == projekt:
        print("ok CLAUDE.md: die neuen Regeln der Kit-Fassung stehen schon darin "
              "(Kit-BL-311).")
        basis_setzen(kit_jetzt)
        return 0
    if not konflikte and not geschaetzt:
        os.makedirs(sicherung, exist_ok=True)
        with open(pfad, "rb") as fh, \
                open(os.path.join(sicherung, "CLAUDE.md"), "wb") as aus:
            aus.write(fh.read())
        schreiben_wie(pfad, ergebnis, bom, crlf)
        basis_setzen(kit_jetzt)
        plus, minus = _zaehlen(projekt, ergebnis)
        rel = os.path.relpath(os.path.join(sicherung, "CLAUDE.md"), ziel)
        print(f"ok CLAUDE.md: die Regeln der jetzigen Kit-Fassung eingearbeitet "
              f"(+{plus}/-{minus} Zeilen), deine Anpassungen bleiben (Kit-BL-311).")
        print(f"-     Die alte Fassung liegt unter {rel.replace(os.sep, '/')}; "
              f"ansehen mit:  git diff -- CLAUDE.md")
        return 0

    os.makedirs(ablage, exist_ok=True)
    vorschlag = os.path.join(ablage, "CLAUDE.md.vorschlag")
    schreiben_wie(vorschlag, ergebnis, bom, crlf)
    # Die genannten Pfade in der Schreibweise der Bahn: Eine Git-Bash unter
    # Windows reicht `C:/…` herein, und ein angehaengtes `\` ergaebe einen
    # gemischten Pfad, den `cp` nicht zuverlaessig versteht.
    if bahn == "sh":
        vorschlag, pfad = vorschlag.replace("\\", "/"), pfad.replace("\\", "/")
    if geschaetzt:
        basis_setzen(basis)
        print(f"! CLAUDE.md: noch ohne Basis (erstes Update mit Kit-BL-311) — sie "
              f"stammt vermutlich aus der Kit-Fassung vom {geschaetzt[1]} "
              f"({geschaetzt[0]}). Uebernommen wird deshalb nichts, es gibt "
              f"einen Vorschlag.")
    else:
        print(f"! CLAUDE.md: {konflikte} Stelle(n) haben Kit-Fassung und Projekt "
              f"beide geaendert — uebernommen wird nichts (Kit-BL-311).")
    zusatz = f", {konflikte} Stelle(n) mit Konfliktmarken" if konflikte else ""
    print(f"-     Vorschlag mit den Regeln der jetzigen Kit-Fassung{zusatz}:")
    print(f"-       {vorschlag}")
    befehl = (f"Copy-Item -LiteralPath '{vorschlag}' -Destination '{pfad}'"
              if bahn == "ps1" else f"cp \"{vorschlag}\" \"{pfad}\"")
    print(f"-     Ansehen{', Konflikte aufloesen' if konflikte else ''}, "
          f"dann uebernehmen:  {befehl}")
    # BL-344: Die Fassung merken, damit das naechste Update die Uebernahme
    # selbst erkennt — und den Weg von Hand nennen, der sofort gilt.
    _ausstehend_merken(ziel, kit_jetzt, projekt)
    if bahn == "ps1":
        q = lambda p: f"'{os.path.abspath(p)}'"  # noqa: E731
    else:
        q = lambda p: '"' + os.path.abspath(p).replace("\\", "/") + '"'  # noqa: E731
    hand = (f"{'& ' if bahn == 'ps1' else ''}{q(sys.executable)} {q(__file__)} "
            f"schreiben --ziel {q(ziel)} --kit {q(kit)} --claude {q(neu)}")
    print("-     Nach der Uebernahme rueckt das naechste Update die Basis selbst "
          "vor (Kit-BL-344); sofort geht es von Hand:")
    print(f"-       {hand}")
    return OFFEN


# --- Das Briefing des Beraters (Kit-BL-389) ------------------------------------
# install --lokal legt .clinerules/consultant.md nur an, wenn es fehlt; danach
# gehoert es dem Projekt. Ein geaendertes Briefing des Kits erreichte darum nie
# ein Projekt: Die Regel „eine Verantwortung je Kaskade" (Kit-BL-388) kam nach
# dem ersten Gespraech in `Feld J` (2026-12-08) ins Kit, `Feld J` behielt die
# alte Fassung. Gleicht das Briefing einer frueheren Fassung des Kits, mit den
# Werten des Projekts gefuellt, hat das Projekt es nie angepasst: Das Update
# hebt es auf die jetzige. Sonst bleibt es, und neben ihm liegt ein Vorschlag
# aus dem Dreiwege-Abgleich (Projekt, naechste fruehere Fassung, jetzige).

def nur_ergaenzt(projekt, basis):
    """Was das Projekt seiner Kit-Fassung NUR hinzugefuegt hat, sonst None (Kit-BL-710): Schreibt das Kit den Text neu,
    findet der Dreiwege-Abgleich die Stelle einer eigenen Regel nicht wieder, und der Mensch bekaeme Konfliktmarken
    ueber den ganzen Text. Eine reine Ergaenzung braucht ihre Stelle nicht: Sie kommt ans Ende."""
    alt, jetzt = basis.splitlines(keepends=True), projekt.splitlines(keepends=True)
    eigen = []
    for art, _, _, von, bis in difflib.SequenceMatcher(None, alt, jetzt, autojunk=False).get_opcodes():
        if art == "insert":
            eigen.append("".join(jetzt[von:bis]).strip("\n"))
        elif art != "equal":
            return None
    return "\n\n".join(teil for teil in eigen if teil.strip()) or None


def briefing(ziel, kit, neu, ablage, bahn):
    pfad = os.path.join(ziel, ".clinerules", "consultant.md")
    if not (os.path.isfile(pfad) and os.path.isfile(neu)):
        return OHNE_BASIS
    projekt, bom, crlf = lesen(pfad)
    kit_jetzt = lesen(neu)[0]
    if projekt == kit_jetzt:
        print("ok .clinerules/consultant.md: das Briefing des Beraters ist die "
              "jetzige Fassung des Kits.")
        return 0
    schaetzung = basis_schaetzen(kit, kit_jetzt, projekt, VORLAGE_BRIEFING)
    if schaetzung is not None and schaetzung[0] == projekt:
        schreiben_wie(pfad, kit_jetzt, bom, crlf)
        print(f"ok .clinerules/consultant.md: seit der Fassung vom {schaetzung[2]} "
              f"({schaetzung[1]}) unveraendert — auf die jetzige Fassung gehoben "
              f"(Kit-BL-389).")
        return 0
    if schaetzung is None:
        vorschlag_text, konflikte = kit_jetzt, 0
        was = "Die jetzige Fassung des Kits (ohne seine Geschichte kein Abgleich)"
    else:
        vorschlag_text, konflikte = dreiwege(projekt, schaetzung[0], kit_jetzt)
        eigen = nur_ergaenzt(projekt, schaetzung[0]) if konflikte else None
        if eigen:
            vorschlag_text, konflikte = f"{kit_jetzt.rstrip()}\n\n{eigen}\n", 0
        if not konflikte and vorschlag_text == projekt:
            print("ok .clinerules/consultant.md liegt schon — unangetastet "
                  "(Projektdatei); die jetzige Fassung des Kits steckt schon darin.")
            return 0
        was = "Vorschlag mit der jetzigen Fassung und deinen Anpassungen"
    os.makedirs(ablage, exist_ok=True)
    vorschlag = os.path.join(ablage, "consultant.md.vorschlag")
    schreiben_wie(vorschlag, vorschlag_text, bom, crlf)
    if bahn == "sh":
        vorschlag, pfad = vorschlag.replace("\\", "/"), pfad.replace("\\", "/")
    print("! .clinerules/consultant.md liegt schon — unangetastet (Projektdatei); "
          "das Kit hat eine neuere Fassung (Kit-BL-389).")
    zusatz = f", {konflikte} Stelle(n) mit Konfliktmarken" if konflikte else ""
    print(f"-     {was}{zusatz}:")
    print(f"-       {vorschlag}")
    befehl = (f"Copy-Item -LiteralPath '{vorschlag}' -Destination '{pfad}'"
              if bahn == "ps1" else f"cp \"{vorschlag}\" \"{pfad}\"")
    print(f"-     Ansehen{', Konflikte aufloesen' if konflikte else ''}, "
          f"dann uebernehmen:  {befehl}")
    return OFFEN


# --- Aufruf ---------------------------------------------------------------------

def _argumente(argv, erlaubt):
    werte = {}
    i = 0
    while i < len(argv):
        name = argv[i][2:] if argv[i].startswith("--") else None
        if name not in erlaubt or i + 1 >= len(argv):
            raise ValueError(f"unbekanntes oder unvollstaendiges Argument: {argv[i]}")
        werte[name] = argv[i + 1]
        i += 2
    return werte


# BL-329: die drei Schreibweisen der Hilfe wie bei kosten.py und den
# Entrypoints (BL-223) — an jeder Stelle, als exakter Token. Dann der
# Dateikopf, Exit 0, und sonst nichts: Hinter einem schreibenden Verb
# wird nichts geschrieben.
HILFE_SCHALTER = ("--hilfe", "--help", "-h")


def main(argv):
    if not argv or any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    verb, rest = argv[0], argv[1:]
    try:
        if verb == "schreiben":
            a = _argumente(rest, {"ziel", "kit", "claude"})
            return basis_schreiben(a["ziel"], a["kit"], a.get("claude"))
        if verb == "gitignore":
            a = _argumente(rest, {"ziel", "kit"})
            return gitignore(a["ziel"], a["kit"])
        if verb == "konfig":
            a = _argumente(rest, {"ziel", "kit"})
            return konfig(a["ziel"], a["kit"])
        if verb == "claude":
            a = _argumente(rest, {"ziel", "kit", "neu", "sicherung", "ablage", "bahn"})
            return claude(a["ziel"], a["kit"], a["neu"], a["sicherung"],
                          a["ablage"], a.get("bahn", "sh"))
        if verb == "briefing":
            a = _argumente(rest, {"ziel", "kit", "neu", "ablage", "bahn"})
            return briefing(a["ziel"], a["kit"], a["neu"], a["ablage"],
                            a.get("bahn", "sh"))
    except (KeyError, ValueError) as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 2
    print(f"Fehler: unbekanntes Verb '{verb}'", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
