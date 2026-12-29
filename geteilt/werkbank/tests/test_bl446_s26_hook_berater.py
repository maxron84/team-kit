"""BL-446 (Skizze H, Welle S26): Läuft der Berater nicht, hält Cline die Nachricht an und nennt den Befehl.

WAS DER OWNER SAGTE (2026-12-13)
    „Wenn ich den Consultant in Cline anschreibe, können wir den command "python3 team/werkbank/werkbank.py
    consultant" automatisch starten falls ich ihn vergesse?“ Dann: „Negativ, das Terminalerlebnis soll bleiben wie es
    ist, nur die hook als Komfort.“ Gewählt: „B“, der Hook startet nichts, er hält die Nachricht an und nennt den
    Befehl.

GEPRÜFT
    Der Hook als Prozess, so wie Cline ihn ruft (JSON auf stdin, stdin zu, JSON auf stdout): mit einem Lauscher auf dem
    Port geht die Nachricht weiter, ohne ihn hält Cline an und zeigt den Satz. Der Installer legt ihn dreimal unter
    .clinerules/hooks/ ab, ausführbar, und lässt eine fremde Datei dieses Namens stehen.
"""
import json
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

import cline_hook
import consultant
import kitpfade

HOOK = Path(cline_hook.__file__)
WURZEL = Path(__file__).resolve().parents[3]
EREIGNISSE = ("TaskStart", "TaskResume", "UserPromptSubmit")
EINGABE = json.dumps({"taskId": "t1", "hookName": "UserPromptSubmit", "userPromptSubmit": {"prompt": "Weiter mit K2."}})


def _hook(port):
    umgebung = dict(os.environ, WERKBANK_BERATER_PORT=str(port))
    r = subprocess.run([sys.executable, str(HOOK)], input=EINGABE, capture_output=True, text=True, encoding="utf-8",
                       env=umgebung, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def _freier_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_mit_berater_geht_die_nachricht_weiter():
    with socket.socket() as lauscher:
        lauscher.bind(("127.0.0.1", 0))
        lauscher.listen()
        assert _hook(lauscher.getsockname()[1]) == {"cancel": False, "contextModification": "", "errorMessage": ""}


def test_ohne_berater_haelt_cline_an_und_nennt_den_befehl():
    assert _hook(_freier_port()) == {
        "cancel": True, "contextModification": "",
        "errorMessage": f"Der Berater läuft nicht. Starte ihn mit {kitpfade.PYTHON} team/werkbank/werkbank.py "
                        "consultant, dann schick die Nachricht noch einmal."}


def test_port_und_befehl_sind_die_des_beraters():
    assert cline_hook.PORT == consultant.PORT
    assert cline_hook.BEFEHL == f"{kitpfade.PYTHON} team/werkbank/werkbank.py consultant"


def test_der_installer_legt_die_hooks_ab_und_laesst_fremde_stehen(tmp_path):
    """Die Bash-Bahn wirklich gefahren: werkbank_hooks mit kopiere aus install.sh, einmal frisch, einmal im Update.
    Seit Welle S114 legt sie auch die drei Hooks fuer Windows ab (.ps1), ausser mit --nur-bash."""
    bash = WURZEL / "bash" / "install.sh"
    if not bash.is_file() or sys.platform == "win32":
        pytest.skip("Bash-Bahn des Installers nicht da")
    text = bash.read_text(encoding="utf-8")
    teile = []
    for kopf in ("\nwerkbank_hooks() {", "\nkopiere() {"):  # oberste Ebene: das Update hat ein eigenes kopiere
        anfang = text.index(kopf) + 1
        teile.append(text[anfang:text.index("\n}\n", anfang) + 3])
    kit = tmp_path / "kit"
    windows = HOOK.parent / "pwsh" / "cline_hook.ps1"
    (kit / "geteilt" / "werkbank" / "pwsh").mkdir(parents=True)
    (kit / "geteilt" / "werkbank" / "cline_hook.py").write_bytes(HOOK.read_bytes())
    (kit / "geteilt" / "werkbank" / "pwsh" / "cline_hook.ps1").write_bytes(windows.read_bytes())
    for bahn in ("", "bash"):
        ziel = tmp_path / f"projekt{bahn}"
        fremd = ziel / ".clinerules" / "hooks" / "TaskResume"
        fremd.parent.mkdir(parents=True)
        fremd.write_text("#!/bin/sh\necho eigener Hook\n", encoding="utf-8")
        skript = (f'gruen() {{ :; }}\ngelb() {{ printf "%s\\n" "$1"; }}\nKIT="{kit}"\nZIEL="{ziel}"\nFORCE=0\n'
                  f'GESCHRIEBEN=0\nUEBERSPRUNGEN=0\nNUR_BAHN="{bahn}"\n' + "".join(teile)
                  + "werkbank_hooks\nFORCE=1\nwerkbank_hooks\n")
        r = subprocess.run(["bash", "-c", skript], check=True, capture_output=True, text=True, encoding="utf-8")
        assert r.stdout.count("TaskResume liegt schon und ist nicht vom Kit") == 2, r.stdout
        for name in ("TaskStart", "UserPromptSubmit"):
            datei = fremd.with_name(name)
            assert datei.read_bytes() == HOOK.read_bytes(), name
            assert os.access(datei, os.X_OK), name
        assert fremd.read_text(encoding="utf-8") == "#!/bin/sh\necho eigener Hook\n"
        ps1 = {d.name: d.read_bytes() for d in fremd.parent.glob("*.ps1")}
        assert ps1 == ({} if bahn else {f"{name}.ps1": windows.read_bytes() for name in EREIGNISSE}), bahn


def test_der_hook_ist_im_kit_ausfuehrbar_und_beide_wege_rufen_ihn():
    if not (WURZEL / "bash" / "install.sh").is_file():
        pytest.skip("Kit-Ablage nicht da (Installation des Projekts)")
    modus = subprocess.run(["git", "-C", str(WURZEL), "ls-files", "-s", "geteilt/werkbank/cline_hook.py"],
                           capture_output=True, text=True).stdout.split()
    assert modus and modus[0] == "100755", modus
    text = (WURZEL / "bash" / "install.sh").read_text(encoding="utf-8")
    assert text.count("        werkbank_berater\n        werkbank_hooks\n") == 1, "Update"
    assert text.count("    werkbank_berater\n    werkbank_hooks\nfi\n") == 1, "frische Installation"
    for name in EREIGNISSE:
        assert name in text[text.index("werkbank_hooks() {"):], name


def test_das_howto_nennt_es():
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Howto liegt hier nicht (Installation des Projekts)")
    """Cline 4.1.28 zeigt den Grund eines Hooks nicht, nur „Aborted“ (im Feld gesehen); das Howto sagt, was das
    heißt."""
    assert ("„Hook: TaskStart“ (bei einer weiteren Nachricht „Hook: UserPromptSubmit“)\n   und darunter "
            "„Aborted“. Das heißt: Berater starten mit\n   `python3 team/werkbank/werkbank.py consultant`") in \
        howto.read_text(encoding="utf-8")
