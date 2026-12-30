"""Kit-BL-387 (Skizze H, Welle S114): Der Berater kann unter Windows, was er unter Linux kann.

DIE LAGE
    Bis dahin lehnte er dort jeden Lauf ab („Selbst fahren gibt es nur unter Linux“), und Cline konnte ihn nicht wieder
    starten: Es ruft unter Windows <Ereignis>.ps1, und die legte das Kit nicht ab. Jetzt fährt er die Zeile aus stand in
    pwsh, und der Hook tippt seinen Befehl in das Terminal, in dem er zuletzt lief. tmux gibt es dort nicht; der Hook
    nimmt die Konsole, die hinter jedem Terminal steht. Es bleibt beim Wunsch des Owners aus Kit-BL-451: „Wie besprochen
    soll das Terminal Erlebnis das gleiche bleiben wie per Hand.“

WAS DER ERSTE LAUF ZEIGTE
    Der Hinweis an den Berater trug unter Windows nie die Meldung aus dem Terminal (Kit-BL-579): Jede Zeile endet dort
    mit einem Wagenrücklauf, und genommen wurde nur, was nach dem letzten steht, also nichts.

GEPRÜFT
    Überall: was der Hook mit der Konsole tut (eine Attrappe), was der Berater sich merkt und nach dem Leerlauf sagt, die
    Meldung mit den Zeilenenden von Windows, was die Installer ablegen. Unter Windows dazu mit echten Konsolen, deren
    Fenster verborgen ist: ein Terminal, der Berater als Attrappe, der Hook so, wie Cline 4.1.30 ihn ruft. Strg+C und den
    ganzen Weg mit dem Vermittler prüft test_bl463_s37_der_berater_faehrt.py, seit dieser Welle auch unter Windows.
"""
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import types
from pathlib import Path

import pytest

import aushaertung
import berater_terminal
import cline_hook
import consultant
import kitpfade
import terminal

WERKBANK = Path(consultant.__file__).resolve().parent
KIT = WERKBANK.parents[1]
HOOK = WERKBANK / "pwsh" / "cline_hook.ps1"
EREIGNISSE = ("TaskStart", "TaskResume", "UserPromptSubmit")
WINDOWS = pytest.mark.skipif(os.name != "nt", reason="die Konsole gibt es nur unter Windows")
OHNE_PWSH = shutil.which("pwsh") is None
WEITER = {"cancel": False, "contextModification": "", "errorMessage": ""}
ANGEHALTEN = {"cancel": True, "contextModification": "", "errorMessage": cline_hook.MELDUNG}


# --- der Hook und die Konsole, mit einer Attrappe ------------------------------------------------------------------

@pytest.fixture
def konsole(monkeypatch):
    """Der Hook glaubt, er liefe unter Windows; die Konsole schreibt nur auf, was er in sie tippt."""
    a = types.SimpleNamespace(getippt=[], offen={4711: 99}, kind=[], frei=None, kinder=None, tippen=None,
                              eigene_shell=lambda: (4711, 99))
    a.frei = lambda nummer, seit: a.offen.get(nummer) == seit and a.kind == []
    a.kinder = lambda nummer: a.kind if nummer in a.offen else None
    a.tippen = lambda nummer, text: a.getippt.append((nummer, text)) or True
    monkeypatch.setitem(sys.modules, "konsole", a)
    monkeypatch.setattr(cline_hook, "WINDOWS", True)
    return a


def _merkzettel(wurzel, text):
    datei = cline_hook.bereich_datei(wurzel)
    datei.parent.mkdir(parents=True, exist_ok=True)
    datei.write_text(text + "\n", encoding="utf-8")


def test_der_hook_tippt_nur_in_das_gemerkte_terminal(tmp_path, konsole):
    assert cline_hook.ziele(tmp_path) == [], "ohne Merkzettel rät er nicht"
    _merkzettel(tmp_path, "konsole 4711 99")
    assert cline_hook.ziele(tmp_path) == [("konsole 4711 99", 4711)]
    assert cline_hook.tippen("konsole 4711 99") is True
    assert konsole.getippt == [(4711, cline_hook.BEFEHL)]
    for was, text in (("ohne Terminal gestartet", cline_hook.OHNE_TMUX), ("ein Bereich von tmux", "%4"),
                      ("die Nummer trägt jetzt ein anderer", "konsole 4711 12"), ("das Terminal ist zu", "konsole 5 99")):
        _merkzettel(tmp_path, text)
        assert cline_hook.ziele(tmp_path) == [], was
    _merkzettel(tmp_path, "konsole 4711 99")
    konsole.kind = [12]
    assert cline_hook.ziele(tmp_path) == [], "in der Shell läuft gerade etwas"


def test_der_hook_wartet_auf_den_berater_oder_sein_ende(konsole, monkeypatch):
    monkeypatch.setattr(cline_hook, "ANLAUF_S", 0)
    monkeypatch.setattr(cline_hook, "berater_laeuft", lambda port: False)
    assert cline_hook.warten(9, 4711, time.monotonic() + 5) == "beendet", "der Befehl ging gleich wieder aus"
    konsole.kind = [12]
    assert cline_hook.warten(9, 4711, time.monotonic() + 0.3) == "laedt"


def test_der_berater_merkt_sich_seine_shell(tmp_path, konsole, monkeypatch):
    monkeypatch.setattr(berater_terminal, "_ein_terminal", lambda: True)
    assert berater_terminal.merken(tmp_path) == "konsole 4711 99" == cline_hook.gemerkt(tmp_path)
    monkeypatch.setattr(berater_terminal, "_ein_terminal", lambda: False)
    assert berater_terminal.merken(tmp_path) is None and cline_hook.gemerkt(tmp_path) == ""
    assert cline_hook.merkzettel(tmp_path) == cline_hook.OHNE_TMUX


@pytest.mark.parametrize("system, gemerkt, satz", [
    ("win32", "konsole 4711 99", "Deine nächste Nachricht in Cline startet ihn wieder; hält Cline sie an, starte ihn "
                                 "hier mit demselben Befehl."),
    ("win32", "", "Hier startet Cline ihn nicht von selbst: Starte ihn mit demselben Befehl, dann schick die Nachricht "
                  "noch einmal (Kit-BL-387)."),
    ("linux", "", "Ohne tmux startet Cline ihn nicht von selbst: Starte ihn hier mit demselben Befehl")])
def test_was_er_nach_dem_leerlauf_verspricht(tmp_path, monkeypatch, system, gemerkt, satz):
    class Halter:
        anfang, gestoppt = None, False

        def __init__(self, *_):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def abbruch(self):
            pass

    def leerlauf():
        raise consultant.Leerlauf("30 Minuten ohne Anfrage")

    monkeypatch.delenv("TMUX", raising=False)
    monkeypatch.setattr(consultant, "_Halter", Halter)
    monkeypatch.setattr(consultant, "PORT", 0)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "cline" / "globalState.json")
    monkeypatch.setattr(consultant.sys, "platform", system)
    monkeypatch.setattr(consultant.cline_hook, "gemerkt", lambda wurzel: gemerkt)
    code, meldung = consultant.lauf(tmp_path, warten=leerlauf)
    assert code == 0 and satz in meldung, meldung


# --- der Lauf -------------------------------------------------------------------------------------------------------

def test_die_meldung_mit_den_zeilenenden_von_windows():
    assert consultant.meldung_im_terminal("eins\r\nwerkbank: plan: rot\r\n") == "werkbank: plan: rot"
    assert consultant.meldung_im_terminal("Laden 10 %\rLaden 100 %\r\n") == "Laden 100 %"


@WINDOWS
@pytest.mark.parametrize("befehl, code, auf_stderr", [
    (f"& '{sys.executable}' -c 'import sys; sys.exit(41)'", 41, ""),
    (f"& '{sys.executable}' -c 'import sys; sys.exit(0)'", 0, ""),
    (r".\gibtesnicht.cmd plan", 127, r".\gibtesnicht.cmd"),
    (f"& '{sys.executable}' -c 'import sys; sys.exit(0)' && .\\gibtesnicht.cmd", 127, "gibtesnicht"),
    ("Remove-Item Env:GIBT_ES_NICHT -ErrorAction SilentlyContinue; exit 5", 5, ""),
    ("exit 6  # eine Bemerkung am Ende", 6, ""),
    ("throw 'Prüfung schlägt fehl'", 1, "Prüfung schlägt fehl")])
def test_der_exit_einer_zeile_in_pwsh(tmp_path, befehl, code, auf_stderr):
    r = subprocess.run(consultant.in_der_shell(befehl), cwd=tmp_path, capture_output=True, timeout=60)
    assert r.returncode == code, r
    assert auf_stderr in r.stderr.decode("utf-8"), r


@WINDOWS
def test_eine_zeile_mit_commit_wie_beim_buchen(git_repo):
    """Die Zeile des Closeouts mit Anführungszeichen, Klammern und Umlaut: Sie kommt heil bei git an."""
    (git_repo / "team-status.cmd").write_text("@echo %* > .budget-ledger\n", encoding="ascii")
    zeile = aushaertung.befehl_buchen(7, "produkt").replace("Kosten Kaskade 7", "Kosten für Kaskade 7")
    r = subprocess.run(consultant.in_der_shell(aushaertung.ohne_ende(zeile)), cwd=git_repo, capture_output=True,
                       timeout=60)
    log = subprocess.run(["git", "log", "-1", "--format=%s"], cwd=git_repo, capture_output=True).stdout.decode("utf-8")
    assert r.returncode == 0 and log.strip() == "chore(budget): Kosten für Kaskade 7 gebucht", (zeile, r)
    assert "--rollen-abschluss 7 produkt" in (git_repo / ".budget-ledger").read_text(encoding="ascii")


# --- der ganze Weg in einem echten Terminal ------------------------------------------------------------------------

BERATER = r'''
import os, socket, sys, time
from pathlib import Path
sys.path.append(%r)
import berater_terminal
berater_terminal.merken(Path(os.getcwd()))
art = Path("art.txt").read_text(encoding="utf-8")
if art == "aus":
    sys.exit(3)
lauscher = socket.socket()
lauscher.bind(("127.0.0.1", int(os.environ["WERKBANK_BERATER_PORT"])))
lauscher.listen()
while Path("art.txt").read_text(encoding="utf-8") == art:
    time.sleep(0.05)
'''


class _Terminal:
    """Ein Projekt wie nach install -Lokal und eine Shell darin, in ihrer eigenen Konsole; der Berater ist eine
    Attrappe: Er merkt sich sein Terminal, lauscht und geht aus, sobald in art.txt etwas anderes steht."""

    def __init__(self, basis, shell):
        import konsole
        self.konsole, self.projekt = konsole, basis / "Mein Projekt"
        werkbank = self.projekt / "team" / "werkbank"
        werkbank.mkdir(parents=True)
        for datei in WERKBANK.glob("*.py"):
            if datei.name in ("cline_hook.py", "konsole.py", "kitpfade.py"):
                shutil.copy(datei, werkbank / datei.name)
        (werkbank / "werkbank.py").write_text(BERATER % str(WERKBANK), encoding="utf-8")
        hooks = self.projekt / ".clinerules" / "hooks"
        hooks.mkdir(parents=True)
        shutil.copy(HOOK, hooks / "UserPromptSubmit.ps1")
        self.art("lauscht")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        self.umgebung = {k: v for k, v in os.environ.items() if k != "WERKBANK_NOTIZEN"}
        self.umgebung.update(WERKBANK_BERATER_PORT=str(port), WERKBANK_SPERRE=str(basis / "sperre.lock"))
        self.shell = subprocess.Popen(shell, cwd=self.projekt, env=self.umgebung, **terminal.verborgen())
        # Auf einem vollen Rechner ist die Shell schon da, ihre Konsole noch nicht: Dann käme nichts an (Kit-BL-745)
        self.warte(lambda: konsole.tippen(self.shell.pid, ""), 60)

    def art(self, art):
        (self.projekt / "art.txt").write_text(art, encoding="utf-8")

    def lauscht(self):
        return cline_hook.berater_laeuft(int(self.umgebung["WERKBANK_BERATER_PORT"]))

    def warte(self, bedingung, frist_s=20):
        ende = time.monotonic() + frist_s
        while not bedingung():
            assert time.monotonic() < ende, "die Frist ist um"
            time.sleep(0.05)

    def hook(self, *shell):
        """Der Hook, wie Cline ihn ruft: ohne eigenes Fenster, die Daten auf stdin; (Antwort, stderr)."""
        aufruf = [*(shell or ("pwsh", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass")), "-File",
                  str(self.projekt / ".clinerules" / "hooks" / "UserPromptSubmit.ps1")]
        r = subprocess.run(aufruf, input=json.dumps({"hookName": "UserPromptSubmit", "prompt": "ä"}).encode("utf-8"),
                           capture_output=True, cwd=self.projekt.parent, env=self.umgebung, timeout=60,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        assert r.returncode == 0, r
        return json.loads(r.stdout.decode("utf-8")), r.stderr.decode("utf-8")


@pytest.fixture
def fenster(tmp_path):
    offen = []

    def auf(*shell):
        offen.append(_Terminal(tmp_path, shell))
        return offen[-1]
    yield auf
    for t in offen:
        terminal.beenden(t.shell)


@WINDOWS
@pytest.mark.skipif(OHNE_PWSH, reason="pwsh fehlt")
def test_cline_startet_den_berater_in_seinem_terminal_wieder(fenster):
    t = fenster("pwsh", "-NoProfile", "-NoLogo")
    assert t.hook()[0] == ANGEHALTEN, "Er lief noch nie: Cline hält an, und niemand tippt irgendwohin"
    t.warte(lambda: t.konsole.kinder(t.shell.pid) == [])
    assert t.konsole.tippen(t.shell.pid, cline_hook.BEFEHL), "der Mensch startet ihn zum ersten Mal von Hand"
    t.warte(t.lauscht)
    gemerkt = f"konsole {t.shell.pid} {t.konsole.beginn(t.shell.pid)}"
    assert (t.projekt / "notizen" / "consultant" / "bereich").read_text(encoding="utf-8").strip() == gemerkt
    assert t.hook() == (WEITER, ""), "er läuft: nichts zu tun"

    t.art("lauscht wieder")  # er geht aus, etwa nach 30 Minuten ohne Anfrage; sein Terminal bleibt offen
    t.warte(lambda: t.konsole.kinder(t.shell.pid) == [])
    antwort, fehler = t.hook()
    assert antwort == WEITER and t.lauscht(), fehler
    assert fehler.strip() == f"[hook] Berater gestartet: {cline_hook.BEFEHL} in {gemerkt}"
    assert len(t.konsole.kinder(t.shell.pid)) == 1, "er läuft in seinem Terminal, nicht im Hintergrund"

    t.art("aus")  # er geht aus und beim nächsten Start gleich wieder, etwa weil ein Lauf das Modell hält
    t.warte(lambda: t.konsole.kinder(t.shell.pid) == [])
    assert t.hook()[0] == dict(ANGEHALTEN, errorMessage=cline_hook.MELDUNG_ENDE)

    t.konsole.tippen(t.shell.pid, 'python -c "import time; time.sleep(30)"')
    t.warte(lambda: t.konsole.kinder(t.shell.pid))
    assert t.hook()[0] == ANGEHALTEN, "in seinem Terminal arbeitet der Mensch gerade"
    terminal.beenden(t.shell)
    assert t.hook()[0] == ANGEHALTEN, "sein Terminal ist zu"


@WINDOWS
@pytest.mark.parametrize("shell", [("powershell", "-NoProfile", "-NoLogo"), ("cmd", "/k")], ids=["powershell", "cmd"])
def test_ohne_powershell_7(fenster, shell):
    """Das Terminal ist Windows PowerShell oder cmd, und auch Cline findet kein PowerShell 7."""
    t = fenster(*shell)
    t.warte(lambda: t.konsole.kinder(t.shell.pid) == [])
    assert t.konsole.tippen(t.shell.pid, cline_hook.BEFEHL)
    t.warte(t.lauscht)
    t.art("lauscht wieder")
    t.warte(lambda: t.konsole.kinder(t.shell.pid) == [])
    antwort, fehler = t.hook("powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass")
    assert antwort == WEITER and t.lauscht(), fehler


# --- was die Installer ablegen --------------------------------------------------------------------------------------

def test_der_hook_ist_ascii_und_vom_kit():
    text = HOOK.read_bytes().decode("ascii")  # Windows PowerShell läse Umlaute ohne BOM falsch
    assert "Kit-BL-446" in text, "daran erkennt der Installer seine eigene Datei"
    assert "Join-Path $PSScriptRoot '../../team/werkbank/cline_hook.py'" in text


def _funktion(text, kopf):
    anfang = text.index(kopf)
    return text[anfang:text.index("\n}\n", anfang) + 3]


@pytest.mark.skipif(not (KIT / "pwsh" / "install.ps1").is_file(), reason="Kit-Ablage nicht da (Installation des Projekts)")
@pytest.mark.skipif(OHNE_PWSH, reason="pwsh fehlt")
def test_die_pwsh_bahn_legt_die_hooks_ab_und_laesst_fremde_stehen(tmp_path):
    """Werkbank-Hooks und Kopiere aus install.ps1 wirklich gefahren, einmal frisch, einmal im Update."""
    text = (KIT / "pwsh" / "install.ps1").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    hooks = tmp_path / ".clinerules" / "hooks"
    hooks.mkdir(parents=True)
    fremd = hooks / "TaskResume.ps1"
    fremd.write_text("'eigener Hook'\n", encoding="utf-8")
    skript = tmp_path / "hooks.ps1"
    skript.write_text(f"$KIT = '{KIT}'\n$Ziel = '{tmp_path}'\n$Force = $false\n$Update = $false\n"
                      "$Geschrieben = 0\n$Uebersprungen = 0\n$Abweichend = @()\n"
                      "function Gruen($t) { }\nfunction Gelb($t) { $t }\n"
                      + _funktion(text, "function Kopiere {\n") + _funktion(text, "function Werkbank-Hooks {\n")
                      + "Werkbank-Hooks\n$Update = $true\nWerkbank-Hooks\n", encoding="utf-8-sig")
    r = subprocess.run(["pwsh", "-NoProfile", "-File", str(skript)], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120)
    assert r.returncode == 0 and not r.stderr, r
    assert r.stdout.count("TaskResume.ps1 liegt schon und ist nicht vom Kit") == 2, r.stdout
    assert fremd.read_text(encoding="utf-8") == "'eigener Hook'\n"
    for name in ("TaskStart.ps1", "UserPromptSubmit.ps1"):
        assert (hooks / name).read_bytes() == HOOK.read_bytes(), name
    ohne_endung = sorted(p.name for p in hooks.iterdir() if not p.suffix)
    assert ohne_endung == ([] if os.name == "nt" else sorted(EREIGNISSE)), "ausführbar macht sie nur Linux"
    assert all(os.access(hooks / name, os.X_OK) for name in ohne_endung)


def test_beide_wege_der_installer_rufen_es():
    if not (KIT / "pwsh" / "install.ps1").is_file():
        pytest.skip("Kit-Ablage nicht da (Installation des Projekts)")
    pwsh = (KIT / "pwsh" / "install.ps1").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    assert pwsh.count("        Werkbank-Berater\n        Werkbank-Hooks\n") == 1, "Update"
    assert pwsh.count("    Werkbank-Berater\n    Werkbank-Hooks\n}\n") == 1, "frische Installation"
    bash = _funktion((KIT / "bash" / "install.sh").read_text(encoding="utf-8"), "werkbank_hooks() {\n")
    assert re.search(r"for name in TaskStart TaskResume UserPromptSubmit TaskStart\.ps1 TaskResume\.ps1 "
                     r"UserPromptSubmit\.ps1; do", bash)
    werkzeuge = str(KIT / "geteilt" / "tools")
    sys.path.insert(0, werkzeuge)
    try:
        import kit_stand
    finally:
        sys.path.remove(werkzeuge)
    assert set(kit_stand.HOOKS) == {name + endung for name in EREIGNISSE for endung in ("", ".ps1")}


def test_der_befehl_ist_der_des_systems():
    assert cline_hook.BEFEHL == f"{kitpfade.PYTHON} team/werkbank/werkbank.py consultant"


# --- was der Leittext ihm vorschreibt ------------------------------------------------------------------------------

# Cline 4.1.30 fährt seine Befehle unter Windows in PowerShell. grep, sed, head und /tmp gibt es dort nicht, git überall,
# wo das Kit läuft. Der Leittext schrieb ihm fünfmal grep vor.
BRIEFING = KIT / "bootstrap" / "consultant.md"
NUR_UNIX = re.compile(r"`(?:grep|sed|awk|head|tail|cat|ls|rm|cp|mv|mkdir|touch|export|source|chmod|which|find)\b[^`]*`|/tmp")
SHELLS = [pytest.param(("bash", "-c"), marks=pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")),
          pytest.param(("pwsh", "-NoProfile", "-Command"), marks=pytest.mark.skipif(OHNE_PWSH, reason="pwsh fehlt"))]


@pytest.mark.skipif(not BRIEFING.is_file(), reason="Kit-Ablage nicht da (Installation des Projekts)")
def test_der_leittext_nennt_keinen_befehl_den_nur_unix_hat():
    assert NUR_UNIX.search("such mit `grep -n x`") and NUR_UNIX.search("unter `/tmp`")
    assert not NUR_UNIX.findall(BRIEFING.read_text(encoding="utf-8"))


@pytest.mark.skipif(not BRIEFING.is_file(), reason="Kit-Ablage nicht da (Installation des Projekts)")
@pytest.mark.parametrize("shell", SHELLS, ids=lambda s: s[0])
def test_die_suche_aus_dem_leittext_laeuft_in_jeder_shell(git_repo, shell):
    """Die drei Zeilen so, wie sie dastehen; gesucht wird auch ein Umlaut."""
    text = BRIEFING.read_text(encoding="utf-8")
    suchen = re.findall(r"`(git grep -[^`]* -- [^`]*)`", text)
    assert [s.split(" ")[2] for s in suchen] == ["-nE", "-ln", "-n"], suchen
    assert "'<Wort>|<Wort>'" in suchen[0], "ohne -E sucht git grep den Strich selbst (Welle S118)"
    (git_repo / "tests").mkdir(exist_ok=True)
    (git_repo / "tests" / "test_a.py").write_text("def test_a():\n    assert Prüfe-Alter(1)\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=git_repo, check=True)
    subprocess.run(["git", "commit", "-qm", "eins"], cwd=git_repo, check=True)
    (git_repo / "plan.md").write_text("# Plan\n\n## Stufe 1 — Alter\n- rechnet\nText\n", encoding="utf-8")
    treffer = []
    for zeile in suchen:
        for name, wert in (("<Wort>|<Wort>", "Gibt-Es-Nicht|Prüfe-Alter"), ("<Datei>", "tests/test_a.py"),
                           ("<Name>", "Prüfe-Alter"), ("{{TEST_ORDNER}}", "tests"), ("<plan>", "plan.md")):
            zeile = zeile.replace(name, wert)
        r = subprocess.run([*shell, zeile], cwd=git_repo, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        assert r.returncode == 0 and not r.stderr, (zeile, r)
        treffer.append(r.stdout.replace("\r\n", "\n"))
    assert treffer == ["tests/test_a.py:2:    assert Prüfe-Alter(1)\n", "tests/test_a.py\n",
                       "plan.md:3:## Stufe 1 — Alter\nplan.md:4:- rechnet\n"]


def test_ein_ordner_zum_ausprobieren_heisst_wie_im_system():
    assert kitpfade.WEGWERF == ("$env:TEMP" if os.name == "nt" else "/tmp")


@pytest.mark.skipif(not (KIT / "pwsh" / "install.ps1").is_file(), reason="Kit-Ablage nicht da (Installation des Projekts)")
def test_beide_installer_fuellen_dasselbe():
    """Je Bahn dieselben zwei Werte in install.sh (an zwei Stellen: frisch und Update) und install.ps1."""
    sh = (KIT / "bash" / "install.sh").read_text(encoding="utf-8")
    ps1 = (KIT / "pwsh" / "install.ps1").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    assert sh.count('("{{TEMP}}", "$env:TEMP" if bahn_endung == ".cmd" else "/tmp"),') == 2
    assert sh.count("(\"{{ENDE}}\", '; \"Exit $LASTEXITCODE\"' if bahn_endung == \".cmd\"\n"
                    "                          else '; echo \"Exit $?\"'),") == 2
    pwsh, bash = ps1[ps1.index("        $script:Werte['{{RUF}}']     = '.\\'"):].split("    } else {\n", 1)
    for teil, probe, ende in ((pwsh, "$env:TEMP", '; "Exit $LASTEXITCODE"'), (bash, "/tmp", '; echo "Exit $?"')):
        teil = teil.split("\n}\n", 1)[0]
        assert teil.count(f"$script:Werte['{{{{TEMP}}}}']    = '{probe}'") == 1, teil
        assert teil.count(f"$script:Werte['{{{{ENDE}}}}']    = '{ende}'") == 1, teil
