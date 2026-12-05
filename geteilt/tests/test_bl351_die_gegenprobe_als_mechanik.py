#!/usr/bin/env python3
"""BL-351, die Mechanik: Das Kit faehrt Franks Reproducer gegen den Stand
OHNE seinen Fix.

WAS IM FELD PASSIERT IST (`Feld H`, 2026-10-28, dritte Kaskade)
    Ein Fund behauptete, `git check-ignore` erkenne einen Ordner mit dem
    Muster `/ordner/*` nicht — korrekt als "nicht ausgefuehrt" gekennzeichnet.
    Frank stellte den Pruefpfad des Plans um und schrieb einen Test. Die
    Gegenprobe im Closeout: Der Test war schon VOR dem Fix gruen, die
    Behauptung falsch. Franks Regel ("Ohne meinen Fix muss dieser Test rot
    werden — geprueft, nicht vermutet") stand nur im Prompt;
    `team_reproducer_liegt_vor` prueft, ob die Datei existiert.

WAS GEBAUT IST (Entscheid des Owners: 2026-12-04 die Mechanik, 2026-12-05
der Befehl)
    `team/tools/gegenprobe.py` faehrt den Reproducer mit `TEAM_EINZELTEST`
    zweimal, je in einem eigenen Arbeitsbaum: mit dem Fix muss er gruen sein,
    ohne ihn rot. Gruen ohne Fix: der Fund geht an den Menschen (Exit 46, der
    Ausgang aus BL-372), Franks Commits bleiben. Leer: keine Gegenprobe, und
    Frank sagt es. Der Installer belegt den Wert vor, wenn der Smoke-Test
    pytest faehrt.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import (entrypoint_pfad, kit_pfad, kopiere_team_namensraum,  # noqa: E402
                      werkzeug_wert)

GEGENPROBE = kit_pfad("tools", "gegenprobe.py")
for _tools in (Path(__file__).resolve().parents[2] / "geteilt" / "tools",
               kit_pfad("tools")):
    if _tools.is_dir():
        sys.path.insert(0, str(_tools))
        break

WURZEL = Path(__file__).resolve().parents[2]
LF = b"\n"
# Ein "Test" als Python-Skript: Exit 0 = gruen. Laeuft ueberall, ohne pytest.
TEST_ROT_OHNE_FIX = ("import sys\nsys.path.insert(0, 'src')\nimport app\n"
                     "sys.exit(0 if app.ton() == 1 else 1)\n")
TEST_GRUEN_OHNE_FIX = ("import sys\nsys.path.insert(0, 'src')\nimport app\n"
                       "sys.exit(0 if app.ton() in (0, 1) else 1)\n")
BEFEHL = '"' + sys.executable + '" {datei}'


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          check=True).stdout.strip()


def _repo(tmp_path, test_text, committen=True, vorher=None):
    """Ein Repo mit Start-Commit (`ton()` gibt 0) und Fix-Commit (`ton()`
    gibt 1) samt Reproducer. Rueckgabe: (repo, start)."""
    repo = tmp_path / "repo"
    (repo / "src").mkdir(parents=True)
    (repo / "tests").mkdir()
    (repo / "src" / "app.py").write_bytes(b"def ton():" + LF + b"    return 0" + LF)
    if vorher is not None:
        (repo / "tests" / "test_hm7.py").write_text(vorher, encoding="utf-8")
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"],
                   ["config", "core.autocrlf", "false"], ["add", "-A"],
                   ["commit", "-qm", "start"]):
        _git(repo, *befehl)
    start = _git(repo, "rev-parse", "HEAD")
    (repo / "src" / "app.py").write_bytes(b"def ton():" + LF + b"    return 1" + LF)
    (repo / "tests" / "test_hm7.py").write_text(test_text, encoding="utf-8")
    if committen:
        _git(repo, "add", "-A")
    else:
        _git(repo, "add", "src/app.py")
    _git(repo, "commit", "-qm", "fix(uat): der Ton (HM-7)")
    return repo, start


def _probe(repo, start, befehl=BEFEHL, frist="120", datei="tests/test_hm7.py"):
    return subprocess.run([sys.executable, str(GEGENPROBE), "pruefen",
                           "--datei", datei, "--start", start,
                           "--befehl", befehl, "--frist", frist],
                          cwd=repo, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)


# --- Das Werkzeug ------------------------------------------------------------

def test_ohne_den_fix_rot_ist_bestanden(tmp_path):
    repo, start = _repo(tmp_path, TEST_ROT_OHNE_FIX)
    r = _probe(repo, start)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Gegenprobe bestanden" in r.stdout and "Kit-BL-351" in r.stdout


def test_schon_ohne_den_fix_gruen_ist_der_befund(tmp_path):
    """Der Feldfall: Der Test prueft nichts, was der Fix geaendert hat."""
    repo, start = _repo(tmp_path, TEST_GRUEN_OHNE_FIX)
    r = _probe(repo, start)
    assert r.returncode == 3, r.stdout + r.stderr
    assert "schon OHNE den Fix gruen" in r.stdout and "Kit-BL-351" in r.stdout


def test_mit_dem_fix_rot_heisst_nicht_geprueft(tmp_path):
    """Traegt der Befehl nicht, ist ein Rot ohne Fix kein Beleg — sonst
    bestaende jede Gegenprobe mit einem kaputten Befehl."""
    repo, start = _repo(tmp_path, "import sys\nsys.exit(1)\n")
    r = _probe(repo, start)
    assert r.returncode == 4, r.stdout + r.stderr
    assert "NICHT geprueft" in r.stdout and "MIT dem Fix nicht gruen" in r.stdout


def test_ohne_platzhalter_wird_der_pfad_angehaengt(tmp_path):
    repo, start = _repo(tmp_path, TEST_ROT_OHNE_FIX)
    r = _probe(repo, start, befehl='"' + sys.executable + '"')
    assert r.returncode == 0, r.stdout + r.stderr


def test_die_frist_heisst_nicht_geprueft(tmp_path):
    repo, start = _repo(tmp_path, "import time\ntime.sleep(60)\n")
    t0 = time.monotonic()
    r = _probe(repo, start, frist="2")
    assert r.returncode == 4, r.stdout + r.stderr
    assert "Frist" in r.stdout, r.stdout
    assert time.monotonic() - t0 < 45, "Der Test lief ueber die Frist weiter."


def test_die_arbeitsbaeume_sind_danach_weg(tmp_path):
    repo, start = _repo(tmp_path, TEST_GRUEN_OHNE_FIX)
    r = _probe(repo, start)
    assert r.returncode == 3, r.stdout + r.stderr
    assert len(_git(repo, "worktree", "list").splitlines()) == 1, (
        _git(repo, "worktree", "list"))
    assert _git(repo, "status", "--porcelain") == "", "Der Arbeitsbaum ist schmutzig."


def test_eine_bestehende_testdatei_kommt_in_ihrer_neuen_fassung(tmp_path):
    """BL-216: Der Reproducer darf eine bestehende Datei sein. Ohne den Fix
    zaehlt ihre NEUE Fassung — die alte war am Start ohnehin gruen."""
    repo, start = _repo(tmp_path, TEST_ROT_OHNE_FIX,
                        vorher="import sys\nsys.exit(0)\n")
    r = _probe(repo, start)
    assert r.returncode == 0, r.stdout + r.stderr


def test_ein_uncommitteter_reproducer_zaehlt_wie_er_dasteht(tmp_path):
    repo, start = _repo(tmp_path, TEST_ROT_OHNE_FIX, committen=False)
    r = _probe(repo, start)
    assert r.returncode == 0, r.stdout + r.stderr


def test_ein_unbekannter_stand_ist_nicht_geprueft(tmp_path):
    repo, _ = _repo(tmp_path, TEST_ROT_OHNE_FIX)
    r = _probe(repo, "0" * 40)
    assert r.returncode == 4 and "nicht bekannt" in r.stdout, r.stdout + r.stderr


@pytest.mark.parametrize("smoke,erwartet", [
    ("python3 -m pytest -q tests/", "python3 -m pytest -q {datei}"),
    ("pytest", "pytest -q {datei}"),
    (".venv/bin/python -m pytest -x", ".venv/bin/python -m pytest -q {datei}"),
    ("./team-test.sh", ""),
    ("npm test", ""),
    ("cd app && pytest", ""),
    ('"C:/Py/python.exe" -m pytest', ""),
    ("", ""),
])
def test_der_vorschlag_kommt_aus_dem_smoke_test(smoke, erwartet):
    import gegenprobe
    assert gegenprobe.vorschlag(smoke) == erwartet


# --- Frank, am lebenden Objekt (beide Bahnen) -------------------------------

BEUTEBUCH = """# Beutebuch

## Funde

### HM-7 — Der Ton fehlt
- **Angreifer**: Marv
- **Schweregrad**: mittel
- **Status**: an Frank übergeben
- **Reproschritte**: 1. `ton()` aufrufen
- **Erwartung**: 1
- **Realität**: 0
- **Betrifft**: `src/app.py`
- **Reproducer-Test**: `tests/test_hm7.py`
"""

FRANK_BASH = """#!/usr/bin/env bash
set -e
printf 'def ton():\\n    return 1\\n' > src/app.py
cp "$BL351_TEST" tests/test_hm7.py
git add src/app.py tests/test_hm7.py >&2
git commit -q -m 'fix(uat): der Ton ist da (HM-7)' >&2
"{python}" team/tools/beutebuch.py set HM-7 "erledigt (Frank-Fix, $(git rev-parse --short HEAD))" --stand 'Ton gebaut' >&2
git add plans/beutebuch.md >&2
git commit -q -m 'docs: HM-7 erledigt (HM-7)' >&2
cat <<'TEAMJSON'
{antwort}
TEAMJSON
"""

FRANK_PWSH = """param()
Set-Content -LiteralPath 'src/app.py' -Value "def ton():`n    return 1`n" -NoNewline
Copy-Item -LiteralPath $env:BL351_TEST -Destination 'tests/test_hm7.py' -Force
& git add src/app.py tests/test_hm7.py 2>&1 | Out-Null
& git commit -q -m 'fix(uat): der Ton ist da (HM-7)' 2>&1 | Out-Null
$kurz = (& git rev-parse --short HEAD).Trim()
& '{python}' team/tools/beutebuch.py set HM-7 "erledigt (Frank-Fix, $kurz)" --stand 'Ton gebaut' 2>&1 | Out-Null
& git add plans/beutebuch.md 2>&1 | Out-Null
& git commit -q -m 'docs: HM-7 erledigt (HM-7)' 2>&1 | Out-Null
Write-Output @'
{antwort}
'@
exit 0
"""


def _antwort():
    return json.dumps({"type": "result", "subtype": "success",
                       "is_error": False, "num_turns": 9,
                       "result": "Gefixt.\n<promise>FRANK_FIX_COMPLETE</promise>",
                       "total_cost_usd": 0.0}, ensure_ascii=False)


def _frank(tmp_path, schale, test_text, einzeltest=True):
    werte = {"python": conftest.PYTHON_BEFEHL, "antwort": _antwort()}
    if schale.name == "bash":
        stub = tmp_path / "claude-stub.sh"
        stub.write_text(FRANK_BASH.format(**werte), encoding="utf-8", newline="\n")
        stub.chmod(0o755)
        stub_wert = stub.as_posix()
    else:
        stub = tmp_path / "claude-stub.ps1"
        stub.write_text(FRANK_PWSH.format(**werte), encoding="utf-8-sig", newline="\n")
        stub_wert = str(stub)
    repo = tmp_path / "repo"
    for ordner in ("src", "tests", "plans"):
        (repo / ordner).mkdir(parents=True, exist_ok=True)
    wrapper = entrypoint_pfad(f"frank{schale.endung}")
    if not wrapper.is_file():
        pytest.skip(f"{wrapper.name} liegt in dieser Ablage nicht")
    shutil.copy(wrapper, repo / wrapper.name)
    kopiere_team_namensraum(repo / "team")
    konfig = {
        "TEAM_DOMAENEN": "produkt", "TEAM_PRODUKTIVCODE": "src/",
        "TEAM_TEST_ORDNER": "tests/", "TEAM_PLAN_ORDNER": "plans/",
        "TEAM_BEUTEBUCH": "plans/beutebuch.md",
        "TEAM_BEUTEBUCH_TOOL": werkzeug_wert("team/tools/beutebuch.py"),
        "TEAM_KOSTEN_TOOL": werkzeug_wert("team/tools/kosten.py"),
        "TEAM_CLAUDE_BIN": stub_wert,
        "TEAM_CHANGELOG": "CHANGELOG.md", "TEAM_BACKLOG": "plans/backlog.md",
        "TEAM_ROADMAP": "plans/roadmap.md",
        "TEAM_ERMITTLUNGSAKTEN": "plans/ermittlungsakten",
        "TEAM_FEAT_PRAEFIX": "feat", "TEAM_FIX_PRAEFIX": "fix(uat)",
    }
    if einzeltest:
        konfig["TEAM_EINZELTEST"] = conftest.PYTHON_BEFEHL + " {datei}"
    schale.config_schreiben(repo, konfig)
    (repo / "src" / "app.py").write_bytes(b"def ton():" + LF + b"    return 0" + LF)
    (repo / "CHANGELOG.md").write_bytes(b"# Changelog" + LF + LF + b"## [Unreleased]" + LF)
    (repo / "plans" / "beutebuch.md").write_bytes(BEUTEBUCH.encode("utf-8"))
    (repo / ".gitignore").write_bytes(
        b".team-logs/" + LF + b".ralph-logs/" + LF + b".frank-attempts" + LF
        + b".team-loop.lock" + LF)
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"],
                   ["config", "core.autocrlf", "false"], ["add", "-A"],
                   ["commit", "-qm", "fixture"]):
        _git(repo, *befehl)
    start = _git(repo, "rev-parse", "HEAD")
    test_datei = tmp_path / "reproducer.py"
    test_datei.write_text(test_text, encoding="utf-8")
    befehl = ([conftest.BASH or "bash", str(repo / "frank.sh")] if schale.name == "bash"
              else ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(repo / "frank.ps1")])
    umgebung = dict(os.environ)
    for weg in ("ANTHROPIC_API_KEY", "TEAM_REDTEAM_FOCUS", "TEAM_SMOKE_TEST",
                "TEAM_SMOKE_TEST_SCHNELL", "TEAM_WEITERER_CODE", "TEAM_EINZELTEST"):
        umgebung.pop(weg, None)
    umgebung.update(AUTH_MODE="abo", TEAM_LOCK_HELD="1", TEAM_CLAUDE_BIN=stub_wert,
                    BL351_TEST=str(test_datei))
    r = subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=300)
    return repo, start, r


def test_frank_eskaliert_wenn_der_reproducer_ohne_fix_gruen_ist(tmp_path, schale):
    """Vorher: Exit 0, "Dreisatz verifiziert" — die falsche Praemisse ging
    als erledigter Fund durch, bis der Closeout sie fand."""
    repo, start, r = _frank(tmp_path, schale, TEST_GRUEN_OHNE_FIX)
    aus = r.stdout + r.stderr
    assert r.returncode == 46, (
        f"{schale.name}: Exit {r.returncode}, erwartet 46 (Kit-BL-351).\n{aus}")
    buch = _git(repo, "show", "HEAD:plans/beutebuch.md")
    assert "- **Status**: an Mensch eskaliert" in buch, buch
    assert "schon ohne den Fix grün" in buch and "Kit-BL-351" in buch, buch
    betreffe = _git(repo, "log", "--format=%s", f"{start}..HEAD").splitlines()
    assert any(b.startswith("fix(uat): der Ton ist da") for b in betreffe), (
        f"Franks Fix wurde zurueckgerollt — ob er bleibt, entscheidet der "
        f"Mensch.\n{betreffe}")
    assert not (repo / ".frank-attempts").exists(), "zaehlt als Fehlversuch"
    assert "Dreisatz verifiziert" not in aus, aus
    assert _git(repo, "worktree", "list").count("\n") == 0, _git(repo, "worktree", "list")


def test_frank_quittiert_wenn_der_reproducer_ohne_fix_rot_ist(tmp_path, schale):
    """Gegenrichtung: Der Normalfall bleibt, mit einer Zeile mehr."""
    repo, start, r = _frank(tmp_path, schale, TEST_ROT_OHNE_FIX)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{schale.name}: Exit {r.returncode}\n{aus}"
    assert "Dreisatz verifiziert" in aus and "Gegenprobe bestanden" in aus, aus
    assert "erledigt (Frank-Fix" in _git(repo, "show", "HEAD:plans/beutebuch.md")


def test_ohne_einzeltest_sagt_frank_es_und_quittiert(tmp_path, schale):
    """Leer: keine Gegenprobe — aber sichtbar, nicht still."""
    repo, start, r = _frank(tmp_path, schale, TEST_GRUEN_OHNE_FIX, einzeltest=False)
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"{schale.name}: Exit {r.returncode}\n{aus}"
    assert "Gegenprobe NICHT gefahren" in aus and "TEAM_EINZELTEST" in aus, aus


# --- Der Installer belegt vor -------------------------------------------------

def _installiere(tmp_path, smoke):
    install = WURZEL / "bash" / "install.sh"
    if not install.is_file():
        pytest.skip("Der Installer liegt nur im Kit.")
    conftest.verlange_bash()
    ziel = tmp_path / "ziel"
    ziel.mkdir()
    _git(ziel, "init", "-q")
    umgebung = conftest.basis_umgebung(TEAM_INIT_SMOKE_TEST=smoke)
    r = subprocess.run([conftest.BASH or "bash", str(install), str(ziel),
                        "--nicht-interaktiv", "--ohne-selbsttest"],
                       cwd=WURZEL, env=umgebung, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=300)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return ziel


def _zeile(datei, anfang):
    return next((z for z in datei.read_text(encoding="utf-8-sig").splitlines()
                 if z.startswith(anfang)), None)


def test_der_installer_belegt_vor_wenn_der_smoke_test_pytest_faehrt(tmp_path):
    ziel = _installiere(tmp_path, "python3 -m pytest -q tests/")
    assert _zeile(ziel / "team.config.sh", "TEAM_EINZELTEST=") == (
        'TEAM_EINZELTEST="${TEAM_EINZELTEST:-python3 -m pytest -q {datei}}"')
    assert _zeile(ziel / "team.config.ps1", "$TEAM_EINZELTEST") == (
        "$TEAM_EINZELTEST = Team-Wert 'TEAM_EINZELTEST' 'python3 -m pytest -q {datei}'")


def test_ohne_pytest_bleibt_der_wert_leer(tmp_path):
    ziel = _installiere(tmp_path, "./team-test.sh")
    assert _zeile(ziel / "team.config.sh", "TEAM_EINZELTEST=") == (
        'TEAM_EINZELTEST="${TEAM_EINZELTEST:-}"')
    assert "{{" not in (ziel / "team.config.sh").read_text(encoding="utf-8")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
