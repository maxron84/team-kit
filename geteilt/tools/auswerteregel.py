#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug, von beiden Bahnen gerufen)
"""auswerteregel.py — meldet einen Fix, der eine Logzeile aendert und die
Auswerteregel nicht nachzieht (Kit-BL-375).

DIE LAGE
    Ein Projekt belegt sein Laufzeitverhalten ueber Logzeilen mit festem
    Praefix (TEAM_LAUFZEIT_BELEG, Kit-BL-325); eine Auswerteregel je
    Zeilentyp rechnet daraus nach, ob der Lauf richtig gehandelt hat. Im Feld
    aenderten drei Fixe einer Fix-Phase, was im Log steht, und keiner zog die
    Regel nach — jeder Fix im ersten Versuch gruen, jedes Mal "Dreisatz
    verifiziert"; die Regel meldete danach falsche Gruende. Gefunden haben es
    Axel (10,33 USD), der Closeout und eine Mutationsprobe. Der Satz im Prompt
    stand schon da und wurde dreimal uebergangen.

WAS GEPRUEFT WIRD (die Commits REV..HEAD)
    Fuegt der Diff einer Produktdatei eine Zeile mit dem Praefix hinzu oder
    aendert er eine, und beruehrt er die Auswerteregel nicht, steht ein
    Hinweis da — je Zeile mit Datei und Nummer. Ein Hinweis, kein Urteil: Ob
    die Regel nachgezogen gehoert, entscheidet der, der den Fix kennt. Eine
    Zeile, die in alter Form eine neue Bedeutung traegt, faengt keine Pruefung
    am Text; die faengt nur der Handlauf.

Aufruf:
  auswerteregel.py pruefen --seit REV --praefix P --regel PFAD --code PFAD...
      --regel  Datei oder Ordner der Auswerteregel (TEAM_LAUFZEIT_AUSWERTUNG)
      --code   die Produktpfade, einer oder mehrere (TEAM_PRODUKTIVCODE,
               TEAM_WEITERER_CODE)
  auswerteregel.py --hilfe          diesen Kopf zeigen (auch --help, -h)
Exit: 0 = nichts zu melden · 3 = Hinweise (auf stdout) · 2 = Bedienfehler ·
      1 = nicht geprueft (kein Git-Stand REV)
"""
import re
import subprocess
import sys

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

HILFE_SCHALTER = ("--hilfe", "--help", "-h")
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def _fehler(satz):
    print(f"FEHLER: {satz}", file=sys.stderr)
    return 2


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def _norm(pfad):
    return pfad.replace("\\", "/").strip().rstrip("/")


def pruefen(seit, praefix, regel, code):
    """Die Hinweise als Zeilen, oder None (nicht geprueft)."""
    if _git("rev-parse", "--verify", "--quiet", f"{seit}^{{commit}}").returncode:
        return None
    regel = _norm(regel)
    if _git("diff", "--name-only", seit, "HEAD", "--", regel).stdout.strip():
        return []
    r = _git("diff", "-U0", "--no-color", "--no-ext-diff", seit, "HEAD",
             "--", *code)
    if r.returncode:
        return None
    treffer, datei, nr = [], None, 0
    for z in r.stdout.splitlines():
        if z.startswith("+++ "):
            datei = z[6:] if z.startswith("+++ b/") else None
            continue
        m = HUNK_RE.match(z)
        if m:
            nr = int(m.group(1))
            continue
        if z.startswith("+") and not z.startswith("+++"):
            if (datei and praefix in z[1:]
                    and not (datei == regel or datei.startswith(regel + "/"))):
                treffer.append(f"{datei}:{nr}: {z[1:].strip()[:100]}")
            nr += 1
    if not treffer:
        return []
    return treffer + [
        f"Diese Zeilen tragen das Log-Praefix „{praefix}“, die Auswerteregel "
        f"{regel} ist in diesem Lauf unberuehrt. Aendert der Fix, was im Log "
        f"steht oder wann es steht, gehoert die Regel im selben Commit "
        f"nachgezogen — auch wenn der Fund sie nicht nennt (Kit-BL-375)."]


def main(argv):
    if any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    if not argv:
        return _fehler("Aufruf: auswerteregel.py pruefen --seit REV --praefix P "
                       "--regel PFAD --code PFAD...")
    if argv[0] != "pruefen":
        return _fehler(f"unbekanntes Verb '{argv[0]}' — bekannt ist nur "
                       f"'pruefen' (--hilfe zeigt den Kopf).")
    werte = {"--seit": None, "--praefix": None, "--regel": None}
    code = []
    rest, i = argv[1:], 0
    while i < len(rest):
        a = rest[i]
        if a in werte:
            if i + 1 >= len(rest) or not rest[i + 1].strip():
                return _fehler(f"{a} braucht einen Wert.")
            werte[a] = rest[i + 1]
            i += 2
        elif a == "--code":
            i += 1
            while i < len(rest) and not rest[i].startswith("--"):
                if rest[i].strip():
                    code.append(_norm(rest[i]) or ".")
                i += 1
        else:
            return _fehler(f"unbekannte Angabe '{a}' (--hilfe zeigt den Kopf).")
    fehlt = [k for k, w in werte.items() if not w] + ([] if code else ["--code"])
    if fehlt:
        return _fehler(f"pruefen braucht {', '.join(fehlt)}.")
    hinweise = pruefen(werte["--seit"], werte["--praefix"], werte["--regel"], code)
    if hinweise is None:
        print(f"Der Stand '{werte['--seit']}' ist hier nicht bekannt — NICHT "
              f"geprueft (Kit-BL-375).", file=sys.stderr)
        return 1
    for h in hinweise:
        print(h)
    return 3 if hinweise else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
