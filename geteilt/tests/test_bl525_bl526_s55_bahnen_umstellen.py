#!/usr/bin/env python3
"""Welle S55 (Kit-BL-525, Kit-BL-526): die Bahnen eines Projekts, beim Installieren gesagt und per Update umgestellt.

Der Owner am 2026-12-20, als er in zwei Feldern des local kit unter Linux je 27 Dateien der pwsh-Bahn fand: „Moment
mal, aus welchem Grund wurden hier bei beiden Feldprojekten die pwsh Bahn je mitinstalliert?“ Ohne Schalter legt der
Installer beide Bahnen ab (BL-119), und die Anleitung des local kit nannte `--nur-bash` nicht. Dann: „Und dann das
installer und update kit dringend updaten.“ und „Noch besser wäre per Update die Möglichkeit zu haben, auch
nachträglich anzupassen, also bash, pwsh oder beides.“

(1) Kit-BL-525: Die Anleitung des local kit installiert mit `--nur-bash`, und der Installer nennt am Ende die Bahnen,
    die liegen, samt dem Weg zum Umstellen.
(2) Kit-BL-526: `--update --nur-bash` bzw. `--nur-pwsh` stellt ein bestehendes Projekt um. Entfernt wird nur, was
    unveraendert aus dem Kit daliegt (`kit_stand.py unveraendert`, erhoben VOR dem Neuschreiben von team/.kit-stand),
    dazu die Konfiguration der Bahn, wenn Git sie sauber fuehrt; alles andere bleibt und wird genannt (Lehre BL-12).
    `--update --beide-bahnen` holt die Bahn samt Konfiguration aus den Werten des Projekts zurueck.

Die pwsh-Haelfte (install.ps1) ist blind geschrieben; hier steht sie am Quelltext, der Lauf in
plans/windows-nachweis.md.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]


def _projekt(tmp_path, *schalter):
    h5a._nur_im_kit()
    tmp_path.mkdir(parents=True, exist_ok=True)
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, *schalter)
    assert rc == 0, aus
    return ziel, aus


def _update(ziel, *schalter):
    rc, aus = h5a._installiere(ziel, "--update", *schalter)
    assert rc == 0, aus
    return aus


def _commit_alles(ziel, nachricht):
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", nachricht)


def _commit_vorschlag(ziel, nachricht):
    """Wie der Mensch nach dem Update: genau die Pfade aus .git/team-commit-pfade."""
    pfade = f"--pathspec-from-file={ziel / '.git' / 'team-commit-pfade'}"
    h5a._git(ziel, "add", "--pathspec-file-nul", pfade)
    h5a._git(ziel, "commit", "-qm", nachricht, "--pathspec-file-nul", pfade)
    assert h5a._git(ziel, "status", "--short") == "", "nach dem Commit-Vorschlag ist der Baum leer"


def _bahnen(ziel):
    namen = {p.name for p in ziel.iterdir()}
    kern = {p.name for p in (ziel / "team").iterdir()}
    return {"ps1": sorted(n for n in namen if n.endswith((".ps1", ".cmd")) and n != "team.config.ps1"),
            "sh": sorted(n for n in namen if n.endswith(".sh") and n != "team.config.sh"),
            "kern_pwsh": sorted(kern & {"lib.psm1", "redteam.ps1"}),
            "kern_bash": sorted(kern & {"lib.sh", "redteam.sh"}),
            "konfig_ps1": (ziel / "team.config.ps1").is_file(), "konfig_sh": (ziel / "team.config.sh").is_file()}


def _kit_entrypoints(bahn):
    if bahn == "bash":
        return sorted(p.name for p in (WURZEL / "bash" / "entry").glob("*.sh") if p.name != "team.config.sh")
    return sorted(p.name for p in (WURZEL / "pwsh" / "entry").iterdir()
                  if p.suffix in (".ps1", ".cmd") and p.name != "team.config.ps1")


# --- Kit-BL-525: was installiert ist, sagt der Installer; das local kit nimmt nur bash ------------------------------

def test_der_installer_nennt_die_bahnen(tmp_path):
    ziel, aus = _projekt(tmp_path)
    assert "  Bahnen: bash und pwsh. Umstellen: bash " in aus and "--update" in aus, aus[-1500:]
    assert "    mit --nur-bash, --nur-pwsh oder --beide-bahnen (Kit-BL-526)" in aus
    nur, aus_nur = _projekt(tmp_path / "zwei", "--nur-bash")
    assert "  Bahnen: bash. Umstellen: " in aus_nur and _bahnen(nur)["ps1"] == []


def test_das_local_kit_installiert_nur_die_bash_bahn():
    for rel, zeile in (("doku/howto-lokal-mit-cline.md", "bash ~/Projects/team-kit/bash/install.sh ~/Projects/NAME "
                        "--lokal --nur-bash"),
                       ("README.md", "bash ~/Projects/team-kit/bash/install.sh ~/Projects/mein-projekt --lokal "
                        "--nur-bash")):
        pfad = WURZEL / rel
        if not pfad.is_file():
            pytest.skip(f"{rel} liegt nur im Kit")
        assert zeile in pfad.read_text(encoding="utf-8"), rel
    # Kit-BL-527 (Welle S55), der Owner zu den Antworten fuer den Installer: „Sowas muss im howto ausreichend
    # verständlich und ausführlich mit Beispielen hinterlegt sein!“
    howto = " ".join((WURZEL / "doku" / "howto-lokal-mit-cline.md").read_text(encoding="utf-8").split())
    # Welle S56 (Kit-BL-531): Mit --lokal fragt der Installer nur noch vier Fragen; die Saetze zu den neun Fragen
    # und zum uebersprungenen Pruefbefehl sind dort ersetzt.
    for satz in ("Mit `--lokal` (unter Windows `-Lokal`) fragt der Installer nur, was du entscheidest. Enter nimmt den "
                 "Vorschlag in [Klammern].",
                 "Im local kit laufen die Tests immer mit pytest, auch wenn dein Programm in Bash geschrieben ist.",
                 "| ein Programm in Python, das seine Daten in einer Datenbank hält | `Python 3 unter src/, Datenbank "
                 "mit sqlite3, Tests mit pytest` |",
                 "| ein Werkzeug in Bash für das Terminal | `Bash 5 unter src/, Tests mit pytest` |",
                 "| Auslieferung | Keine: läuft aus dem Ordner im Terminal, nur CLI. |",
                 "Hast du beim Zweck nur Enter gedrückt, steht dort ein `TODO`; der Installer sagt es dir am Ende.",
                 # Kit-BL-528 (Welle S55), der Owner: „Das hier muss klar ausgewiesen werden für beide, nur bash und
                 # nur pwsh, das howto ist für Linux und Windows!“
                 "pwsh -File $HOME\\Projects\\team-kit\\pwsh\\install.ps1 $HOME\\Projects\\NAME -Lokal -NurPwsh",
                 "pwsh -File $HOME\\Projects\\team-kit\\pwsh\\install.ps1 $HOME\\Projects\\NAME -Update;",
                 "| nur Linux (Bash) | `--nur-bash` | `-NurBash` |",
                 "| nur Windows (PowerShell) | `--nur-pwsh` | `-NurPwsh` |",
                 "| beide | `--beide-bahnen` | `-BeideBahnen` |",
                 # Seit den Wellen S110 bis S114 baut es auch dort.
                 "**Unter Windows geht es wie unter Linux** (`BL-387`, Welle S114), mit vier"):
        assert satz in howto, satz


# --- Kit-BL-526: per Update umstellen ---------------------------------------------------------------------------

def test_das_update_stellt_auf_bash_um_und_holt_pwsh_zurueck(tmp_path):
    ziel, _ = _projekt(tmp_path)
    _commit_alles(ziel, "beide Bahnen")
    aus = _update(ziel, "--nur-bash")
    b = _bahnen(ziel)
    assert (b["ps1"], b["kern_pwsh"], b["konfig_ps1"]) == ([], [], False), b
    assert (b["sh"], b["kern_bash"], b["konfig_sh"]) == (_kit_entrypoints("bash"), ["lib.sh", "redteam.sh"], True)
    assert "Bahn abgewaehlt: nur noch die bash-Bahn (Kit-BL-526)" in aus and "Geblieben" not in aus, aus[-3000:]
    assert "    · team.config.ps1" in aus and "  Bahnen: bash. Umstellen: " in aus
    _commit_vorschlag(ziel, "nur bash")
    aus = _update(ziel, "--beide-bahnen")
    b = _bahnen(ziel)
    assert (b["ps1"], b["kern_pwsh"], b["konfig_ps1"]) == (_kit_entrypoints("pwsh"), ["lib.psm1", "redteam.ps1"],
                                                          True), b
    konfig = (ziel / "team.config.ps1").read_text(encoding="utf-8-sig")
    assert "{{" not in konfig and "TEAM_PROJEKT' 'projekt'" in konfig, "aus den Werten des Projekts"
    assert "  Bahnen: bash und pwsh. Umstellen: " in aus
    _commit_vorschlag(ziel, "beide Bahnen wieder")


def test_eine_geaenderte_datei_der_bahn_bleibt(tmp_path):
    ziel, _ = _projekt(tmp_path)
    with open(ziel / "ralph.ps1", "a", encoding="utf-8") as f:
        f.write("# eine Zeile des Projekts\n")
    _commit_alles(ziel, "beide Bahnen, ralph.ps1 angepasst")
    aus = _update(ziel, "--nur-bash")
    b = _bahnen(ziel)
    assert b["ps1"] == ["ralph.ps1"] and b["kern_pwsh"] == [] and not b["konfig_ps1"], b
    assert "  ! Geblieben, weil geaendert oder nicht sauber in Git (Lehre BL-12):\n    · ralph.ps1\n" in aus, \
        aus[-3000:]
    assert 'rm ralph.ps1\n' in aus and "# eine Zeile des Projekts" in (ziel / "ralph.ps1").read_text(encoding="utf-8")


def test_eine_konfiguration_ausserhalb_von_git_bleibt(tmp_path):
    """Frisch installiert und noch nicht committet: Die Kit-Dateien der Bahn liegen unveraendert da und gehen, die
    Konfiguration aus den Antworten des Menschen bleibt, weil Git sie nicht zurueckholen koennte."""
    ziel, _ = _projekt(tmp_path)
    aus = _update(ziel, "--nur-bash")
    b = _bahnen(ziel)
    assert b["ps1"] == [] and b["konfig_ps1"], b
    assert "  ! Geblieben, weil geaendert oder nicht sauber in Git (Lehre BL-12):\n    · team.config.ps1\n" in aus


@pytest.mark.parametrize("vorher", ["beide", "nur-pwsh"])
def test_nur_pwsh_entfernt_die_bash_bahn(tmp_path, vorher):
    ziel, _ = _projekt(tmp_path, *(["--nur-pwsh"] if vorher == "nur-pwsh" else []))
    _commit_alles(ziel, "installiert")
    if vorher == "nur-pwsh":  # der Wechsel ganz: von pwsh auf bash und wieder auf pwsh
        _update(ziel, "--nur-bash")
        assert _bahnen(ziel)["sh"] == _kit_entrypoints("bash") and _bahnen(ziel)["ps1"] == []
        _commit_vorschlag(ziel, "nur bash")
    aus = _update(ziel, "--nur-pwsh")
    b = _bahnen(ziel)
    assert (b["sh"], b["kern_bash"], b["konfig_sh"]) == ([], [], False), b
    assert b["ps1"] == _kit_entrypoints("pwsh") and b["konfig_ps1"], b
    assert "Bahn abgewaehlt: nur noch die pwsh-Bahn (Kit-BL-526)" in aus
    _commit_vorschlag(ziel, "nur pwsh")


def test_ohne_schalter_bleiben_beide_bahnen(tmp_path):
    ziel, _ = _projekt(tmp_path)
    _commit_alles(ziel, "beide Bahnen")
    aus = _update(ziel)
    b = _bahnen(ziel)
    assert b["ps1"] == _kit_entrypoints("pwsh") and b["sh"] == _kit_entrypoints("bash"), b
    assert "Bahn abgewaehlt" not in aus and "  Bahnen: bash und pwsh. Umstellen: " in aus


# --- das Werkzeug und die pwsh-Haelfte ---------------------------------------------------------------------------

def test_kit_stand_nennt_nur_unveraenderte_dateien(tmp_path):
    werkzeug = WURZEL / "geteilt" / "tools" / "kit_stand.py"
    if not werkzeug.is_file():
        werkzeug = WURZEL / "team" / "tools" / "kit_stand.py"
    (tmp_path / "team").mkdir()
    for name, text in (("a.ps1", "eins\n"), ("b.ps1", "zwei\n")):
        (tmp_path / name).write_text(text, encoding="utf-8")
    zeilen = [f"{hashlib.sha256(t.encode()).hexdigest()}  {n}" for n, t in (("a.ps1", "eins\n"), ("b.ps1", "alt\n"),
                                                                            ("c.ps1", "drei\n"))]
    (tmp_path / "team" / ".kit-stand").write_text("# Liste\n" + "\n".join(zeilen) + "\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(werkzeug), "unveraendert", "--ziel", str(tmp_path), "a.ps1", "b.ps1",
                        "c.ps1", "d.ps1"], capture_output=True, text=True, encoding="utf-8")
    assert (r.returncode, r.stdout) == (0, "a.ps1\n"), "b geaendert, c fehlt, d steht nicht in der Liste"
    (tmp_path / "team" / ".kit-stand").unlink()
    r = subprocess.run([sys.executable, str(werkzeug), "unveraendert", "--ziel", str(tmp_path), "a.ps1"],
                       capture_output=True, text=True, encoding="utf-8")
    assert (r.returncode, r.stdout) == (3, ""), "ohne Liste weiss es nichts, und dann wird nichts entfernt"


def test_beide_installer_tragen_die_umstellung():
    quellen = {}
    for rel in ("bash/install.sh", "pwsh/install.ps1"):
        pfad = WURZEL / rel
        if not pfad.is_file():
            pytest.skip(f"{rel} liegt nur im Kit")
        quellen[rel] = pfad.read_text(encoding="utf-8-sig")
    sh, ps = quellen["bash/install.sh"], quellen["pwsh/install.ps1"]
    for marke in ("unveraendert --ziel", "Bahn abgewaehlt: nur noch die", "(Kit-BL-526)", "Geblieben, weil geaendert",
                  "ls-files --error-unmatch", "diff --quiet HEAD"):
        assert marke in sh and marke in ps, marke
    assert "UNVERAENDERT_VORHER=" in sh and "$unveraendertVorher = @(" in ps, "vor dem Neuschreiben erhoben"
    assert sh.index("UNVERAENDERT_VORHER=") < sh.index('"$STAND_TOOL" schreiben --ziel')
    assert ps.index("$unveraendertVorher = @(") < ps.index("& $standPy $standTool schreiben --ziel")
    assert "bahnen_satz  # Kit-BL-525" in sh and "Sage-Bahnen  # Kit-BL-525" in ps
