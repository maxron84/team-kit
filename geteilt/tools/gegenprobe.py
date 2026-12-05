#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug, von beiden Bahnen gerufen)
"""gegenprobe.py — faehrt Franks Reproducer gegen den Stand OHNE seinen Fix
(Kit-BL-351).

DIE LAGE
    Franks Dreisatz verlangt: Ohne den Fix muss der Reproducer rot sein —
    geprueft, nicht vermutet. Das stand nur im Prompt; das Kit pruefte, ob die
    Datei existiert, nicht, ob sie ohne den Fix rot ist. Im Feld (`Feld H`)
    stellte Frank auf einen Fund hin den Pruefpfad des Plans um und schrieb
    einen Test dazu. Der Test war schon VOR dem Fix gruen — die Behauptung des
    Funds war falsch, und erst die Gegenprobe im Closeout fand es.

WAS GEPRUEFT WIRD
    Derselbe Befehl fuer die eine Datei, zweimal, jeder Lauf in einem eigenen
    Arbeitsbaum (git worktree, danach wieder entfernt). Die Datei kommt beide
    Male aus dem Arbeitsbaum des Aufrufers, so wie sie jetzt dasteht:
      1. am Stand HEAD, mit dem Fix — er muss GRUEN sein. Sonst traegt der
         Befehl nicht, oder der Test ist auch mit dem Fix rot: NICHT geprueft.
      2. am Stand REV, ohne den Fix — ROT ist der Beleg. GRUEN heisst: Der
         Reproducer prueft nichts, was der Fix geaendert hat; die Praemisse des
         Funds traegt nicht, und darueber entscheidet der Mensch.
    Der Befehl ist TEAM_EINZELTEST und laeuft in der Shell, wie der
    Smoke-Test. `{datei}` wird durch den Pfad ersetzt; ohne Platzhalter wird
    der Pfad angehaengt. Eine gerissene Frist heisst NICHT geprueft, nie rot.

DER VORSCHLAG
    `vorschlag --smoke BEFEHL` leitet den Wert aus dem Smoke-Test ab, wenn
    der pytest faehrt: alles bis einschliesslich `pytest`, dann `-q {datei}`
    — derselbe Interpreter wie beim Smoke-Test, nicht der des Kits. Faehrt
    der Smoke-Test etwas anderes, gibt es keinen Vorschlag (leere Ausgabe):
    Geraten wird nicht. Die Installer belegen TEAM_EINZELTEST damit vor.

Aufruf:
  gegenprobe.py pruefen --datei PFAD --start REV --befehl BEFEHL [--frist SEK]
  gegenprobe.py vorschlag --smoke BEFEHL
  gegenprobe.py --hilfe              diesen Kopf zeigen (auch --help, -h)
Exit: 0 = ohne den Fix rot (bestanden) · 3 = schon ohne den Fix gruen
      (Befund) · 4 = nicht geprueft (der Grund steht da) · 2 = Bedienfehler
      vorschlag: immer 0
"""
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

HILFE_SCHALTER = ("--hilfe", "--help", "-h")
BESTANDEN, BEFUND, NICHT_GEPRUEFT, BEDIENFEHLER = 0, 3, 4, 2
MARKE = "Kit-BL-351"


def _fehler(satz):
    print(f"gegenprobe.py: {satz}", file=sys.stderr)
    return BEDIENFEHLER


def _git(*args, cwd="."):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def vorschlag(smoke):
    """TEAM_EINZELTEST aus dem Smoke-Test — oder '' (kein pytest)."""
    treffer = re.match(r"\s*(.*?\bpytest)(?![\w.-])", smoke or "")
    if not treffer:
        return ""
    vorne = treffer.group(1).strip()
    # Ein Wert mit Anfuehrungszeichen, `$` oder Backtick ginge nicht heil
    # durch die Vorlagen beider Bahnen; eine Befehlskette (`cd app && …`)
    # fuehrt den Pfad in die Irre. Dann lieber keinen Vorschlag.
    if any(z in vorne for z in "\"'$`") or re.search(r"&&|;|\|", vorne):
        return ""
    return f"{vorne} -q {{datei}}"


def befehl_fuer(befehl, datei, betriebssystem=None):
    """Der Befehl fuer EINE Datei: `{datei}` ersetzt, sonst angehaengt."""
    pfad = datei.replace("\\", "/")
    if (betriebssystem or os.name) == "nt":
        zitiert = f'"{pfad}"' if " " in pfad else pfad
    else:
        zitiert = shlex.quote(pfad)
    if "{datei}" in befehl:
        return befehl.replace("{datei}", zitiert)
    return f"{befehl} {zitiert}"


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


def _fahren(befehl, cwd, frist):
    """(Exit-Code oder None bei gerissener Frist, letzte Zeilen der Ausgabe).

    Die Ausgabe geht in eine Datei, nicht in eine Pipe: Ein Enkel, der den
    Abschuss ueberlebt, hielte eine Pipe offen (Kit-BL-347)."""
    with tempfile.TemporaryFile() as aus:
        zusatz = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
                  if os.name == "nt" else {"start_new_session": True})
        try:
            proc = subprocess.Popen(_fuer_die_shell(befehl), shell=True,
                                    cwd=cwd, stdin=subprocess.DEVNULL,
                                    stdout=aus, stderr=subprocess.STDOUT,
                                    **zusatz)
        except OSError as fehler:
            return 127, [str(fehler)]
        try:
            code = proc.wait(timeout=frist)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                               capture_output=True)
            else:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except OSError:
                    pass
            proc.wait()
            code = None
        aus.seek(0)
        text = aus.read().decode("utf-8", errors="replace")
    return code, [z for z in text.splitlines() if z.strip()][-5:]


def _baum(wurzel, rev, datei, quelle):
    """Ein Arbeitsbaum am Stand `rev` mit `datei` aus `quelle` — (pfad, '')
    oder (None, Grund)."""
    oben = tempfile.mkdtemp(prefix="gegenprobe-")
    baum = os.path.join(oben, "baum")
    r = _git("worktree", "add", "--detach", "--quiet", baum, rev, cwd=wurzel)
    if r.returncode != 0:
        shutil.rmtree(oben, ignore_errors=True)
        return None, (r.stderr.strip().splitlines() or ["git worktree add scheiterte"])[-1]
    ziel = os.path.join(baum, datei)
    os.makedirs(os.path.dirname(ziel) or baum, exist_ok=True)
    shutil.copyfile(quelle, ziel)
    return baum, ""


def _weg(wurzel, baum):
    if not baum:
        return
    _git("worktree", "remove", "--force", baum, cwd=wurzel)
    shutil.rmtree(os.path.dirname(baum), ignore_errors=True)
    _git("worktree", "prune", cwd=wurzel)


def pruefen(datei, start, befehl, frist):
    """(Exit-Code, Zeilen fuer stdout)."""
    oben = _git("rev-parse", "--show-toplevel")
    if oben.returncode != 0:
        return NICHT_GEPRUEFT, [f"Gegenprobe NICHT geprueft: kein Git-Arbeitsbaum ({MARKE})."]
    wurzel = oben.stdout.strip()
    quelle = os.path.abspath(datei)
    if not os.path.isfile(quelle):
        return NICHT_GEPRUEFT, [f"Gegenprobe NICHT geprueft: {datei} gibt es nicht ({MARKE})."]
    relativ = os.path.relpath(quelle, wurzel)
    if relativ.startswith(".."):
        return NICHT_GEPRUEFT, [f"Gegenprobe NICHT geprueft: {datei} liegt ausserhalb des Repos ({MARKE})."]
    if _git("rev-parse", "--verify", "--quiet", f"{start}^{{commit}}", cwd=wurzel).returncode != 0:
        return NICHT_GEPRUEFT, [f"Gegenprobe NICHT geprueft: Der Stand '{start}' ist hier nicht bekannt ({MARKE})."]
    einzeln = befehl_fuer(befehl, relativ)
    baeume = []
    try:
        mit, grund = _baum(wurzel, "HEAD", relativ, quelle)
        if not mit:
            return NICHT_GEPRUEFT, [f"Gegenprobe NICHT geprueft: kein Arbeitsbaum am Stand HEAD — {grund} ({MARKE})."]
        baeume.append(mit)
        code, letzte = _fahren(einzeln, mit, frist)
        if code is None:
            return NICHT_GEPRUEFT, [f"Gegenprobe NICHT geprueft: `{einzeln}` riss mit dem Fix die Frist von {frist} s ({MARKE})."]
        if code != 0:
            return NICHT_GEPRUEFT, (
                [f"Gegenprobe NICHT geprueft: `{einzeln}` ist schon MIT dem Fix nicht gruen "
                 f"(Exit {code}) — der Befehl traegt nicht, oder der Test ist rot ({MARKE})."]
                + [f"  | {z}" for z in letzte])
        ohne, grund = _baum(wurzel, start, relativ, quelle)
        if not ohne:
            return NICHT_GEPRUEFT, [f"Gegenprobe NICHT geprueft: kein Arbeitsbaum am Stand {start[:12]} — {grund} ({MARKE})."]
        baeume.append(ohne)
        code, letzte = _fahren(einzeln, ohne, frist)
        if code is None:
            return NICHT_GEPRUEFT, [f"Gegenprobe NICHT geprueft: `{einzeln}` riss ohne den Fix die Frist von {frist} s ({MARKE})."]
        if code == 0:
            return BEFUND, [
                f"Gegenprobe: {relativ} ist schon OHNE den Fix gruen (Stand {start[:12]}) — "
                f"der Reproducer prueft nichts, was der Fix geaendert hat; die Praemisse "
                f"des Funds traegt nicht ({MARKE})."]
        return BESTANDEN, [f"Gegenprobe bestanden: {relativ} ist ohne den Fix rot (Exit {code}) "
                           f"und mit ihm gruen ({MARKE})."]
    finally:
        for baum in baeume:
            _weg(wurzel, baum)


def main(argv):
    if any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    if not argv:
        return _fehler("Aufruf: gegenprobe.py pruefen --datei PFAD --start REV "
                       "--befehl BEFEHL [--frist SEK] (--hilfe zeigt den Kopf).")
    verb, rest = argv[0], argv[1:]
    if verb == "vorschlag":
        if len(rest) != 2 or rest[0] != "--smoke":
            return _fehler("Aufruf: gegenprobe.py vorschlag --smoke BEFEHL.")
        wert = vorschlag(rest[1])
        if wert:
            print(wert)
        return 0
    if verb != "pruefen":
        return _fehler(f"unbekanntes Verb '{verb}' — bekannt sind 'pruefen' "
                       f"und 'vorschlag' (--hilfe zeigt den Kopf).")
    werte = {"--datei": None, "--start": None, "--befehl": None, "--frist": "600"}
    i = 0
    while i < len(rest):
        a = rest[i]
        if a not in werte:
            return _fehler(f"unbekannte Angabe '{a}' (--hilfe zeigt den Kopf).")
        if i + 1 >= len(rest) or not rest[i + 1].strip():
            return _fehler(f"{a} braucht einen Wert.")
        werte[a] = rest[i + 1]
        i += 2
    fehlt = [k for k, w in werte.items() if not w]
    if fehlt:
        return _fehler(f"pruefen braucht {', '.join(fehlt)}.")
    try:
        frist = int(werte["--frist"])
    except ValueError:
        return _fehler(f"--frist braucht eine Zahl in Sekunden, nicht '{werte['--frist']}'.")
    code, zeilen = pruefen(werte["--datei"], werte["--start"], werte["--befehl"],
                           max(frist, 1))
    for z in zeilen:
        print(z)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
