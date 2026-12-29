#!/usr/bin/env python3
"""Hook des local kit für Cline (Skizze H, Welle S26, Kit-BL-446; Welle S28, Kit-BL-451): Läuft der Berater nicht,
tippt der Hook den Befehl in das Terminal des Projekts, wie der Mensch es von Hand täte, und wartet, bis der Berater
lauscht. Geht das nicht, hält Cline die Nachricht an.

WARUM
    Vergisst der Mensch den Berater, schickt Cline seine Nachricht an 127.0.0.1:1235, und dort lauscht niemand. Der
    Owner fragte am 2026-12-13: „Wenn ich den Consultant in Cline anschreibe, können wir den command "python3
    team/werkbank/werkbank.py consultant" automatisch starten falls ich ihn vergesse?“ Zu einem Start im Hintergrund:
    „Negativ, das Terminalerlebnis soll bleiben wie es ist, nur die hook als Komfort.“ Gewählt hat er zuerst „B“: Der
    Hook hielt nur an (Welle S26). Am Abend, mitten in Kaskade 3: „Ich brauche doch einen automatischen Consultant
    Start über Cline Hook, es ist nervig ohne.“ und „Wie besprochen soll das Terminal Erlebnis das gleiche bleiben
    wie per Hand.“ Darum startet der Hook nichts im Hintergrund und öffnet kein Fenster: Er tippt den Befehl in das
    Terminal, in dem der Mensch ihn sonst selbst tippt. Die Ausgabe steht dort, Strg+C beendet den Berater dort.

WIE
    Cline 4.1.28 ruft unter Linux jede ausführbare Datei .clinerules/hooks/<Ereignis> des Projekts, schreibt die Daten
    des Ereignisses als JSON auf stdin, schließt stdin und liest von stdout ein JSON-Objekt mit cancel,
    contextModification und errorMessage: cancel hält an. Den Grund in errorMessage zeigt Cline 4.1.28 nicht, nur
    „Aborted“ in der Zeile „Hook: TaskStart“ (im Feld gesehen, 2026-12-13); darum sagt das Howto, was das heißt.
    Nach 30 Sekunden bricht Cline einen Hook ab, und ein Hook, der scheitert, hält nichts an. install --lokal legt
    diese Datei dreimal dorthin, als TaskStart, TaskResume und UserPromptSubmit, auch das Update.

    Unter Windows ruft Cline <Ereignis>.ps1 mit PowerShell; auch die legt das Kit dreimal ab (pwsh/cline_hook.ps1), und
    sie fährt diese Datei aus team/werkbank/ (Welle S114, Kit-BL-387). Statt tmux nimmt der Hook dort die Konsole hinter
    dem Terminal (konsole.py): Der Berater merkt sich beim Start die Shell, in der er läuft. Lauscht er nicht, gibt es
    sie noch und läuft nichts in ihr, tippt der Hook BEFEHL und Enter in ihr Terminal, sonst nichts. Ist das Terminal
    zu, etwa nach einem Neustart von VS Code, startet der Mensch den Berater einmal von Hand.

    Lauscht niemand, sucht der Hook in tmux einen freien Bereich (pane) des Projekts: in einer Sitzung, die an einem
    Bildschirm hängt, im sichtbaren Fenster, im Ordner des Projekts (zwei Ebenen über dieser Datei, dort liegt
    team/werkbank/werkbank.py), die Shell ohne Programm im Vordergrund und ohne Kind, nicht im Kopiermodus; der
    aktive Bereich zuerst. Seit Welle S59 (Kit-BL-540) nur im Terminal des Beraters (ziele): in dem Bereich, den er
    sich beim letzten Start gemerkt hat (<Notizen>/consultant/bereich), sonst in seiner Sitzung berater-<Ordner>, in
    die werkbank.py consultant von selbst umzieht; nie in einen anderen Bereich, in dem der Mensch gerade arbeitet.
    Der Owner: „Problem, consultant startet HIER im terminal und nicht in seinem eigenen drüben!“ Seit Welle S62
    (Kit-BL-548): Hängt keins von beiden an einem Bildschirm (das Terminal ist zu, etwa nach einem Neustart von
    VSCodium) oder kennt der Hook noch keins (gleich nach dem Update von vor S59), gilt das einzige Terminal mit tmux
    im Ordner des Projekts als seins; sind es zwei, rät er nicht, und hat der Berater vermerkt, dass er zuletzt ohne
    tmux lief (OHNE_TMUX), auch nicht. Ein Terminal ohne tmux, wie das zum Ausprobieren, sieht er ohnehin nicht. Der
    Owner nach dem Update: „Jetzt startet cline den consultant nicht mehr“. Dorthin tippt er
    BEFEHL und Enter und wartet, bis der Vermittler lauscht, höchstens
    WARTEN_S Sekunden. Lauscht er, geht die Nachricht weiter; läuft der Befehl nach der Frist noch, auch (Cline
    versucht es dann selbst). Endet der Befehl vorher, etwa weil ein Lauf die Sperre von LM Studio hält, steht der
    Grund im Terminal, und Cline hält an. Ohne tmux oder ohne freien Bereich tippt er nichts und hält an wie in S26.
    Feuern zwei Hooks zugleich, wartet der zweite an einer Sperre neben der von LM Studio und sieht dann den Berater.

    Für die Tests: WERKBANK_BERATER_PORT (sonst 1235 wie consultant.PORT), WERKBANK_TMUX (der Aufruf von tmux, etwa
    mit einem eigenen Server; sonst tmux), WERKBANK_HOOK_WARTEN_S (sonst WARTEN_S) und WERKBANK_SPERRE (wie
    lmsteuerung.sperrdatei; die Sperre des Starts liegt daneben, mit der Endung .start).
"""
import contextlib
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

WINDOWS = os.name == "nt"
PORT = 1235
BEFEHL = ("python" if WINDOWS else "python3") + " team/werkbank/werkbank.py consultant"  # Kit-BL-737
MELDUNG = f"Der Berater läuft nicht. Starte ihn mit {BEFEHL}, dann schick die Nachricht noch einmal."
MELDUNG_ENDE = ("Der Berater ist gleich wieder ausgegangen; der Grund steht im Terminal des Projekts. Danach schick "
                "die Nachricht noch einmal.")
WARTEN_S = 25  # Cline bricht einen Hook nach 30 s ab
ANLAUF_S = 4 if WINDOWS else 1.5  # so lange darf die Shell brauchen, bis der getippte Befehl läuft
SHELLS = frozenset({"bash", "zsh", "sh", "dash", "fish", "ksh", "mksh", "tcsh", "csh"})
FORMAT = "\t".join(("#{pane_id}", "#{pane_pid}", "#{pane_current_command}", "#{pane_in_mode}", "#{pane_dead}",
                    "#{session_attached}", "#{window_active}", "#{pane_active}", "#{pane_current_path}",
                    "#{session_name}"))  # Welle S59: die Sitzung zuletzt, eine Zeile mit neun Feldern gilt weiter
BEREICH = "bereich"  # die Datei unter <Notizen>/consultant/, in der der Berater seinen Bereich merkt (Kit-BL-540)
OHNE_TMUX = "ohne tmux"  # steht dort, wenn er zuletzt ohne tmux lief; dann rät der Hook kein Terminal (Kit-BL-548)


def sitzung(wurzel):
    """Die tmux-Sitzung des Beraters (Welle S59, Kit-BL-540): berater-<Ordner des Projekts>, nur Buchstaben, Ziffern, _
    und -; wie berater_terminal.sitzung."""
    name = re.sub(r"[^A-Za-z0-9_-]+", "-", Path(wurzel).resolve().name).strip("-")
    return f"berater-{name or 'projekt'}"


def bereich_datei(wurzel, umgebung=None):
    """Die Datei, in der der Berater seinen Bereich merkt: <Wurzel>/<WERKBANK_NOTIZEN oder
    notizen>/consultant/bereich."""
    umgebung = os.environ if umgebung is None else umgebung
    return Path(wurzel) / (umgebung.get("WERKBANK_NOTIZEN") or "notizen") / "consultant" / BEREICH


def _konsole():
    """Das Modul konsole der Werkbank (nur unter Windows); neben einem Hook unter .clinerules/hooks/ liegt es nicht."""
    sys.path.append(str(Path(os.path.abspath(__file__)).parents[2] / "team" / "werkbank"))
    import konsole
    return konsole


def merkzettel(wurzel):
    """Was der Berater beim letzten Start unter <Notizen>/consultant/bereich vermerkt hat: einen Bereich wie %4, unter
    Windows seine Shell als „konsole <Nummer> <Beginn>“ (Welle S114), oder OHNE_TMUX (Welle S62); None, wenn es die
    Datei nicht gibt."""
    try:
        return bereich_datei(wurzel).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def gemerkt(wurzel):
    """Der Bereich, den der Berater beim letzten Start in tmux gemerkt hat (etwa %4), unter Windows seine Shell (etwa
    „konsole 4711 134430213626084052“); "" ohne."""
    wert = merkzettel(wurzel) or ""
    return wert if re.fullmatch(r"konsole \d+ \d+" if WINDOWS else r"%\d+", wert) else ""


def berater_laeuft(port):
    """Nimmt auf 127.0.0.1:port jemand eine Verbindung an? Wie lmsteuerung.berater_laeuft (Welle S22)."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def antwort(laeuft, meldung=MELDUNG):
    """Die Antwort an Cline: weiter, oder anhalten mit meldung."""
    return {"cancel": not laeuft, "contextModification": "", "errorMessage": "" if laeuft else meldung}


def _tmux(*args):
    """tmux mit args (der Aufruf aus WERKBANK_TMUX, sonst tmux); die Ausgabe, oder None, wenn es nicht geht."""
    befehl = shlex.split(os.environ.get("WERKBANK_TMUX") or "tmux") + list(args)
    try:
        r = subprocess.run(befehl, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def kinder(pid):
    """Die Kinder des Prozesses pid laut /proc, unter Windows laut konsole.kinder; None, wenn es niemand sagt (dann gilt
    die Shell als belegt)."""
    if WINDOWS:
        return _konsole().kinder(pid)
    if not os.path.isdir(f"/proc/{pid}"):
        return None
    gefunden = []
    for eintrag in os.listdir("/proc"):
        if not eintrag.isdigit():
            continue
        try:
            with open(f"/proc/{eintrag}/stat", encoding="utf-8", errors="replace") as datei:
                stat = datei.read()
        except OSError:
            continue
        felder = stat[stat.rfind(")") + 2:].split()  # nach „pid (Name) “: Zustand, Eltern, …
        if len(felder) > 1 and felder[1] == str(pid):
            gefunden.append(int(eintrag))
    return gefunden


def _bereiche():
    """Alle Bereiche von tmux als Listen ihrer Felder (FORMAT; ohne Sitzung als ""); ohne tmux []."""
    ausgabe = _tmux("list-panes", "-a", "-F", FORMAT)
    alle = []
    for zeile in (ausgabe or "").splitlines():
        teile = zeile.split("\t", 9)
        if len(teile) == 9:
            teile.append("")
        if len(teile) == 10:
            alle.append(teile)
    return alle


def freie_bereiche(wurzel, alle=None):
    """Die Bereiche von tmux, in die der Hook tippen darf, der aktive zuerst: sichtbar (die Sitzung hängt an einem
    Bildschirm, das Fenster ist ihr aktives), im Ordner wurzel, die Shell ohne Programm im Vordergrund und ohne
    Kind, nicht im Kopiermodus. Liefert [(Bereich, pid der Shell), ...]; ohne tmux []."""
    ziel = Path(wurzel).resolve()
    frei = []
    for teile in _bereiche() if alle is None else alle:
        bereich, pid, befehl, modus, tot, _, fenster, aktiv, ort, _ = teile
        if modus != "0" or tot != "0" or not _angehaengt(teile) or fenster != "1":
            continue
        if befehl.lstrip("-") not in SHELLS or not pid.isdigit() or not _im_ordner(ort, ziel):
            continue
        if kinder(int(pid)) != []:
            continue
        frei.append((aktiv != "1", bereich, int(pid)))
    return [(bereich, pid) for _, bereich, pid in sorted(frei)]


def _angehaengt(teile):
    """Hängt die Sitzung des Bereichs an einem Bildschirm?"""
    return teile[5] not in ("", "0")


def _im_ordner(ort, ziel):
    """Liegt der Bereich mit dem Pfad ort im Ordner ziel (aufgelöst)?"""
    if not ort:
        return False
    try:
        return Path(ort).resolve() == ziel
    except OSError:
        return False


def ziele(wurzel):
    """Die freien Bereiche, in die der Hook den Befehl tippt (Welle S59, Kit-BL-540; Welle S62, Kit-BL-548). Erreichbar
    ist ein Bereich, dessen Sitzung an einem Bildschirm hängt.
    1. Ist der Bereich erreichbar, den der Berater gemerkt hat: nur er, wenn er frei ist.
    2. Sonst, ist seine Sitzung berater-<Ordner> erreichbar: ihre freien Bereiche.
    3. Sonst, hat er nicht vermerkt, dass er zuletzt ohne tmux lief: der einzige erreichbare Bereich im Ordner des
       Projekts, wenn er frei ist. Sind es zwei oder mehr, keiner; dann rät der Hook nicht.
    Nie ein anderer, in dem der Mensch gerade arbeiten könnte. Unter Windows nur die Shell, die der Berater gemerkt hat,
    und nur, solange nichts in ihr läuft (Welle S114)."""
    if WINDOWS:
        eigene = gemerkt(wurzel)
        nummer, seit = map(int, eigene.split()[1:]) if eigene else (0, 0)
        return [(eigene, nummer)] if eigene and _konsole().frei(nummer, seit) else []
    alle = _bereiche()
    frei = freie_bereiche(wurzel, alle)
    erreichbar = [teile for teile in alle if _angehaengt(teile)]
    eigener = gemerkt(wurzel)
    if eigener and any(teile[0] == eigener for teile in erreichbar):
        return [(b, p) for b, p in frei if b == eigener]
    name = sitzung(wurzel)
    seine = {teile[0] for teile in erreichbar if teile[9] == name}
    if seine:
        return [(b, p) for b, p in frei if b in seine]
    if merkzettel(wurzel) is not None and not eigener:  # OHNE_TMUX (oder unlesbar): nicht raten
        return []
    ziel = Path(wurzel).resolve()
    im_projekt = [teile[0] for teile in erreichbar if _im_ordner(teile[8], ziel)]
    if len(im_projekt) != 1:
        return []
    return [(b, p) for b, p in frei if b == im_projekt[0]]


def tippen(bereich):
    """Tippt BEFEHL und Enter in den Bereich, wie der Mensch von Hand."""
    if WINDOWS:
        return _konsole().tippen(int(bereich.split()[1]), BEFEHL)
    if _tmux("send-keys", "-t", bereich, "-l", BEFEHL) is None:
        return False
    return _tmux("send-keys", "-t", bereich, "Enter") is not None


def warten(port, pid, ende):
    """Nach dem Tippen: "laeuft", sobald auf port jemand lauscht; "beendet", wenn die Shell pid nach ANLAUF_S kein
    Kind mehr hat (der Befehl ist ausgegangen); bei ende "laedt", solange er noch läuft, sonst "beendet"."""
    anlauf = time.monotonic() + ANLAUF_S
    while True:
        if berater_laeuft(port):
            return "laeuft"
        jetzt = time.monotonic()
        if jetzt >= ende:
            return "laedt" if kinder(pid) else "beendet"
        if jetzt >= anlauf and not kinder(pid):
            return "beendet"
        time.sleep(0.2)


def _sperren(datei):
    """Nimmt die Sperre an der offenen Datei, ohne zu warten; hält sie ein anderer, wirft es OSError. Sie endet mit dem
    Schließen der Datei."""
    if WINDOWS:
        import msvcrt
        datei.seek(0)
        msvcrt.locking(datei.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(datei.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


@contextlib.contextmanager
def startsperre(ende):
    """Die Sperre des Starts neben der Sperre von LM Studio (Endung .start), höchstens bis ende: Feuern zwei Hooks
    zugleich, tippt nur einer. Liefert True, wenn sie gehalten wird; nach ende False."""
    sperre = Path(os.environ.get("WERKBANK_SPERRE") or Path(tempfile.gettempdir()) / "werkbank-lmstudio.lock")
    try:
        datei = open(sperre.with_suffix(".start"), "a+b")
    except OSError:
        yield False
        return
    with datei:
        gehalten = False
        while not gehalten:
            try:
                _sperren(datei)
                gehalten = True
            except OSError:
                if time.monotonic() >= ende:
                    break
                time.sleep(0.2)
        yield gehalten


def starten(wurzel, port, ende):
    """Tippt BEFEHL in den ersten freien Bereich und wartet (warten); ohne freien Bereich oder ohne
    team/werkbank/werkbank.py unter wurzel None."""
    if not (Path(wurzel) / "team" / "werkbank" / "werkbank.py").is_file():
        return None
    for bereich, pid in ziele(wurzel)[:1]:
        if tippen(bereich):
            sys.stderr.write(f"[hook] Berater gestartet: {BEFEHL} in {'' if WINDOWS else 'tmux '}{bereich}\n")
            return warten(port, pid, ende)
    return None


def main():
    sys.stdin.read()  # die Daten des Ereignisses: ganz lesen, Cline schließt stdin danach
    port = int(os.environ.get("WERKBANK_BERATER_PORT") or PORT)
    ergebnis = "laeuft" if berater_laeuft(port) else None
    if ergebnis is None:
        ende = time.monotonic() + float(os.environ.get("WERKBANK_HOOK_WARTEN_S") or WARTEN_S)
        wurzel = Path(os.path.abspath(__file__)).parents[2]  # .clinerules/hooks/<Ereignis> oder team/werkbank/
        with startsperre(ende) as gehalten:
            if berater_laeuft(port):  # ein anderer Hook hat ihn eben gestartet
                ergebnis = "laeuft"
            elif gehalten:
                ergebnis = starten(wurzel, port, ende)
    if ergebnis in ("laeuft", "laedt"):
        print(json.dumps(antwort(True), ensure_ascii=False))
    else:
        print(json.dumps(antwort(False, MELDUNG_ENDE if ergebnis == "beendet" else MELDUNG), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    for ausgabe in (sys.stdout, sys.stderr):  # Cline liest UTF-8, Python schreibt unter Windows sonst cp1252
        ausgabe.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
