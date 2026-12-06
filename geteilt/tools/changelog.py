#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug, von beiden Bahnen gerufen)
"""changelog.py — prueft, ob die CHANGELOG-Eintraege eines Laufs im
[Unreleased]-Block stehen (Kit-BL-369).

DIE LAGE
    Nach einem Versionsschnitt steht unter `## [Unreleased]` ein leerer Block,
    darunter `## [0.1.0]` mit `### Fixes` und `### Added`. Eine Rolle, die
    „unter `### Fixes`" eintragen soll, findet die Ueberschrift nur unter der
    Version — und traegt dort ein. Im Feld landeten so drei von fuenf Fixen
    und sechs von sieben Stufen unter der alten Version: Sie fehlten in den
    naechsten Versionsnotizen, und keine Erfolgspruefung las den CHANGELOG.

WAS GEPRUEFT WIRD (die Commits REV..HEAD, im committeten Stand)
    1. Jede hinzugefuegte, nicht leere Zeile UNTER der ersten
       Versionsueberschrift (`## [<Ziffer>`, dieselbe Regel wie
       kit-readme-pruefen.py) — mit Zeilennummer und Ueberschrift.
    2. Mit --fund HM-N: Steht die Fundnummer im [Unreleased]-Block? (Frank)
    3. Mit --verlangt: Hat der Lauf ueberhaupt etwas in den Block
       geschrieben? (Ralph: je Stufe ein Eintrag, Entscheid zu BL-369)

    Ein Hinweis, kein Urteil: Die Rollen melden den Befund, ihr Exit aendert
    sich nicht, nichts wird zurueckgerollt (Entscheid des Owners zu BL-369).

WAS EINGETRAGEN WIRD (die Funktion `eintragen`, Kit-BL-352)
    Eine Programm-Stufe baut ein Programm, das den Block nicht kennt; ihren
    Eintrag schreibt der Loop (Entscheid des Owners, 2026-12-06), ueber
    `programmstufe.py changelog`. Die Zeile kommt ans Ende des Abschnitts
    (`### Added`) im [Unreleased]-Block; fehlt der Abschnitt dort, wird er
    dort angelegt, fehlt der Block, vor der ersten Version — nie darunter.

Aufruf:
  changelog.py pruefen --seit REV [--fund HM-N] [--verlangt] [--datei PFAD]
      --datei  der CHANGELOG, relativ zur Wurzel des Projekts (Default:
               TEAM_CHANGELOG, sonst CHANGELOG.md)
  changelog.py --hilfe              diesen Kopf zeigen (auch --help, -h)
Exit: 0 = nichts zu melden · 3 = Hinweise (auf stdout) · 2 = Bedienfehler ·
      1 = nicht geprueft (kein Git-Stand REV)
"""
import os
import re
import subprocess
import sys

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

HILFE_SCHALTER = ("--hilfe", "--help", "-h")
# Dieselbe Regel wie VERSION_UEBERSCHRIFT in kit-readme-pruefen.py.
VERSION_RE = re.compile(r"^## \[\d")
UNRELEASED_RE = re.compile(r"^##\s+\[Unreleased\]", re.IGNORECASE)
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def _fehler(satz):
    print(f"FEHLER: {satz}", file=sys.stderr)
    return 2


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def hinzugefuegt(seit, datei):
    """[(zeilennr, text)] der Zeilen, die REV..HEAD in DATEI hinzufuegt —
    Nummern im Stand HEAD — oder None, wenn REV unbekannt ist."""
    if _git("rev-parse", "--verify", "--quiet", f"{seit}^{{commit}}").returncode:
        return None
    r = _git("diff", "-U0", "--no-color", "--no-ext-diff", seit, "HEAD",
             "--", datei)
    if r.returncode:
        return None
    zeilen, nr = [], 0
    for z in r.stdout.splitlines():
        m = HUNK_RE.match(z)
        if m:
            nr = int(m.group(1))
            continue
        if z.startswith("+") and not z.startswith("+++"):
            zeilen.append((nr, z[1:].rstrip("\r")))
            nr += 1
    return zeilen


def stand_head(datei):
    """Die Zeilen der Datei im Stand HEAD, oder None, wenn es sie dort nicht gibt."""
    r = _git("show", f"HEAD:./{datei}")
    if r.returncode:
        return None
    return [z.rstrip("\r") for z in r.stdout.splitlines()]


def pruefen(seit, datei, fund=None, verlangt=False):
    """Die Hinweise als Zeilen, oder None (nicht geprueft)."""
    neu = hinzugefuegt(seit, datei)
    if neu is None:
        return None
    text = stand_head(datei)
    if text is None:
        if fund or verlangt:
            return [f"{datei} gibt es im committeten Stand nicht — der Eintrag "
                    f"gehoert in seinen [Unreleased]-Block (Kit-BL-369)."]
        return []
    version = next((i for i, z in enumerate(text, 1) if VERSION_RE.match(z)), None)
    unreleased = next((i for i, z in enumerate(text, 1)
                       if UNRELEASED_RE.match(z)), None)
    hinweise = []
    if version is not None:
        unter = [(nr, z) for nr, z in neu if nr > version and z.strip()]
        for nr, z in unter:
            hinweise.append(f"{datei}:{nr}: steht unter „{text[version - 1]}"
                            f"“ statt im [Unreleased]-Block: "
                            f"{z.strip()[:90]}")
        if unter:
            hinweise.append(
                "Nach einem Versionsschnitt gehoeren neue Eintraege in den "
                "[Unreleased]-Block; fehlt dort die Ueberschrift (### Fixes, "
                "### Added), wird sie dort angelegt — nie unter einer "
                "Versionsnummer. Sonst fehlen sie in den naechsten "
                "Versionsnotizen (Kit-BL-369).")
    if fund or verlangt:
        if unreleased is None or (version is not None and unreleased > version):
            hinweise.append(f"{datei} hat keinen [Unreleased]-Block ueber der "
                            f"ersten Version — dort gehoert der Eintrag hin "
                            f"(Kit-BL-369).")
            return hinweise
        ende = version if version is not None else len(text) + 1
        if fund:
            block = "\n".join(text[unreleased:ende - 1])
            if not re.search(rf"(?<![\w-]){re.escape(fund)}(?![\w-]|\d)", block):
                hinweise.append(f"{fund} steht nicht im [Unreleased]-Block von "
                                f"{datei} (Kit-BL-369).")
        if verlangt and not any(unreleased < nr < ende and z.strip()
                                for nr, z in neu):
            hinweise.append(f"Dieser Lauf hat nichts in den [Unreleased]-Block "
                            f"von {datei} geschrieben — je Stufe gehoert dort "
                            f"ein Eintrag hin (Kit-BL-369).")
    return hinweise


UEBERSCHRIFT_2_RE = re.compile(r"^##\s")
UEBERSCHRIFT_2_3_RE = re.compile(r"^#{2,3}\s")


def eintragen(text, abschnitt, zeile):
    """Der Text mit `zeile` am Ende von `### <abschnitt>` im [Unreleased]-Block.

    Fehlt der Abschnitt im Block, steht er danach an seinem Anfang; fehlt der
    Block, steht er vor der ersten Versionsueberschrift (oder am Ende) — nie
    unter einer Version, dieselbe Regel wie die Pruefung oben. Die
    Zeilenenden bleiben, wie der Text sie hat (CRLF oder LF)."""
    nl = "\r\n" if "\r\n" in text else "\n"
    zeilen = text.replace("\r\n", "\n").split("\n")
    # Ein Text, der mit einem Zeilenende schliesst, endet hier auf "": Das
    # bleibt das letzte Element, eingefuegt wird davor.
    ende = len(zeilen) - 1 if zeilen and zeilen[-1] == "" else len(zeilen)
    kopf = re.compile(rf"^###\s+{re.escape(abschnitt)}\s*$", re.IGNORECASE)
    version = next((i for i, z in enumerate(zeilen[:ende]) if VERSION_RE.match(z)),
                   None)
    block = next((i for i, z in enumerate(zeilen[:ende]) if UNRELEASED_RE.match(z)),
                 None)
    if block is None or (version is not None and block > version):
        stelle = version if version is not None else ende
        neu = ["## [Unreleased]", "", f"### {abschnitt}", "", zeile]
        if version is not None:
            neu.append("")
        if stelle > 0 and zeilen[stelle - 1].strip():
            neu.insert(0, "")
        zeilen[stelle:stelle] = neu
        return nl.join(zeilen)
    block_ende = next((i for i in range(block + 1, ende)
                       if UEBERSCHRIFT_2_RE.match(zeilen[i])), ende)
    titel = next((i for i in range(block + 1, block_ende)
                  if kopf.match(zeilen[i])), None)
    if titel is None:
        zeilen[block + 1:block + 1] = ["", f"### {abschnitt}", "", zeile]
        if block + 5 < len(zeilen) and zeilen[block + 5].strip():
            zeilen.insert(block + 5, "")
        return nl.join(zeilen)
    abschnitt_ende = next((i for i in range(titel + 1, block_ende)
                           if UEBERSCHRIFT_2_3_RE.match(zeilen[i])), block_ende)
    letzte = next((i for i in range(abschnitt_ende - 1, titel, -1)
                   if zeilen[i].strip()), None)
    if letzte is not None:
        zeilen.insert(letzte + 1, zeile)
        return nl.join(zeilen)
    # Ein leerer Abschnitt: eine Leerzeile davor, und eine danach, wenn
    # gleich die naechste Ueberschrift folgt.
    neu = ["", zeile]
    if abschnitt_ende < ende:
        neu.append("")
    zeilen[titel + 1:abschnitt_ende] = neu
    return nl.join(zeilen)


def im_block(seit, datei):
    """Hat REV..HEAD eine nicht leere Zeile in den [Unreleased]-Block von DATEI
    geschrieben? None, wenn REV unbekannt ist."""
    neu = hinzugefuegt(seit, datei)
    if neu is None:
        return None
    text = stand_head(datei) or []
    version = next((i for i, z in enumerate(text, 1) if VERSION_RE.match(z)), None)
    unreleased = next((i for i, z in enumerate(text, 1)
                       if UNRELEASED_RE.match(z)), None)
    if unreleased is None or (version is not None and unreleased > version):
        return False
    ende = version if version is not None else len(text) + 1
    return any(unreleased < nr < ende and z.strip() for nr, z in neu)


def main(argv):
    if any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    if not argv:
        return _fehler("Aufruf: changelog.py pruefen --seit REV [--fund HM-N] "
                       "[--verlangt] [--datei PFAD]")
    if argv[0] != "pruefen":
        return _fehler(f"unbekanntes Verb '{argv[0]}' — bekannt ist nur "
                       f"'pruefen' (--hilfe zeigt den Kopf).")
    seit = fund = None
    datei = os.environ.get("TEAM_CHANGELOG") or "CHANGELOG.md"
    verlangt = False
    rest = argv[1:]
    i = 0
    while i < len(rest):
        a = rest[i]
        if a in ("--seit", "--fund", "--datei"):
            if i + 1 >= len(rest) or not rest[i + 1]:
                return _fehler(f"{a} braucht einen Wert.")
            wert = rest[i + 1]
            if a == "--seit":
                seit = wert
            elif a == "--fund":
                fund = wert
            else:
                datei = wert
            i += 2
            continue
        if a == "--verlangt":
            verlangt = True
            i += 1
            continue
        return _fehler(f"unbekannte Angabe '{a}' (--hilfe zeigt den Kopf).")
    if not seit:
        return _fehler("pruefen braucht --seit REV, den Stand vor dem Lauf.")
    datei = datei.replace("\\", "/")
    hinweise = pruefen(seit, datei, fund, verlangt)
    if hinweise is None:
        print(f"Der Stand '{seit}' ist hier nicht bekannt — NICHT geprueft "
              f"(Kit-BL-369).", file=sys.stderr)
        return 1
    for h in hinweise:
        print(h)
    return 3 if hinweise else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
