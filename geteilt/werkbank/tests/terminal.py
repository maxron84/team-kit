"""Ein Programm in seinem eigenen Terminal, und Strg+C wie vom Menschen: an alles, was darin läuft (Welle S114,
Kit-BL-387). Unter Linux ist das eine eigene Sitzung, unter Windows eine eigene Konsole mit verborgenem Fenster."""
import os
import signal
import subprocess
import sys

# Von Git Bash erbt unter Windows jeder Prozess, dass Strg+C nichts tut (Kit-BL-353); im Terminal des Menschen wirkt es.
MIT_STRG_C = ("import ctypes, runpy, sys; ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False); "
              "sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")
# Wer das Ereignis schickt, hängt selbst an der Konsole und bekäme es auch.
SCHICKE = ("import ctypes, sys; kern = ctypes.windll.kernel32; kern.SetConsoleCtrlHandler(None, True); "
           "sys.exit(0 if kern.AttachConsole(int(sys.argv[1])) and kern.GenerateConsoleCtrlEvent(0, 0) else 1)")


def verborgen():
    """Die Angaben für subprocess.Popen: eine eigene Konsole, ihr Fenster ist nicht zu sehen (nur Windows)."""
    start = subprocess.STARTUPINFO()
    start.dwFlags |= subprocess.STARTF_USESHOWWINDOW  # wShowWindow bleibt 0, SW_HIDE
    return {"creationflags": subprocess.CREATE_NEW_CONSOLE, "startupinfo": start}


def starten(skript, *argumente, **weiter):
    """Startet das Skript mit Python in einem eigenen Terminal; weiter wie bei subprocess.Popen."""
    befehl = [str(skript), *map(str, argumente)]
    if os.name == "posix":
        return subprocess.Popen([sys.executable, *befehl], start_new_session=True, **weiter)
    return subprocess.Popen([sys.executable, "-c", MIT_STRG_C, *befehl], **verborgen(), **weiter)


def strg_c(prozess):
    """Strg+C im Terminal von prozess: an ihn und an alles, was er dort gestartet hat."""
    if os.name == "posix":
        os.killpg(prozess.pid, signal.SIGINT)
    else:
        subprocess.run([sys.executable, "-c", SCHICKE, str(prozess.pid)], check=True, timeout=20,
                       creationflags=subprocess.DETACHED_PROCESS)


def beenden(prozess):
    """Räumt weg, was noch läuft: den Prozess und seine Kinder."""
    if prozess.poll() is not None:
        return
    if os.name == "posix":
        os.killpg(prozess.pid, signal.SIGKILL)
    else:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(prozess.pid)], capture_output=True)
    prozess.wait(20)
