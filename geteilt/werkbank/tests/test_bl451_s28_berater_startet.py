"""BL-451 (Skizze H, Welle S28): Läuft der Berater nicht, tippt der Hook für Cline den Befehl in das Terminal des
Projekts, wie der Mensch es von Hand täte, und wartet, bis der Berater lauscht.

WAS DER OWNER SAGTE (2026-12-13, mitten in Kaskade 3)
    „Ich brauche doch einen automatischen Consultant Start über Cline Hook, es ist nervig ohne.“ und „Wie besprochen
    soll das Terminal Erlebnis das gleiche bleiben wie per Hand.“ Sein Terminal in VSCodium läuft in tmux.

GEPRÜFT
    Der Hook als Prozess, so wie Cline ihn ruft, aus .clinerules/hooks/ eines Projekts: mit einer Attrappe von tmux
    (welche Bereiche es gibt, was getippt wird) und einer Attrappe der Shell, die auf das getippte Enter den Befehl
    startet; wo tmux da ist, dazu mit einem eigenen tmux-Server samt Bildschirm (einem pty), nie mit dem der
    Maschine.
"""
import json
import os
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import pytest

import cline_hook

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="tmux und /proc gibt es unter Windows nicht")

HOOK = Path(cline_hook.__file__)
WURZEL = Path(__file__).resolve().parents[3]
# Welle S59 (Kit-BL-540): dazu die Sitzung; der Hook tippt nur noch in die Sitzung des Beraters (berater-projekt) oder
# in den Bereich, den er sich gemerkt hat.
FELDER = ("id", "pid", "befehl", "modus", "tot", "angehaengt", "fenster", "aktiv", "ort", "sitzung")

TMUX_ATTRAPPE = r'''
import json, os, signal, sys
from pathlib import Path
k = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
args = sys.argv[2:]
with open(k["log"], "a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\n")
if args[:1] == ["list-panes"]:
    for b in k["bereiche"]:
        print("\t".join(str(b[f]) for f in %r))
    sys.exit(0)
if args[:1] == ["send-keys"]:
    if args[-1] == "Enter":
        for b in k["bereiche"]:
            if b["id"] == args[args.index("-t") + 1]:
                os.kill(int(b["pid"]), signal.SIGUSR1)
    sys.exit(0)
sys.exit(1)
''' % (FELDER,)

# Die Shell eines Bereichs: Auf SIGUSR1 (das Enter der Attrappe) startet sie den Befehl als Kind, je nach Art einen
# Berater, der lauscht, einen, der noch lädt, oder keinen (er ging gleich wieder aus); "belegt" hat schon ein Kind.
SHELL_ATTRAPPE = r'''
import signal, subprocess, sys, time
art, port = sys.argv[1], int(sys.argv[2])
KIND = {"lauscher": "import socket, time\ns = socket.socket()\n"
                    "s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n"
                    "s.bind(('127.0.0.1', %d)); s.listen(); time.sleep(60)" % port,
        "laedt": "import time; time.sleep(60)", "belegt": "import time; time.sleep(60)"}
kinder = []
def los(sig, rahmen):
    if art in ("lauscher", "laedt"):
        kinder.append(subprocess.Popen([sys.executable, "-c", KIND[art]]))
signal.signal(signal.SIGUSR1, los)
if art == "belegt":
    kinder.append(subprocess.Popen([sys.executable, "-c", KIND[art]]))
print("bereit", flush=True)
ende = time.monotonic() + 60
while time.monotonic() < ende:
    time.sleep(0.05)
'''

ATTRAPPE_DES_BERATERS = ("import os, socket, time\n"
                         "s = socket.socket()\n"
                         "s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n"
                         "s.bind(('127.0.0.1', int(os.environ['WERKBANK_BERATER_PORT'])))\n"
                         "s.listen()\n"
                         "print('Attrappe des Beraters lauscht', flush=True)\n"
                         "time.sleep(60)\n")


def _freier_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _projekt(basis, werkbank=True):
    """Ein Projekt wie nach install --lokal: der Hook unter .clinerules/hooks/, die Werkbank unter team/werkbank/
    (hier eine Attrappe des Beraters, die auf WERKBANK_BERATER_PORT lauscht)."""
    projekt = basis / "projekt"
    hook = projekt / ".clinerules" / "hooks" / "UserPromptSubmit"
    hook.parent.mkdir(parents=True)
    hook.write_bytes(HOOK.read_bytes())
    hook.chmod(0o755)
    if werkbank:
        (projekt / "team" / "werkbank").mkdir(parents=True)
        (projekt / "team" / "werkbank" / "werkbank.py").write_text(ATTRAPPE_DES_BERATERS, encoding="utf-8")
    return projekt


def _hook(projekt, umgebung):
    """Der Hook so, wie Cline ihn ruft: die Datei selbst, JSON auf stdin, stdin zu; liefert (Antwort, stderr, s)."""
    beginn = time.monotonic()
    r = subprocess.run([str(projekt / ".clinerules" / "hooks" / "UserPromptSubmit")],
                       input=json.dumps({"hookName": "UserPromptSubmit", "workspaceRoots": [str(projekt)]}),
                       capture_output=True, text=True, encoding="utf-8", env=umgebung, timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout), r.stderr, time.monotonic() - beginn


class _Attrappen:
    """tmux und die Shells seiner Bereiche als Attrappen; räumt am Ende jede Shell samt Kindern weg."""

    def __init__(self, basis):
        self.basis = basis
        self.port = _freier_port()
        self.log = basis / "tmux.log"
        self.konfig = basis / "tmux.json"
        (basis / "tmux_attrappe.py").write_text(TMUX_ATTRAPPE, encoding="utf-8")
        (basis / "shell_attrappe.py").write_text(SHELL_ATTRAPPE, encoding="utf-8")
        self.shells = []

    def shell(self, art):
        p = subprocess.Popen([sys.executable, str(self.basis / "shell_attrappe.py"), art, str(self.port)],
                             stdout=subprocess.PIPE, text=True, start_new_session=True)
        assert p.stdout.readline().strip() == "bereit"
        self.shells.append(p)
        return p.pid

    def bereiche(self, *bereiche):
        self.konfig.write_text(json.dumps({"log": str(self.log), "bereiche": list(bereiche)}), encoding="utf-8")

    def umgebung(self, **mehr):
        tmux = shlex.join([sys.executable, str(self.basis / "tmux_attrappe.py"), str(self.konfig)])
        return dict(os.environ, WERKBANK_TMUX=tmux, WERKBANK_BERATER_PORT=str(self.port), **mehr)

    def getippt(self):
        if not self.log.is_file():
            return []
        aufrufe = [json.loads(z) for z in self.log.read_text(encoding="utf-8").splitlines()]
        return [a for a in aufrufe if a[:1] == ["send-keys"]]

    def weg(self):
        for p in self.shells:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            p.wait(timeout=10)


@pytest.fixture
def attrappen(tmp_path):
    a = _Attrappen(tmp_path)
    yield a
    a.weg()


def _bereich(nr, pid, ort, **anders):
    b = {"id": f"%{nr}", "pid": pid, "befehl": "bash", "modus": 0, "tot": 0, "angehaengt": 1, "fenster": 1,
         "aktiv": 1, "ort": str(ort), "sitzung": "berater-projekt"}
    b.update(anders)
    return b


def test_laeuft_der_berater_fragt_der_hook_tmux_nicht(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(1, attrappen.shell("lauscher"), projekt))
    with socket.socket() as lauscher:
        lauscher.bind(("127.0.0.1", attrappen.port))
        lauscher.listen()
        antwort, _, _ = _hook(projekt, attrappen.umgebung())
    assert antwort == {"cancel": False, "contextModification": "", "errorMessage": ""}
    assert not attrappen.log.exists()


def test_ein_freier_bereich_bekommt_den_befehl_wie_von_hand(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(1, attrappen.shell("lauscher"), projekt))
    antwort, fehler, dauer = _hook(projekt, attrappen.umgebung())
    assert antwort == {"cancel": False, "contextModification": "", "errorMessage": ""}, fehler
    assert attrappen.getippt() == [["send-keys", "-t", "%1", "-l", "python3 team/werkbank/werkbank.py consultant"],
                                   ["send-keys", "-t", "%1", "Enter"]]
    assert "in tmux %1" in fehler and dauer < 15


@pytest.mark.parametrize("anders", [
    {"ort": "anderswo"}, {"modus": 1}, {"tot": 1}, {"angehaengt": 0}, {"fenster": 0}, {"befehl": "python3"},
    {"art": "belegt"}], ids=["anderer Ordner", "Kopiermodus", "tot", "an keinem Bildschirm", "Fenster verdeckt",
                             "Programm im Vordergrund", "Shell mit Kind"])
def test_nur_in_eine_freie_sichtbare_shell_im_projekt(tmp_path, attrappen, anders):
    projekt = _projekt(tmp_path)
    anders = dict(anders)
    pid = attrappen.shell(anders.pop("art", "lauscher"))
    ort = projekt
    if anders.pop("ort", None) == "anderswo":
        ort = tmp_path / "anderswo"
        ort.mkdir()
    attrappen.bereiche(_bereich(1, pid, ort, **anders))
    antwort, fehler, _ = _hook(projekt, attrappen.umgebung())
    assert antwort == {"cancel": True, "contextModification": "", "errorMessage": cline_hook.MELDUNG}, fehler
    assert attrappen.getippt() == []


def test_der_aktive_bereich_zuerst(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(1, attrappen.shell("laedt"), projekt, aktiv=0),
                       _bereich(2, attrappen.shell("lauscher"), projekt))
    antwort, fehler, _ = _hook(projekt, attrappen.umgebung())
    assert antwort["cancel"] is False, fehler
    assert [a[2] for a in attrappen.getippt()] == ["%2", "%2"]


def test_geht_der_befehl_gleich_wieder_aus_haelt_cline_an(tmp_path, attrappen):
    """Etwa weil ein Lauf die Sperre von LM Studio hält: Der Grund steht im Terminal, wie von Hand."""
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(1, attrappen.shell("beendet"), projekt))
    antwort, fehler, dauer = _hook(projekt, attrappen.umgebung())
    assert antwort == {"cancel": True, "contextModification": "", "errorMessage": cline_hook.MELDUNG_ENDE}, fehler
    assert len(attrappen.getippt()) == 2 and dauer < 10


def test_laedt_er_nach_der_frist_noch_geht_die_nachricht_weiter(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(1, attrappen.shell("laedt"), projekt))
    antwort, fehler, dauer = _hook(projekt, attrappen.umgebung(WERKBANK_HOOK_WARTEN_S="2"))
    assert antwort == {"cancel": False, "contextModification": "", "errorMessage": ""}, fehler
    assert 2 <= dauer < 10


def test_ohne_werkbank_im_projekt_tippt_er_nichts(tmp_path, attrappen):
    projekt = _projekt(tmp_path, werkbank=False)
    attrappen.bereiche(_bereich(1, attrappen.shell("lauscher"), projekt))
    antwort, _, _ = _hook(projekt, attrappen.umgebung())
    assert antwort["errorMessage"] == cline_hook.MELDUNG and attrappen.getippt() == []


def test_zwei_hooks_zugleich_tippen_einmal(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(1, attrappen.shell("lauscher"), projekt))
    umgebung = attrappen.umgebung(WERKBANK_SPERRE=str(tmp_path / "sperre.lock"))
    antworten = []
    faeden = [threading.Thread(target=lambda: antworten.append(_hook(projekt, umgebung)[0])) for _ in range(2)]
    for f in faeden:
        f.start()
    for f in faeden:
        f.join()
    assert [a["cancel"] for a in antworten] == [False, False]
    assert len(attrappen.getippt()) == 2  # einmal der Befehl, einmal Enter


def test_kein_test_erreicht_das_tmux_der_maschine():
    """Die conftest lässt WERKBANK_TMUX ins Leere zeigen und nimmt TMUX weg (Welle S28)."""
    assert "kein-tmux-im-test" in os.environ["WERKBANK_TMUX"] and "TMUX" not in os.environ


# Mit dem echten tmux: ein eigener Server (eigener Socket, ohne Konfiguration), ein Client an einem pty als Bildschirm.

def _echtes_tmux(projekt, port, sitzung=None):
    """Startet einen eigenen tmux-Server mit einer Sitzung im Projekt (bash ohne rc; Vorgabe: die Sitzung des Beraters,
    Welle S59) und hängt einen Client an ein pty; liefert (tmux-Aufruf, Umgebung, Aufräumer)."""
    sitzung = sitzung or cline_hook.sitzung(projekt)
    ordner = tempfile.mkdtemp(prefix="wbt-", dir="/tmp" if os.path.isdir("/tmp") else None)  # Socket: kurzer Pfad
    tmux = ["tmux", "-S", os.path.join(ordner, "s"), "-f", "/dev/null"]
    umgebung = {k: v for k, v in os.environ.items() if k != "TMUX"}
    umgebung.update(WERKBANK_BERATER_PORT=str(port), HOME=str(projekt.parent))
    subprocess.run(tmux + ["new-session", "-d", "-s", sitzung, "-x", "100", "-y", "20", "-c", str(projekt),
                           "bash --norc --noprofile"], env=umgebung, check=True, timeout=20)
    import pty
    herr, knecht = pty.openpty()
    client = subprocess.Popen(tmux + ["attach", "-t", sitzung], stdin=knecht, stdout=knecht, stderr=knecht,
                              env=dict(umgebung, TERM="xterm"), start_new_session=True)
    os.close(knecht)

    def leeren():
        try:
            while os.read(herr, 65536):
                pass
        except OSError:
            pass

    threading.Thread(target=leeren, daemon=True).start()

    def weg():
        subprocess.run(tmux + ["kill-server"], env=umgebung, capture_output=True, timeout=20)
        try:
            client.wait(timeout=10)
        finally:
            os.close(herr)
            shutil.rmtree(ordner, ignore_errors=True)

    ende = time.monotonic() + 10
    while time.monotonic() < ende:
        r = subprocess.run(tmux + ["list-panes", "-a", "-F", "#{session_attached}"], env=umgebung,
                           capture_output=True, text=True)
        if r.stdout.strip() == "1":
            break
        time.sleep(0.1)
    else:
        weg()
        pytest.fail("Der Client hängt nicht an der Sitzung")
    return tmux, umgebung, weg


def _bildschirm(tmux, umgebung, sitzung="berater-projekt"):
    return subprocess.run(tmux + ["capture-pane", "-p", "-t", sitzung], env=umgebung, capture_output=True,
                          text=True).stdout


@pytest.mark.skipif(shutil.which("tmux") is None, reason="tmux fehlt")
def test_mit_echtem_tmux_tippt_der_hook_wie_von_hand(tmp_path):
    projekt = _projekt(tmp_path)
    port = _freier_port()
    tmux, umgebung, weg = _echtes_tmux(projekt, port)
    try:
        antwort, fehler, _ = _hook(projekt, dict(umgebung, WERKBANK_TMUX=shlex.join(tmux),
                                                 WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
        assert antwort == {"cancel": False, "contextModification": "", "errorMessage": ""}, fehler
        time.sleep(0.3)
        bild = _bildschirm(tmux, umgebung)
        assert "python3 team/werkbank/werkbank.py consultant" in bild and "Attrappe des Beraters lauscht" in bild, bild
    finally:
        weg()


@pytest.mark.skipif(shutil.which("tmux") is None, reason="tmux fehlt")
def test_mit_echtem_tmux_bleibt_ein_belegtes_terminal_unberuehrt(tmp_path):
    projekt = _projekt(tmp_path)
    tmux, umgebung, weg = _echtes_tmux(projekt, _freier_port())
    try:
        subprocess.run(tmux + ["send-keys", "-t", "berater-projekt", "sleep 30", "Enter"], env=umgebung, check=True)
        time.sleep(0.5)
        antwort, fehler, _ = _hook(projekt, dict(umgebung, WERKBANK_TMUX=shlex.join(tmux),
                                                 WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
        assert antwort["cancel"] is True and antwort["errorMessage"] == cline_hook.MELDUNG, fehler
        assert "consultant" not in _bildschirm(tmux, umgebung)
    finally:
        weg()


def test_das_howto_nennt_es():
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Howto liegt hier nicht (Installation des Projekts)")
    text = " ".join(howto.read_text(encoding="utf-8").split())
    # Welle S59 (Kit-BL-540): Cline tippt nur ins Terminal des Beraters, das von selbst in tmux zieht
    assert "Cline tippt den Befehl selbst in das Terminal des Beraters" in text
    assert "In ein anderes Terminal tippt Cline nie." in text
