"""Welle S99 (Kit-BL-685, Kit-BL-700 bis 702): Einrichten und Update sind schneller und sagen, was wirklich ist.

DER ANLASS
    Ein Update dauerte im Feld 259 s, 254 davon für die Tests des Kits, und in einem Projekt in Python bedienten sie
    ein halbes Dutzend echter Apps in Flutter. Dazu, gefunden bei der Durchsicht für Kit-BL-687:

GEPRÜFT
    BL-685: Der Installer nennt den Tests die Sprache des Projekts; die Programme der anderen fehlen ihnen dann, und wer
        sie braucht, setzt sich aus.
    BL-702: Ohne Flutter, Node oder PHP war der Selbsttest rot, weil 25 Tests sie brauchten und es nicht sagten.
    BL-700: Die Liste der Kit-Dateien ist vollständig: Was der Mensch an einer davon ändert, sichert und nennt das
        Update. Was das Kit nicht mehr hat, nennt es ebenfalls. Ein zweiter Lauf der Einrichtung vergisst nichts.
    BL-701: team-init.sh beantwortet die Fragen nicht mehr selbst; eine unbekannte Sprache wird nicht still zu Python;
        ein Ordner in einem fremden Repository wird abgelehnt; ein falscher Zielpfad steht in der Meldung.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import conftest
import dartteile

KIT = Path(__file__).resolve().parents[3]
INSTALLER, STAND = KIT / "bash" / "install.sh", KIT / "geteilt" / "tools" / "kit_stand.py"
pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
NUR_IM_KIT = pytest.mark.skipif(not INSTALLER.is_file(), reason="install.sh liegt nur im Kit")
UMGEBUNG = {k: v for k, v in os.environ.items() if not k.startswith(("TEAM_", "CLAUDE", "WERKBANK_", "OPENROUTER"))}


def _lauf(*befehl, **weiter):
    # Eine Einrichtung in Git Bash braucht auf einem vollen Rechner über fünf Minuten (Kit-BL-745)
    weiter = {"stdin": subprocess.DEVNULL, "env": UMGEBUNG, "timeout": 1200, **weiter}
    if "input" in weiter:  # als Bytes: Unter Windows käme \n als \r\n an, und Enter wäre kein leerer Text mehr
        weiter.pop("stdin")
        weiter["input"] = weiter["input"].encode("utf-8")
    r = subprocess.run([str(b) for b in befehl], capture_output=True, check=False, **weiter)
    aus = (r.stdout + r.stderr).decode("utf-8", "replace").replace("\r\n", "\n")
    return r.returncode, re.sub(r"\x1b\[[0-9;]*m", "", aus)


def _git(ziel, *worte):
    code, aus = _lauf("git", "-C", ziel, "-c", "user.name=T", "-c", "user.email=t@example.invalid", *worte)
    assert code == 0, aus
    return aus


def _installiere(ziel, *schalter, **weiter):
    return _lauf("bash", INSTALLER, ziel, "--nicht-interaktiv", "--ohne-selbsttest", *schalter, **weiter)


def _funktionen(*namen):
    text = INSTALLER.read_text(encoding="utf-8")
    return "".join(re.search(rf"^{n}\(\) \{{.*?^\}}\n", text, re.M | re.S).group(0) for n in namen)


# --- BL-685: nur die Tests der eigenen Sprache ------------------------------------------------------------------------

@pytest.fixture
def maschine(monkeypatch):
    """Eine Maschine, auf der alles da ist; je Sprache, was die Tests davon noch finden."""
    monkeypatch.setattr(dartteile, "flutter_ordner", lambda: Path("/opt/flutter"))
    monkeypatch.setenv("KIT_FREMDES_FLUTTER", "von vorher")

    def finden(sprache):
        which = conftest._ohne_fremde_werkzeuge(sprache, which=lambda cmd, *_, **__: f"/usr/bin/{cmd}")
        da = {p for p in ("flutter", "dart", "node", "php", "mariadbd", "pwsh", "bash", "git") if which(p)}
        return da, os.environ.get("KIT_FREMDES_FLUTTER")
    return finden


FREMD = str(Path("/opt/flutter"))


@pytest.mark.parametrize("sprache, da, fremd", [
    ("python", {"bash", "git"}, FREMD), ("bash", {"bash", "git"}, FREMD),
    ("js", {"node", "bash", "git"}, FREMD), ("php", {"php", "mariadbd", "bash", "git"}, FREMD),
    ("flutter", {"flutter", "dart", "bash", "git"}, None), ("pwsh", {"pwsh", "bash", "git"}, FREMD),
    ("", {"flutter", "dart", "node", "php", "mariadbd", "pwsh", "bash", "git"}, None),
    ("cobol", {"flutter", "dart", "node", "php", "mariadbd", "pwsh", "bash", "git"}, None)])
def test_den_tests_fehlt_was_das_projekt_nicht_braucht(maschine, sprache, da, fremd):
    assert maschine(sprache) == (da, fremd)


def test_das_fremde_flutter_gilt_als_nicht_da_eine_attrappe_schon(tmp_path, monkeypatch):
    for name in ("echt", "attrappe"):
        (tmp_path / name / "bin" / "cache" / "dart-sdk").mkdir(parents=True)
    monkeypatch.setenv("FLUTTER_ROOT", str(tmp_path / "echt"))
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "heim")
    monkeypatch.setattr(shutil, "which", lambda *_, **__: None)
    monkeypatch.delenv("KIT_FREMDES_FLUTTER", raising=False)
    assert dartteile.flutter_ordner() == tmp_path / "echt"
    monkeypatch.setenv("KIT_FREMDES_FLUTTER", str(tmp_path / "echt"))
    assert dartteile.flutter_ordner() is None
    monkeypatch.setenv("FLUTTER_ROOT", str(tmp_path / "attrappe"))
    assert dartteile.flutter_ordner() == tmp_path / "attrappe"


@NUR_IM_KIT
@pytest.mark.parametrize("toml, sprache", [('[techstack]\nstack = "js"\n', "js"), ('  stack="flutter" # App\n', "flutter"),
                                           ("[techstack]\n", ""), (None, "")])
def test_der_installer_nennt_den_tests_die_sprache(tmp_path, toml, sprache):
    (tmp_path / "team" / "werkbank" / "tests").mkdir(parents=True)
    if toml is not None:
        (tmp_path / "werkbank.toml").write_text(toml, encoding="utf-8")
    (tmp_path / "py").write_text('#!/bin/sh\n[ "$1" = -c ] && exit 1\necho "Sprache <$WERKBANK_TESTS_SPRACHE> 3 passed"\n',
                                 encoding="utf-8")
    (tmp_path / "py").chmod(0o755)
    skript = (f"set -euo pipefail\nZIEL='{tmp_path}'\nKIT=/kein-kit\nFEHLER=0\ngruen() {{ echo \"$*\"; }}\n"
              "rot() { echo \"$*\"; }\n" + _funktionen("projekt_sprache", "werkbank_selbsttest", "werkbank_mitschnitt",
                                                       "suite_mitschnitt", "verteilt_ordner", "verteilt_schalter")
              + f"werkbank_selbsttest '{tmp_path / 'py'}' -m pytest\necho \"danach <${{WERKBANK_TESTS_SPRACHE:-}}>\"\n")
    code, aus = _lauf("bash", "-c", skript)
    assert code == 0 and f"Sprache <{sprache}> 3 passed" in aus, aus
    assert "Suite der Werkbank grün (3 passed)" in aus and aus.endswith("danach <>\n"), aus


# --- BL-701: was der Installer sagt und fragt -------------------------------------------------------------------------

@NUR_IM_KIT
@pytest.mark.parametrize("antwort, sprache", [
    ("Python", "python"), ("python3", "python"), ("", "python"), ("Bash 5", "bash"), ("shell", "bash"), ("JS", "js"),
    ("JavaScript", "js"), ("html", "js"), ("PHP 8", "php"), ("Dart", "flutter"), ("Flutter", "flutter"),
    ("TypeScript", ""), ("fluter", ""), ("PowerShell", "pwsh"), ("Java", "")])
def test_welche_sprache_gemeint_ist(antwort, sprache):
    code, aus = _lauf("bash", "-c", _funktionen("sprache_aus") + 'sprache_aus "$1"', "bash", antwort)
    assert code == 0 and aus == sprache


@NUR_IM_KIT
def test_eine_unbekannte_sprache_fragt_er_noch_einmal():
    rumpf = ("gelb() { echo \"$*\"; }\n" + _funktionen("sprache_aus", "sprache_klaeren")
             + 'SPRACHE="$1"; sprache_klaeren; echo "gilt: $SPRACHE"')
    code, aus = _lauf("bash", "-c", "set -euo pipefail\nINTERAKTIV=1\n" + rumpf, "bash", "Java",
                      input="cobol\nFlutter\n")
    assert code == 0 and aus.endswith("gilt: flutter\n"), aus
    assert ("„Java“ baut das local kit noch nicht. Es kann: Python, Bash, JavaScript, PHP, Flutter (Dart) und PowerShell."
            in aus)
    code, aus = _lauf("bash", "-c", "set -euo pipefail\nINTERAKTIV=1\n" + rumpf, "bash", "Rust", input="")
    assert code == 0 and aus.endswith("gilt: python\n"), "am Ende der Eingabe die Vorgabe, keine Schleife: " + aus
    code, aus = _lauf("bash", "-c", "set -euo pipefail\nINTERAKTIV=0\n" + rumpf, "bash", "Rust")
    assert code == 2 and "„Rust“" in aus and "gilt" not in aus, aus


@NUR_IM_KIT
def test_die_fragen_des_installers_beantwortet_der_mensch(tmp_path):
    """team-init.sh las die Orte des Kits aus der Standardeingabe, und der Installer erbte den Rest als Antworten."""
    (tmp_path / "kit" / "bash").mkdir(parents=True)
    (tmp_path / "kit" / "bash" / "install.sh").write_text('read -r antwort\necho "Projektname: $antwort für $1"\n',
                                                          encoding="utf-8")
    code, aus = _lauf("bash", KIT / "bash" / "scripts" / "team-init.sh", "mein-ordner", input="Einkaufszettel\n",
                      env={**UMGEBUNG, "TEAM_KIT_PFAD": str(tmp_path / "kit")})
    assert code == 0 and aus == "Projektname: Einkaufszettel für mein-ordner\n", aus


@NUR_IM_KIT
def test_wohin_er_nicht_einrichtet(tmp_path):
    code, aus = _installiere(tmp_path / "gibt-es-nicht")
    assert code == 2 and f"Zielpfad existiert nicht: {tmp_path / 'gibt-es-nicht'}\n" in aus, aus
    _git(tmp_path, "init", "-q")
    (tmp_path / "unter" / "ordner").mkdir(parents=True)
    code, aus = _installiere(tmp_path / "unter" / "ordner")
    assert code == 2 and f"nur ein Ordner in einem anderen Repository: {tmp_path.as_posix()}\n" in aus, aus
    assert sorted(p.name for p in (tmp_path / "unter" / "ordner").iterdir()) == [], "nichts angelegt"


@NUR_IM_KIT
def test_strg_c_im_selbsttest_beendet_nur_ihn(tmp_path):
    """Kopiert ist da schon alles: Die Zeilen für den Commit kommen trotzdem, und nichts gilt als rot."""
    (tmp_path / "team" / "werkbank" / "tests").mkdir(parents=True)
    (tmp_path / "py").write_text('#!/bin/sh\n[ "$1" = -c ] && exit 1\nkill -INT 0\nsleep 5\n', encoding="utf-8")
    (tmp_path / "py").chmod(0o755)
    text = INSTALLER.read_text(encoding="utf-8")
    skript = (f"set -euo pipefail\nZIEL='{tmp_path}'\nKIT=/kein-kit\nFEHLER=0\nABGEBROCHEN=0\n"
              "gruen() { echo \"$*\"; }\nrot() { echo \"$*\"; }\ngelb() { echo \"$*\"; }\n"
              + re.search(r"^selbsttest_beginnt\(\).*$", text, re.M).group(0) + "\n"
              + _funktionen("selbsttest_zu_ende", "projekt_sprache", "werkbank_selbsttest", "werkbank_mitschnitt",
                            "suite_mitschnitt", "verteilt_ordner", "verteilt_schalter")
              + f"selbsttest_beginnt\nwerkbank_selbsttest '{tmp_path / 'py'}' -m pytest\nselbsttest_zu_ende\n"
                "echo \"weiter mit $FEHLER\"\n")
    code, aus = _lauf("bash", "-c", skript, start_new_session=True, timeout=20)
    assert code == 0 and "Selbsttest abgebrochen" in aus and aus.endswith("weiter mit 130\n"), aus
    assert "NICHT grün" not in aus, aus
    assert text.count("selbsttest_beginnt\n") == text.count("selbsttest_zu_ende\n") == 2, "Einrichtung und Update"


# --- BL-731: ein Protokoll im Temp-Ordner bleibt nur, wenn es jemand braucht --------------------------------------------

@NUR_IM_KIT
@pytest.mark.parametrize("ende, bleibt", [("echo '3 passed'", 0), ("echo '1 failed'; exit 1", 1), ("kill -INT 0; sleep 5", 0)])
def test_das_protokoll_bleibt_nur_wenn_etwas_rot_ist(tmp_path, ende, bleibt):
    """Welle S106: Jedes Update ließ zwei liegen, unter Windows für immer."""
    (tmp_path / "team" / "werkbank" / "tests").mkdir(parents=True)
    (tmp_path / "temp").mkdir()
    (tmp_path / "py").write_text(f'#!/bin/sh\n[ "$1" = -c ] && exit 1\n{ende}\n', encoding="utf-8")
    (tmp_path / "py").chmod(0o755)
    text = INSTALLER.read_text(encoding="utf-8")
    skript = (f"set -euo pipefail\nexport TMPDIR='{tmp_path / 'temp'}'\nZIEL='{tmp_path}'\nKIT=/kein-kit\nFEHLER=0\n"
              "ABGEBROCHEN=0\ngruen() { echo \"$*\"; }\nrot() { echo \"$*\"; }\ngelb() { echo \"$*\"; }\n"
              + re.search(r"^selbsttest_beginnt\(\).*$", text, re.M).group(0) + "\n"
              + _funktionen("selbsttest_zu_ende", "projekt_sprache", "werkbank_selbsttest", "werkbank_mitschnitt",
                            "suite_mitschnitt", "verteilt_ordner", "verteilt_schalter")
              + f"selbsttest_beginnt\nwerkbank_selbsttest '{tmp_path / 'py'}' -m pytest\nselbsttest_zu_ende\n")
    code, aus = _lauf("bash", "-c", skript, start_new_session=True, timeout=20)
    liegt = [p.name for p in (tmp_path / "temp").glob("team-werkbank-pytest.*")]
    assert code == 0 and len(liegt) == bleibt and (not bleibt or liegt[0] in aus), (aus, liegt)
    gruen = len(re.findall(r'\[ok\] (?:Suite der Werkbank|Regressionstests) gruen.*\n +Remove-Item -LiteralPath \$log',
                           (KIT / "pwsh" / "install.ps1").read_text(encoding="utf-8-sig")))
    assert text.count('rm -f "$log"') == text.count('rm -f "$UPDATE_LOG"') == text.count('rm -f "$INIT_LOG"') == 2 and gruen == 3


# --- BL-700: die Liste der Kit-Dateien --------------------------------------------------------------------------------

def _liste(ziel):
    zeilen = (ziel / "team" / ".kit-stand").read_text(encoding="utf-8").split("\n")
    return dict(reversed(z.split("  ", 1)) for z in zeilen if z and not z.startswith("#"))


@NUR_IM_KIT
def test_die_liste_kennt_jede_datei_des_kits_und_vergisst_keine_aenderung(tmp_path):
    ziel = tmp_path / "projekt"
    ziel.mkdir()
    _git(ziel, "init", "-q")
    umgebung = {**UMGEBUNG, "TEAM_INIT_SPRACHE": "js", "TEAM_INIT_ZWECK": "Ein Spiel."}
    code, aus = _installiere(ziel, "--lokal", "--nur-bash", env=umgebung)
    assert code == 0, aus
    assert "Claude-CLI" not in aus and "Auth-Konfiguration" not in aus, "beides braucht das local kit nicht"
    liste = _liste(ziel)
    da = {p.relative_to(ziel).as_posix() for ordner in ("team", ".clinerules/hooks", "tests")
          for p in (ziel / ordner).rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    fehlt = {p for p in da - set(liste) if not p.startswith(("team/.kit-", "team/tests/projekt/"))}
    assert not fehlt, f"kopiert, aber nicht in team/.kit-stand: {sorted(fehlt)[:12]}"
    assert {"tests/jsbruecke.py", ".clinerules/hooks/TaskStart", "team/werkbank/pytest_plugin/kit_verteilt.py",
            "team/werkbank/js/jsbruecke.mjs"} <= set(liste)
    assert "tests/phpbruecke.py" not in liste

    # Der Mensch ändert zwei Dateien des Kits. Ein zweiter Lauf der Einrichtung macht sie nicht zum Original.
    (ziel / "tests" / "jsbruecke.py").write_text("# meins\n", encoding="utf-8")
    (ziel / "ralph.sh").write_text("# auch meins\n", encoding="utf-8")
    code, aus = _installiere(ziel, "--lokal", "--nur-bash", env=umgebung)
    assert code == 0 and _liste(ziel) == liste, aus

    # Eine Datei aus einer früheren Fassung des Kits: Jedes Update nennt sie, keines löscht sie.
    alt = "team/werkbank/tests/test_bl1_gab_es_einmal.py"
    (ziel / alt).write_text("def test_alt():\n    assert False\n", encoding="utf-8")
    with open(ziel / "team" / ".kit-stand", "a", encoding="utf-8") as fh:
        fh.write(f"{hashlib.sha256((ziel / alt).read_bytes()).hexdigest()}  {alt}\n")
    _git(ziel, "add", "-A")
    _git(ziel, "commit", "-qm", "stand")
    code, aus = _installiere(ziel, "--update")
    assert code == 0, aus
    genannt = aus[aus.index("Im Projekt geaendert und ersetzt"):]
    assert "\n  ! ralph.sh\n" in genannt and "\n  ! tests/jsbruecke.py\n" in genannt, aus
    sicherung = next((ziel / "backups").glob("update-*"))
    assert (sicherung / "tests" / "jsbruecke.py").read_text(encoding="utf-8") == "# meins\n"
    assert (ziel / "tests" / "jsbruecke.py").read_text(encoding="utf-8") != "# meins\n"
    assert f"heute nicht mehr dabei; du kannst sie löschen:\n      {alt}\n" in aus and (ziel / alt).is_file(), aus
    assert "Erst committen, dann weiterarbeiten" in aus and "Guard-Verletzung" not in aus, aus
    assert _lauf(sys.executable, STAND, "weggefallen", "--ziel", ziel, "--kit", KIT) == (0, f"{alt}\n"), "auch beim nächsten"
    assert _lauf(sys.executable, STAND, "pruefen", "--ziel", ziel, "--kit", KIT) == (0, ""), "danach ist nichts geändert"


# --- BL-703: die Hälfte für Windows ------------------------------------------------------------------------------------

def test_die_werkbank_schreibt_utf_8_auch_wo_die_maschine_anders_schreibt(tmp_path):
    """Unter Windows schreibt Python in eine Pipe cp1252; programmstufe.py, der Vermittler und Cline lesen UTF-8."""
    _git(tmp_path, "init", "-q")
    werkbank = Path(dartteile.__file__).resolve().parent / "werkbank.py"
    r = subprocess.run([sys.executable, "-B", str(werkbank), "stand"], cwd=tmp_path, capture_output=True, check=False,
                       stdin=subprocess.DEVNULL, timeout=60, env={**UMGEBUNG, "PYTHONIOENCODING": "cp1252"})
    aus = r.stdout.decode("utf-8") + r.stderr.decode("utf-8")
    assert "Nächster Schritt" in aus, aus
