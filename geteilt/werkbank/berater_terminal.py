"""Das eigene Terminal des Beraters (Skizze H, Welle S59, Kit-BL-540): tmux von selbst, und Cline startet ihn nur dort.

Der Owner am 2026-12-20, bei der Handabnahme nach Kaskade 1 im nächsten Feld des local kit: „Problem, consultant
startet HIER im terminal und nicht in seinem eigenen drüben!“ Dann: „Problem behoben, lag daran dass tmux nicht lief,
sollte aber nicht so sein.“ Auf die Wahl A (der Berater startet sich selbst in tmux, im selben Terminal, mit demselben
Befehl; er merkt sich sein Terminal, und Cline startet ihn nur dort neu), B (nur eine Meldung) oder C (so lassen):
„2A“.

- umzug: Läuft `werkbank.py consultant` in einem Terminal ohne tmux, zieht es in tmux um, ehe es etwas anderes tut: in
  die Sitzung berater-<Ordner> (sitzung), im selben Terminal (exec; kein neues Fenster, nichts im Hintergrund). Gibt es
  die Sitzung schon, hängt es sich an sie; läuft dort kein Berater und wartet dort eine Shell, tippt es vorher den
  Befehl hinein. Nach dem Berater bleibt in der Sitzung eine Shell im Ordner des Projekts: Dort startet ihn der Hook
  für Cline wieder. Nicht umgezogen wird ohne Terminal (Tests, Skripte, Cline), unter Windows, mit WERKBANK_OHNE_TMUX
  und ohne tmux auf der Maschine; dann sagt hinweis, wie es geht.
- merken: Läuft der Berater in tmux, schreibt er seinen Bereich (TMUX_PANE) nach <Notizen>/consultant/bereich; ohne
  tmux vermerkt er das dort (seit Welle S62; bis S61 löschte er die Datei). Der Hook (cline_hook.ziele) tippt nur in
  diesen Bereich oder in die Sitzung berater-<Ordner>, nie in einen anderen Bereich, in dem der Mensch gerade
  arbeiten könnte. Ist keins von beiden erreichbar, gilt seit Welle S62 (Kit-BL-548) das einzige Terminal mit tmux
  im Ordner des Projekts als seins, außer er lief zuletzt ohne tmux; der Owner nach dem Update auf S61: „Jetzt
  startet cline den consultant nicht mehr“.

Unter Windows gibt es kein tmux, und es zieht nichts um (Welle S114, Kit-BL-387): merken schreibt dort die Shell auf, in
deren Terminal der Berater läuft (konsole.eigene_shell), und der Hook tippt nur in dieses Terminal.

Für die Tests wie im Hook: WERKBANK_TMUX (der Aufruf von tmux), WERKBANK_BERATER_PORT (der Port des Vermittlers).
"""
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import cline_hook
import datenbank

DATEI = "bereich"
# Umgebungsvariablen, die mit in die Sitzung gehen; ein Geheimnis nie, es stünde sonst in der Befehlszeile von tmux.
MIT = ("WERKBANK_", "TEAM_")
GEHEIM = re.compile(r"SCHLUESSEL|KEY|TOKEN|PASS|SECRET", re.I)


def sitzung(wurzel):
    """Der Name der tmux-Sitzung des Beraters: berater-<Ordner des Projekts>, nur Buchstaben, Ziffern, _ und -."""
    return cline_hook.sitzung(wurzel)


def datei(wurzel, umgebung=None):
    """Die Datei mit dem Bereich: <Wurzel>/<WERKBANK_NOTIZEN oder notizen>/consultant/bereich."""
    return cline_hook.bereich_datei(wurzel, umgebung)


def merken(wurzel, umgebung=None):
    """Schreibt den Bereich (TMUX_PANE) des Beraters, der gerade startet; ohne tmux cline_hook.OHNE_TMUX (Welle S62,
    Kit-BL-548: dann rät der Hook kein Terminal; bis S61 löschte es die Datei). Unter Windows schreibt es die Shell, in
    deren Terminal er läuft (Welle S114). Liefert den Bereich oder None; geht das Schreiben nicht, startet der Berater
    trotzdem."""
    umgebung = os.environ if umgebung is None else umgebung
    pfad = datei(wurzel, umgebung)
    if cline_hook.WINDOWS:
        import konsole
        shell = konsole.eigene_shell() if _ein_terminal() else None
        bereich = f"konsole {shell[0]} {shell[1]}" if shell else None
    else:
        bereich = umgebung.get("TMUX_PANE", "") if umgebung.get("TMUX") else ""
        bereich = bereich if re.fullmatch(r"%\d+", bereich) else None
    try:
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text((bereich or cline_hook.OHNE_TMUX) + "\n", encoding="utf-8")
    except OSError:
        pass
    return bereich


def _tmux(umgebung):
    return shlex.split(umgebung.get("WERKBANK_TMUX") or "tmux")


def _laeuft(umgebung):
    return cline_hook.berater_laeuft(int(umgebung.get("WERKBANK_BERATER_PORT") or cline_hook.PORT))


def _ein_terminal():
    try:
        return sys.stdin.isatty() and sys.stdout.isatty()
    except (AttributeError, ValueError):
        return False


def bleibt(umgebung=None, terminal=None):
    """Der Grund, warum der Berater nicht in tmux umzieht, als Wort; None, wenn er umzieht. "tmux" heißt: Er läuft
    schon in tmux; "fehlt": tmux fehlt auf der Maschine."""
    umgebung = os.environ if umgebung is None else umgebung
    if umgebung.get("TMUX"):
        return "tmux"
    if umgebung.get("WERKBANK_OHNE_TMUX"):
        return "abgeschaltet"
    if sys.platform == "win32":
        return "windows"
    if not (_ein_terminal() if terminal is None else terminal):
        return "kein terminal"
    if shutil.which(_tmux(umgebung)[0]) is None:
        return "fehlt"
    return None


def umzug(wurzel, argv, umgebung=None, terminal=None, laeuft=None):
    """Die Befehlszeile, mit der werkbank.py consultant in tmux umzieht (für os.execvp), oder None, wenn es bleibt
    (bleibt). argv: die Werte nach werkbank.py, etwa ["consultant"]. laeuft: True, wenn schon ein Berater lauscht
    (Vorgabe: der Port des Hooks)."""
    umgebung = os.environ if umgebung is None else umgebung
    if bleibt(umgebung, terminal) is not None:
        return None
    tmux, name = _tmux(umgebung), sitzung(wurzel)
    da = subprocess.run([*tmux, "has-session", "-t", f"={name}"], capture_output=True, env=dict(umgebung))
    if da.returncode == 0:
        if not (_laeuft(umgebung) if laeuft is None else laeuft):
            _wieder_tippen(tmux, name, umgebung)
        return [*tmux, "attach-session", "-t", f"={name}"]
    werkbank = Path(__file__).resolve().parent / "werkbank.py"
    shell = umgebung.get("SHELL") or "bash"
    befehl = f"{shlex.join([sys.executable, str(werkbank), *argv])}; exec {shlex.quote(shell)}"
    mit = [a for k, v in sorted(umgebung.items()) if k.startswith(MIT) and not GEHEIM.search(k)
           for a in ("-e", f"{k}={v}")]
    return [*tmux, "new-session", "-s", name, "-c", str(Path(wurzel).resolve()), *mit, befehl]


def _wieder_tippen(tmux, name, umgebung):
    """In der Sitzung, die es schon gibt: Wartet ihr Bereich mit einer Shell ohne Programm, tippt es den Befehl wie
    der Hook; sonst nichts."""
    r = subprocess.run([*tmux, "list-panes", "-t", f"={name}", "-F",
                        "#{pane_id}\t#{pane_pid}\t#{pane_current_command}"], capture_output=True, text=True,
                       env=dict(umgebung))
    for zeile in r.stdout.splitlines() if r.returncode == 0 else []:
        bereich, pid, befehl = (zeile.split("\t") + ["", ""])[:3]
        if befehl.lstrip("-") in cline_hook.SHELLS and pid.isdigit() and not cline_hook.kinder(int(pid)):
            subprocess.run([*tmux, "send-keys", "-t", bereich, "-l", cline_hook.BEFEHL], capture_output=True,
                           env=dict(umgebung))
            subprocess.run([*tmux, "send-keys", "-t", bereich, "Enter"], capture_output=True, env=dict(umgebung))
            return


def hinweis(grund):
    """Der Satz für den Menschen, wenn der Berater ohne tmux bleibt und Cline ihn darum nicht wieder starten kann;
    leer, wenn es nichts zu sagen gibt."""
    if grund == "fehlt":
        return ("Ohne tmux kann Cline den Berater nicht von selbst wieder starten (Kit-BL-540). tmux installieren: "
                f"{datenbank.als_root('apt install tmux')}; dann startet der Berater sich selbst darin.")
    if grund == "abgeschaltet":
        return ("WERKBANK_OHNE_TMUX ist gesetzt: Der Berater bleibt ohne tmux, und Cline kann ihn nicht von selbst "
                "wieder starten (Kit-BL-540).")
    return ""
