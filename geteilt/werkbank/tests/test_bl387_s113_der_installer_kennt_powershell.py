"""Skizze H, Welle S113 (Kit-BL-387): Die Einrichtung kennt PowerShell als Sprache des Programms.

DER ANLASS
    Bis Welle S99 machte der Installer aus der Antwort „PowerShell“ still ein Projekt in Python, danach lehnte er sie ab:
    Das local kit konnte die Sprache noch nicht. Jetzt baut es sie (Wellen S110 bis S112).

GEPRUEFT
    (1) Jeder übliche Name führt zu stack = "pwsh", auf beiden Bahnen.
    (2) Eine Einrichtung legt die Brücke unter die Tests und Prüfer, Karten und Brücke unter team/werkbank; ein Test des
        Projekts ruft damit den Code auf. Ein Update nennt eine geänderte Brücke und legt sie neu ab. Wirklich gefahren,
        auf der Bahn der Maschine: Mit Git Bash dauerte dasselbe unter Windows sechs Minuten statt einer halben.
    (3) Ohne PowerShell ist die Einrichtung trotzdem fertig und sagt, was fehlt.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from test_bl685_s99_schneller_eingerichtet import INSTALLER, UMGEBUNG, _funktionen, _git, _lauf

import pwshteile

KIT = Path(__file__).resolve().parents[3]
PS1 = KIT / "pwsh" / "install.ps1"
QUELLE = Path(pwshteile.__file__).resolve().parent / "pwsh"
pytestmark = pytest.mark.skipif(not (INSTALLER.is_file() and PS1.is_file()), reason="die Installer liegen nur im Kit")
BASH = pytest.param("bash", marks=pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt"))
PWSH = pytest.param("pwsh", marks=pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh fehlt"))
ANTWORTEN = {"PowerShell": "pwsh", "powershell 7": "pwsh", "pwsh": "pwsh", "PS1": "pwsh", "Bash": "bash", "js": "js",
             "PHP": "php", "Dart": "flutter", "": "python", "Perl": ""}


@pytest.mark.parametrize("bahn", [BASH, PWSH])
def test_jeder_name_der_sprache_gilt(bahn, tmp_path):
    if bahn == "bash":
        code, aus = _lauf("bash", "-c", _funktionen("sprache_aus") + 'for w in "$@"; do echo "$(sprache_aus "$w")."; done',
                          "bash", *ANTWORTEN)
    else:
        text = PS1.read_text(encoding="utf-8-sig")
        funktion = re.search(r"^function Sprache-Aus\(.*?^\}\n", text, re.M | re.S).group(0)
        werte = ", ".join(f"'{w}'" for w in ANTWORTEN)
        (tmp_path / "frage.ps1").write_text(f"{funktion}foreach ($w in {werte}) {{ \"$(Sprache-Aus $w).\" }}\n",
                                            encoding="utf-8-sig")
        code, aus = _lauf("pwsh", "-NoProfile", "-File", tmp_path / "frage.ps1")
    assert code == 0 and aus.split("\n")[:-1] == [f"{s}." for s in ANTWORTEN.values()], aus


def _installiere(bahn, ziel, *schalter, **dazu):
    umgebung = {**UMGEBUNG, **dazu}
    if bahn == "bash":
        namen = {"-Lokal": "--lokal", "-Update": "--update", "-NurEine": "--nur-bash"}
        code, aus = _lauf("bash", INSTALLER, ziel, "--nicht-interaktiv", "--ohne-selbsttest",
                          *(namen[s] for s in schalter), env=umgebung)
    else:
        code, aus = _lauf("pwsh", "-NoProfile", "-File", PS1, ziel, "-NichtInteraktiv", "-OhneSelbsttest",
                          *(s.replace("-NurEine", "-NurPwsh") for s in schalter), env=umgebung)
    assert code == 0, aus[-3000:]
    return aus


def _projekt(ordner):
    ziel = ordner / "mein projekt"
    ziel.mkdir()
    _git(ziel, "init", "-q")
    return ziel


@pytest.mark.parametrize("bahn", [PWSH if os.name == "nt" else BASH])
def test_ein_projekt_in_powershell(bahn, tmp_path):
    ziel = _projekt(tmp_path)
    aus = _installiere(bahn, ziel, "-Lokal", "-NurEine", TEAM_INIT_SPRACHE="PowerShell", TEAM_INIT_ZWECK="Ein Fahrtenbuch.")
    assert "tests/pwshbruecke.py und pwshbruecke.ps1" in aus, aus[-3000:]
    assert 'stack = "pwsh"' in (ziel / "werkbank.toml").read_text(encoding="utf-8")
    for name in pwshteile.BRUECKE:
        assert (ziel / "tests" / name).read_bytes() == (QUELLE / name).read_bytes(), name
    assert {p.name for p in (ziel / "team" / "werkbank" / "pwsh").iterdir()} == {p.name for p in QUELLE.glob("*.p*")}
    assert (ziel / "team" / "werkbank" / "wissen" / "pwsh" / "index.md").is_file()
    briefing = (ziel / ".clinerules" / "consultant.md").read_text(encoding="utf-8")  # Welle S114: in seiner Shell
    probe, ende = (("$env:TEMP", '; "Exit $LASTEXITCODE"`') if bahn == "pwsh" else ("/tmp", '; echo "Exit $?"`'))
    assert f"unter `{probe}` zum Ausprobieren" in briefing and f"> notizen/antwort.json{ende}" in briefing, briefing
    assert "{{" not in briefing
    assert pwshteile.vorbereitung(ziel) == ("" if shutil.which("pwsh") else pwshteile.vorbereitung(ziel))

    if shutil.which("pwsh"):
        (ziel / "src" / "logik").mkdir(parents=True)
        (ziel / "src" / "logik" / "gruss.ps1").write_text(
            "Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n\n"
            'function Get-Gruss {\n    param([string]$Name)\n    return "Grüß dich, $Name"\n}\n', encoding="utf-8")
        (ziel / "tests" / "test_gruss.py").write_text(
            "from pwshbruecke import rufe\n\n\ndef test_gruss():\n"
            "    assert rufe('src/logik/gruss.ps1', 'Get-Gruss', 'Ada') == 'Grüß dich, Ada'\n", encoding="utf-8")
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=ziel,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=UMGEBUNG, timeout=120)
        assert r.returncode == 0 and "1 passed" in r.stdout, r.stdout + r.stderr

    _git(ziel, "add", "-A")
    _git(ziel, "commit", "-qm", "eingerichtet")
    (ziel / "tests" / "pwshbruecke.ps1").write_text("# meins\n", encoding="utf-8")
    aus = _installiere(bahn, ziel, "-Update")
    genannt = aus[aus.index("Im Projekt geaendert und ersetzt"):]
    assert re.search(r"^\s*(?:!|\[!\]) tests/pwshbruecke\.ps1$", genannt, re.M), genannt[:1500]
    assert (ziel / "tests" / "pwshbruecke.ps1").read_bytes() == (QUELLE / "pwshbruecke.ps1").read_bytes()
    assert 'stack = "pwsh"' in (ziel / "werkbank.toml").read_text(encoding="utf-8"), "gehört dem Projekt"


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
def test_ohne_powershell_sagt_er_was_fehlt(tmp_path):
    """Nur auf der Bahn bash: Der andere Installer läuft selbst in PowerShell."""
    (tmp_path / "werkbank.toml").write_text('[techstack]\nstack = "pwsh"\n', encoding="utf-8")
    rumpf = ("gruen() { echo \"$*\"; }\ngelb() { echo \"$*\"; }\nkopiere() { echo \"legt $2\"; }\n"
             "command() { [ \"$2\" != pwsh ] || [ \"$DA\" = 1 ]; }\n" + _funktionen("projekt_sprache", "werkbank_pwsh")
             + "KIT=/kit\nZIEL=\"$1\"\nTEST_ORDNER=pruefung/\nwerkbank_pwsh\n")
    for da in ("0", "1"):
        code, aus = _lauf("bash", "-c", rumpf, "bash", tmp_path, env={**UMGEBUNG, "DA": da})
        assert code == 0 and "legt pruefung/pwshbruecke.py\nlegt pruefung/pwshbruecke.ps1\n" in aus, aus
        assert ("PowerShell 7 fehlt" in aus) is (da == "0"), aus


def test_beide_fragen_nach_powershell():
    sh, ps1 = INSTALLER.read_text(encoding="utf-8"), PS1.read_text(encoding="utf-8-sig")
    for text in (sh, ps1):
        assert "python, bash, js, php, flutter oder powershell?" in text and "   powershell heisst: ein Programm" in text
        assert text.count("PowerShell 7 unter ") == 2, "die Vorgabe für die Zeile Technik und ein Beispiel"
    assert sh.count("\n        werkbank_pwsh\n") == sh.count("\n    werkbank_pwsh\n") == 1, "im Update und frisch"
    assert ps1.count("\n        Werkbank-Pwsh\n") == ps1.count("\n    Werkbank-Pwsh\n") == 1, "im Update und frisch"
