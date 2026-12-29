#!/usr/bin/env python3
"""BL-352, BL-354 Ebene 1, BL-247 Punkt 4: die Programm-Stufe im Bau (Welle S1
von Skizze H).

DIE LAGE (`Feld H`)
    Ein lokales Modell baut ueber ein eigenes Programm, die Werkbank
    (`werkbank.py bau <plan> <stufe>`). Der Loop rief je Stufe immer die
    Agenten-CLI; eine lokal gebaute Stufe quittierte ein Mensch von Hand,
    `.ralph-state` eingeschlossen, und sie hinterliess kein Log. Im Ledger
    fehlte die Bauzeile von neunzehn Kaskaden (das Muster aus Kit-BL-4).

WAS GEBAUT IST (Skizze H, entschieden 2026-12-03; die drei Fragen zu S1 am
2026-12-06, wie empfohlen)
    * `TEAM_WEG_RALPH` (`entfernt` Default, `lokal`), `TEAM_PROGRAMM_BAU`
      (`{plan}`, `{stufe}`), `TEAM_PROGRAMM_BAU_FRIST` (10800 s).
    * `team/tools/programmstufe.py fahren`: vorab ohne Aufruf (Exit 2), Stub,
      der Lauf mit Frist, die Quittung am Diff — Exit 0 und ein neuer Commit,
      sauberer Baum, die Abnahmequellen unberuehrt, jedes Ziel byte-gleich
      seiner Quelle —, das Ergebnis im Format eines CLI-Logs. Sonst Exit 47.
    * Ralph ruft es bei `lokal` statt `team_claude`; 47 haelt an, ohne
      Rueckfall und ohne Rollback. Den CHANGELOG-Eintrag schreibt der Loop
      (`programmstufe.py changelog`, Commit `docs(stufe<N>): CHANGELOG`).
    * Die Vollautomatik kennt 47 als eigenen Ausgang; `--pruefen` nennt den
      Weg des Baus.
    * `kosten.py`: Das Log zaehlt mit seinem Betrag, seine Token stehen im
      Quellenfeld; es ist kein Eichpunkt und kein CLI-Modell; die Bauzeile
      traegt `auth` `lokal`, wenn alle Logs lokal waren.
    * Die Startpruefung lehnt einen unbekannten Weg und `lokal` ohne Befehl
      ab, vor jedem Start.
    * Leseschutz: Bei `lokal` sehen die Pruefrollen `*/stufe-*/*` im
      Plan-Ordner als fremdes Eigentum.

DIE ATTRAPPE
    Ein Python-Programm im Fixture-Repo (`werkzeug/attrappe.py`), das baut
    wie die Werkbank: Es legt die Abnahmeziele aus den Quellen an, schreibt
    Code und committet mit den Trailern `Werkbank-Modell`, `Werkbank-Token`
    (und auf Wunsch `Werkbank-USD`). Die Art des Laufs waehlt das dritte
    Argument; es schreibt `.attrappe-lief`, damit ein Fall zeigen kann, dass
    das Programm NICHT lief.
"""
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import (entrypoint_pfad, kit_pfad, kopiere_team_namensraum,  # noqa: E402
                      ueberspringe_ohne_bahn, verlange_bash, verlange_pwsh,
                      werkzeug_wert)

WERKZEUG = kit_pfad("tools", "programmstufe.py")
KOSTEN = kit_pfad("tools", "kosten.py")
PLAN = "plans/ralph-kaskade-1-zaehler.md"
STAMM = "plans/ralph-kaskade-1-zaehler"
QUELLE = f"{STAMM}/stufe-1/tests/test_zaehler.py"
ZIEL = "tests/test_zaehler.py"
BAHNEN = ("bash", "pwsh")
LF = b"\n"

PLAN_TEXT = ("# Kaskade 1 — Zaehler\nRALPH_CAP=1\n\n"
             "## Stufe 1 — Der Zaehler\n\nBaut `src/zaehler.py`.\n")
ABNAHME = ("from src.zaehler import zaehle\n\n\n"
           "def test_zaehlt():\n    assert zaehle() == 1\n")
CHANGELOG = ("# Changelog\n\n## [Unreleased]\n\n### Added\n\n### Fixes\n\n"
             "## [0.1.0] — 2026-11-01\n\n### Added\n\n- Alt.\n")

ATTRAPPE = r'''import os, shutil, subprocess, sys
plan, stufe, art = sys.argv[1], sys.argv[2], sys.argv[3]
open(".attrappe-lief", "w").close()
print(f"Attrappe: {plan} Stufe {stufe} ({art})", flush=True)
if art == "exit4":
    print("LM Studio nicht erreichbar", file=sys.stderr)
    sys.exit(4)
if art == "exit6":
    print("Bericht: drei Versuche, kein gruener Lauf", flush=True)
    sys.exit(6)
stamm = plan[:-3]
quelle = os.path.join(stamm, f"stufe-{stufe}")
for ordner, _, dateien in os.walk(quelle):
    for name in dateien:
        q = os.path.join(ordner, name)
        z = os.path.relpath(q, quelle)
        os.makedirs(os.path.dirname(z) or ".", exist_ok=True)
        shutil.copyfile(q, z)
        if art == "ziel-anders":
            with open(z, "a", encoding="utf-8") as fh:
                fh.write("# vom Programm geaendert\n")
        if art == "quelle-anders":
            with open(q, "a", encoding="utf-8") as fh:
                fh.write("# Quelle geaendert\n")
os.makedirs("src", exist_ok=True)
with open(os.path.join("src", "zaehler.py"), "w", encoding="utf-8") as fh:
    fh.write("def zaehle():\n    return 1\n")
if art == "kein-commit":
    subprocess.run(["git", "checkout", "-q", "--", "."], check=True)
    subprocess.run(["git", "clean", "-qfd", "src", "tests"], check=True)
    sys.exit(0)
subprocess.run(["git", "add", "-A", "src", "tests", "plans"], check=True)
trailer = ("Werkbank-Plan: " + plan + ", Stufe " + stufe + "\n"
           "Werkbank-Modell: qwen-lokal-27b\n"
           "Werkbank-Sekunden: 14.4 (laden 6.5, einlesen 1.4)\n"
           "Werkbank-Token: prompt 1200, ausgabe 340, denken 120\n")
if art == "entfernt":
    trailer += "Werkbank-USD: 0.0421\n"
subprocess.run(["git", "commit", "-q", "-m",
                f"feat(stufe{stufe}): Der Zaehler\n\nGebaut.\n\n{trailer}"], check=True)
if art == "schmutzig":
    with open("liegt-herum.txt", "w", encoding="utf-8") as fh:
        fh.write("x\n")
print("fertig", flush=True)
'''


def _git(repo, *args, check=True):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          check=check).stdout.strip()


def _befehl(art):
    return f"{conftest.PYTHON_BEFEHL} werkzeug/attrappe.py {{plan}} {{stufe}} {art}"


def _grundrepo(repo, mit_quelle=True):
    """Plan, Abnahmequelle, CHANGELOG und Attrappe, committet."""
    for ordner in ("src", "tests", "plans", "werkzeug"):
        (repo / ordner).mkdir(parents=True, exist_ok=True)
    (repo / "src" / "__init__.py").write_bytes(b"")
    (repo / "CHANGELOG.md").write_bytes(CHANGELOG.encode("utf-8"))
    (repo / PLAN).write_bytes(PLAN_TEXT.encode("utf-8"))
    if mit_quelle:
        (repo / QUELLE).parent.mkdir(parents=True, exist_ok=True)
        (repo / QUELLE).write_bytes(ABNAHME.encode("utf-8"))
    (repo / "werkzeug" / "attrappe.py").write_text(ATTRAPPE, encoding="utf-8",
                                                   newline="\n")
    (repo / ".ralph-plan").write_bytes(PLAN.encode("utf-8") + LF)
    (repo / ".ralph-state").write_bytes(b"1" + LF)
    (repo / ".gitignore").write_bytes(
        b".team-logs/" + LF + b".ralph-logs/" + LF + b".ralph-state" + LF
        + b".ralph-plan" + LF + b".team-loop.lock" + LF + b".attrappe-lief" + LF
        + b"__pycache__/" + LF)
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"],
                   ["config", "core.autocrlf", "false"], ["add", "-A"],
                   ["commit", "-qm", "fixture"]):
        _git(repo, *befehl)
    return repo


# --- (1) Das Werkzeug, ohne Bahn ---------------------------------------------

def _fahre(repo, art, *zusatz, stufe="1", befehl=None, log=".ralph-logs/stufe-1-a.json",
           umgebung=None):
    if not WERKZEUG.is_file():
        pytest.fail(f"{WERKZEUG.name} fehlt — die Programm-Stufe ist nicht "
                    f"gebaut (Kit-BL-352).")
    (repo / ".ralph-logs").mkdir(exist_ok=True)
    return subprocess.run(
        [sys.executable, str(WERKZEUG), "fahren", "--plan", PLAN, "--stufe", stufe,
         "--befehl", befehl if befehl is not None else _befehl(art),
         "--log", log, *zusatz],
        cwd=repo, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=300,
        env=dict(os.environ, **(umgebung or {})))


# Welle S3: Ueber OpenRouter baut das Programm nur, wenn der Weg es bestellt
# (`--weg openrouter`) und der Schluessel in der Umgebung steht. Die Attrappe
# braucht ihn nicht — das Werkzeug verlangt ihn.
OPENROUTER = ("--weg", "openrouter")
SCHLUESSEL = {"OPENROUTER_API_KEY": "sk-or-attrappe"}


def _log(repo, name="stufe-1-a.json"):
    return json.loads((repo / ".ralph-logs" / name).read_text(encoding="utf-8"))


def test_quittiert_mit_commit_und_trailern(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    r = _fahre(repo, "ok")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Programm-Stufe 1 quittiert (lokal" in r.stdout, r.stdout
    assert "Attrappe:" in r.stdout, (
        "Die Ausgabe des Programms kam nicht auf die Konsole.\n" + r.stdout)
    d = _log(repo)
    assert (d["type"], d["subtype"], d["is_error"]) == ("result", "success", False)
    assert d["total_cost_usd"] == 0 and d["num_turns"] == 0
    assert d["team_weg"] == "lokal"
    assert "team_versuch" not in d, "Der Stub wurde nicht durch das Ergebnis ersetzt."
    p = d["team_programm"]
    assert p["quittiert"] and p["exit"] == 0 and p["abnahme"] == [ZIEL]
    assert [c["betreff"] for c in p["commits"]] == ["feat(stufe1): Der Zaehler"]
    assert d["modelUsage"]["qwen-lokal-27b"]["inputTokens"] == 1200
    assert d["modelUsage"]["qwen-lokal-27b"]["outputTokens"] == 340, (
        "Das Denken steckt in der Ausgabe schon drin (completion_tokens) — "
        "es darf nicht noch einmal dazu.")
    assert p["token"] == {"prompt": 1200, "ausgabe": 340, "denken": 120}
    neben = repo / ".ralph-logs" / "stufe-1-a.ausgabe"
    assert neben.is_file() and "fertig" in neben.read_text(encoding="utf-8")


def test_entfernt_gebaut_traegt_den_betrag(tmp_path):
    """Seit Welle S3 heisst dieser Weg `openrouter` und ist bestellt; der
    Betrag des Trailers zaehlt wie vorher."""
    repo = _grundrepo(tmp_path / "repo")
    r = _fahre(repo, "entfernt", *OPENROUTER, umgebung=SCHLUESSEL)
    assert r.returncode == 0, r.stdout + r.stderr
    d = _log(repo)
    assert d["team_weg"] == "openrouter" and abs(d["total_cost_usd"] - 0.0421) < 1e-9, d


@pytest.mark.parametrize("art,grund", [
    ("exit6", "Das Programm endete mit Exit 6"),
    ("kein-commit", "hat aber nichts committet"),
    ("quelle-anders", "aendert die Abnahmequellen"),
    ("ziel-anders", "weicht im HEAD von seiner Quelle"),
    ("schmutzig", "nicht sauber"),
])
def test_nicht_quittiert(tmp_path, art, grund):
    repo = _grundrepo(tmp_path / "repo")
    r = _fahre(repo, art)
    assert r.returncode == 47, f"{art}: Exit {r.returncode}\n{r.stdout}{r.stderr}"
    assert grund in r.stderr, f"{art}: der Grund fehlt\n{r.stderr}"
    d = _log(repo)
    assert d["subtype"] == "error" and not d["team_programm"]["quittiert"], d


def test_gerissene_frist_ist_nicht_quittiert(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    langsam = f'{conftest.PYTHON_BEFEHL} -c "import time; time.sleep(30)" {{plan}} {{stufe}}'
    r = _fahre(repo, "", "--frist", "1", befehl=langsam)
    assert r.returncode == 47, r.stdout + r.stderr
    assert "riss die Frist von 1 s" in r.stderr, r.stderr


@pytest.mark.parametrize("fall", ["ohne_platzhalter", "ohne_quelle", "schmutzig"])
def test_vorab_laeuft_das_programm_nicht(tmp_path, fall):
    repo = _grundrepo(tmp_path / "repo", mit_quelle=(fall != "ohne_quelle"))
    befehl = None
    if fall == "ohne_platzhalter":
        befehl = f"{conftest.PYTHON_BEFEHL} werkzeug/attrappe.py {{plan}} 1 ok"
    if fall == "schmutzig":
        (repo / "notiz.md").write_text("fremde Arbeit\n", encoding="utf-8")
    r = _fahre(repo, "ok", befehl=befehl)
    assert r.returncode == 2, f"{fall}: Exit {r.returncode}\n{r.stdout}{r.stderr}"
    assert not (repo / ".attrappe-lief").exists(), f"{fall}: Das Programm lief."
    assert "Das Programm lief nicht" in r.stderr, r.stderr
    assert not (repo / ".ralph-logs" / "stufe-1-a.json").exists(), (
        f"{fall}: Ohne Lauf darf kein Stub liegen bleiben.")


def test_der_stub_steht_vor_dem_programm(tmp_path):
    """Liest das Programm seinen eigenen Log-Pfad, steht dort der Stub — ein
    Abbruch hinterliesse ihn fuer den Wiederanlauf (Kit-BL-326)."""
    repo = _grundrepo(tmp_path / "repo")
    lesen = (f'{conftest.PYTHON_BEFEHL} -c "import json,sys; '
             f"print('STUB=' + json.load(open('.ralph-logs/stufe-1-a.json'))['team_versuch']); "
             f'sys.exit(3)" {{plan}} {{stufe}}')
    r = _fahre(repo, "", befehl=lesen)
    assert r.returncode == 47, r.stdout + r.stderr
    assert "STUB=abgebrochen" in r.stdout, r.stdout


def test_changelog_traegt_die_stufe_ein_und_committet(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    assert _fahre(repo, "ok").returncode == 0
    r = subprocess.run([sys.executable, str(WERKZEUG), "changelog", "--log",
                        ".ralph-logs/stufe-1-a.json"], cwd=repo,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert r.returncode == 0, r.stdout + r.stderr
    text = (repo / "CHANGELOG.md").read_text(encoding="utf-8")
    block = text.split("## [0.1.0]")[0]
    assert "- Stufe 1 (lokal gebaut, `" in block and "): Der Zaehler" in block, text
    assert _git(repo, "log", "-1", "--format=%s") == "docs(stufe1): CHANGELOG"
    assert _git(repo, "status", "--porcelain") == ""
    nochmal = subprocess.run([sys.executable, str(WERKZEUG), "changelog", "--log",
                              ".ralph-logs/stufe-1-a.json"], cwd=repo,
                             capture_output=True, text=True, encoding="utf-8",
                             errors="replace")
    assert nochmal.returncode == 0 and "kein zweiter" in nochmal.stdout
    assert (repo / "CHANGELOG.md").read_text(encoding="utf-8") == text


def _gebaut_ohne_quittung(repo):
    """Als haette Strg+C den Lauf nach dem Commit des Programms getroffen
    (Kit-BL-744): Die Stufe steht im HEAD, `.ralph-state` noch auf ihr."""
    assert _fahre(repo, "ok").returncode == 0
    (repo / ".attrappe-lief").unlink()
    return _git(repo, "rev-parse", "HEAD")


def test_schon_gebaut_wird_quittiert_und_nicht_noch_einmal_gebaut(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    kopf = _gebaut_ohne_quittung(repo)
    r = _fahre(repo, "exit6", log=".ralph-logs/stufe-1-b.json")
    assert r.returncode == 0, r.stdout + r.stderr
    assert f"Stufe 1 ist schon gebaut (Commit {kopf[:7]})" in r.stdout, r.stdout
    assert not (repo / ".attrappe-lief").exists(), "Das Programm lief noch einmal."
    assert _git(repo, "rev-parse", "HEAD") == kopf
    d = _log(repo, "stufe-1-b.json")
    p = d["team_programm"]
    assert p["quittiert"] and [c["hash"] for c in p["commits"]] == [kopf], p
    assert d["duration_ms"] == 14400, "Zeit und Token stehen im Commit."
    assert d["modelUsage"]["qwen-lokal-27b"]["outputTokens"] == 340


@pytest.mark.parametrize("fall", ["plan-neu", "quelle-neu", "ziel-weg",
                                  "andere-stufe"])
def test_sonst_baut_das_programm_wie_bisher(tmp_path, fall):
    repo = _grundrepo(tmp_path / "repo")
    _gebaut_ohne_quittung(repo)
    if fall in ("plan-neu", "quelle-neu"):
        datei = repo / (PLAN if fall == "plan-neu" else QUELLE)
        datei.write_bytes(datei.read_bytes() + b"# neu" + LF)
        _git(repo, "commit", "-qam", "docs(plan): anders")
    if fall == "ziel-weg":
        _git(repo, "rm", "-q", ZIEL)
        _git(repo, "commit", "-qm", "test: weg")
    if fall == "andere-stufe":
        _git(repo, "commit", "-q", "--amend", "-m",
             f"feat(stufe11): Etwas\n\nWerkbank-Plan: {PLAN}, Stufe 11")
    r = _fahre(repo, "exit6", log=".ralph-logs/stufe-1-b.json")
    assert r.returncode == 47 and "Exit 6" in r.stderr, r.stdout + r.stderr
    assert (repo / ".attrappe-lief").exists()


def test_das_log_laesst_sich_ersetzen_waehrend_es_jemand_liest(tmp_path):
    """Kit-BL-744, rot nur unter Windows: `team-status` im zweiten Terminal
    liest die Logs, waehrend der Loop das Ergebnis schreibt."""
    sys.path.insert(0, str(kit_pfad("tools")))
    import programmstufe
    log = tmp_path / "stufe-1-a.json"
    log.write_text("{}", encoding="utf-8")
    leser = open(log, encoding="utf-8")
    uhr = threading.Timer(0.3, leser.close)
    uhr.start()
    try:
        programmstufe._json_schreiben(str(log), {"type": "result"})
    finally:
        uhr.join()
    assert json.loads(log.read_text(encoding="utf-8")) == {"type": "result"}


def test_changelog_legt_abschnitt_und_block_an():
    sys.path.insert(0, str(kit_pfad("tools")))
    import changelog
    leer = "# C\n\n## [Unreleased]\n\n## [0.1.0]\n\n### Added\n\n- Alt.\n"
    neu = changelog.eintragen(leer, "Added", "- Neu.")
    assert neu.index("- Neu.") < neu.index("## [0.1.0]"), neu
    ohne = "# C\n\n## [0.1.0]\n\n### Added\n\n- Alt.\n"
    neu = changelog.eintragen(ohne, "Added", "- Neu.")
    assert neu.index("## [Unreleased]") < neu.index("- Neu.") < neu.index("## [0.1.0]"), neu
    crlf = "# C\r\n\r\n## [Unreleased]\r\n\r\n### Added\r\n\r\n- Alt.\r\n"
    neu = changelog.eintragen(crlf, "Added", "- Neu.")
    assert "- Alt.\r\n- Neu." in neu and "\n" not in neu.replace("\r\n", ""), repr(neu)


# --- (2) Ralph, auf beiden Bahnen ---------------------------------------------

CLI_BASH = """#!/usr/bin/env bash
touch .cli-lief
cat <<'TEAMJSON'
{antwort}
TEAMJSON
"""
CLI_PWSH = """param()
New-Item -ItemType File -Path '.cli-lief' -Force | Out-Null
Write-Output @'
{antwort}
'@
exit 0
"""


def _cli_stub(tmp_path, bahn):
    antwort = json.dumps({"subtype": "success", "is_error": False,
                          "num_turns": 2, "total_cost_usd": 0.0,
                          "result": "Fertig. <promise>STUFE_1_COMPLETE</promise>"})
    if bahn == "bash":
        stub = tmp_path / "claude-stub.sh"
        stub.write_text(CLI_BASH.format(antwort=antwort), encoding="utf-8", newline="\n")
        stub.chmod(0o755)
        return stub.as_posix()
    stub = tmp_path / "claude-stub.ps1"
    stub.write_text(CLI_PWSH.format(antwort=antwort), encoding="utf-8-sig", newline="\n")
    return str(stub)


def _bahn_bereit(bahn):
    ueberspringe_ohne_bahn(bahn)
    if bahn == "bash":
        verlange_bash()
    else:
        verlange_pwsh()


def _ralph_projekt(tmp_path, bahn, werte=None, mit_quelle=True):
    _bahn_bereit(bahn)
    endung = ".sh" if bahn == "bash" else ".ps1"
    wrapper = entrypoint_pfad(f"ralph{endung}")
    if not wrapper.is_file():
        pytest.skip(f"{wrapper.name} liegt in dieser Ablage nicht")
    repo = tmp_path / "repo"
    repo.mkdir()
    shutil.copy(wrapper, repo / wrapper.name)
    kopiere_team_namensraum(repo / "team")
    stub = _cli_stub(tmp_path, bahn)
    konfig = {
        "TEAM_DOMAENEN": "produkt", "TEAM_PRODUKTIVCODE": "src/",
        "TEAM_TEST_ORDNER": "tests/", "TEAM_PLAN_ORDNER": "plans/",
        "TEAM_BEUTEBUCH": "plans/beutebuch.md",
        "TEAM_BEUTEBUCH_TOOL": werkzeug_wert("team/tools/beutebuch.py"),
        "TEAM_KOSTEN_TOOL": werkzeug_wert("team/tools/kosten.py"),
        "TEAM_CLAUDE_BIN": stub, "TEAM_CHANGELOG": "CHANGELOG.md",
        "TEAM_BACKLOG": "plans/backlog.md", "TEAM_ROADMAP": "plans/roadmap.md",
        "TEAM_ERMITTLUNGSAKTEN": "plans/ermittlungsakten",
        "TEAM_FEAT_PRAEFIX": "feat", "TEAM_FIX_PRAEFIX": "fix(uat)",
    }
    konfig.update(werte or {})
    schale = conftest.Schale(bahn)
    schale.config_schreiben(repo, konfig)
    _grundrepo(repo, mit_quelle=mit_quelle)
    return repo


def _ralph(repo, bahn, **env):
    if bahn == "bash":
        befehl = [conftest.BASH or "bash", str(repo / "ralph.sh")]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File",
                  str(repo / "ralph.ps1")]
    umgebung = dict(os.environ)
    for weg in ("ANTHROPIC_API_KEY", "TEAM_SMOKE_TEST", "TEAM_SMOKE_TEST_SCHNELL",
                "TEAM_WEG_RALPH", "TEAM_PROGRAMM_BAU", "TEAM_PROGRAMM_BAU_FRIST",
                "TEAM_CHANGELOG"):
        umgebung.pop(weg, None)
    umgebung.update(AUTH_MODE="abo", TEAM_LOCK_HELD="1", **env)
    r = subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=300)
    return r.returncode, r.stdout + r.stderr


def _stand(repo):
    return (repo / ".ralph-state").read_text(encoding="utf-8").strip()


def _ralph_logs(repo):
    return sorted((repo / ".ralph-logs").glob("stufe-1-*.json"))


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_lokal_quittiert_schaltet_weiter_und_traegt_ein(tmp_path, bahn):
    repo = _ralph_projekt(tmp_path, bahn, {"TEAM_WEG_RALPH": "lokal",
                                            "TEAM_PROGRAMM_BAU": _befehl("ok")})
    rc, aus = _ralph(repo, bahn)
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert "Stufe 1 lokal gebaut und quittiert" in aus, aus
    assert "Attrappe: plans/ralph-kaskade-1-zaehler.md Stufe 1" in aus, (
        f"{bahn}: Die Ausgabe des Programms kam nicht bei der Rolle an — unter "
        f"der Vollautomatik stuende sie nicht im Lauf-Log.\n{aus}")
    assert _stand(repo) == "2", f"{bahn}: .ralph-state nicht weitergeschaltet\n{aus}"
    assert not (repo / ".cli-lief").exists(), f"{bahn}: Die CLI lief trotz lokal."
    logs = _ralph_logs(repo)
    assert len(logs) == 1, logs
    d = json.loads(logs[0].read_text(encoding="utf-8"))
    assert d["team_weg"] == "lokal" and d["team_programm"]["quittiert"], d
    betreffe = _git(repo, "log", "--format=%s", "-3").splitlines()
    assert betreffe[:2] == ["docs(stufe1): CHANGELOG", "feat(stufe1): Der Zaehler"], betreffe
    block = (repo / "CHANGELOG.md").read_text(encoding="utf-8").split("## [0.1.0]")[0]
    assert "- Stufe 1 (lokal gebaut, `" in block, block
    assert "Kit-BL-369" not in aus, (
        f"{bahn}: Der Eintrag steht im Block — der Hinweis aus BL-369 darf "
        f"nicht kommen.\n{aus}")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_nach_strg_c_faehrt_derselbe_befehl_weiter(tmp_path, bahn):
    """Kit-BL-744: Strg+C zwischen Commit und Quittung. Bis S115 hielt der
    naechste Start mit Exit 47, und weiter ging es nur von Hand."""
    repo = _ralph_projekt(tmp_path, bahn, {"TEAM_WEG_RALPH": "lokal",
                                            "TEAM_PROGRAMM_BAU": _befehl("ok")})
    rc, aus = _ralph(repo, bahn)
    assert rc == 0, aus
    _git(repo, "reset", "-q", "--hard", "HEAD~1")  # ohne den CHANGELOG-Eintrag
    (repo / ".ralph-state").write_bytes(b"1" + LF)
    (repo / ".attrappe-lief").unlink()
    rc, aus = _ralph(repo, bahn)
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert "Stufe 1 ist schon gebaut" in aus, aus
    assert _stand(repo) == "2" and not (repo / ".attrappe-lief").exists(), aus
    betreffe = _git(repo, "log", "--format=%s", "-3").splitlines()
    assert betreffe[:2] == ["docs(stufe1): CHANGELOG", "feat(stufe1): Der Zaehler"], betreffe


@pytest.mark.parametrize("art,grund", [
    ("exit6", "Das Programm endete mit Exit 6"),
    ("kein-commit", "hat aber nichts committet"),
    ("quelle-anders", "aendert die Abnahmequellen"),
    ("ziel-anders", "weicht im HEAD von seiner Quelle"),
    ("schmutzig", "nicht sauber"),
])
@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_lokal_nicht_quittiert_haelt_mit_47(tmp_path, bahn, art, grund):
    repo = _ralph_projekt(tmp_path, bahn, {"TEAM_WEG_RALPH": "lokal",
                                            "TEAM_PROGRAMM_BAU": _befehl(art)})
    kopf = _git(repo, "rev-parse", "HEAD")
    rc, aus = _ralph(repo, bahn)
    assert rc == 47, f"{bahn}/{art}: Exit {rc}\n{aus}"
    assert grund in aus and "Exit 47" in aus, f"{bahn}/{art}:\n{aus}"
    assert _stand(repo) == "1", f"{bahn}/{art}: .ralph-state wurde verstellt"
    assert not (repo / ".cli-lief").exists(), f"{bahn}/{art}: Rueckfall auf die CLI"
    assert "docs(stufe1): CHANGELOG" not in _git(repo, "log", "--format=%s")
    if art in ("ziel-anders", "quelle-anders", "schmutzig"):
        assert _git(repo, "rev-parse", "HEAD") != kopf, (
            f"{bahn}/{art}: Der Commit des Programms wurde zurueckgerollt — "
            f"entschieden ist: kein Rollback.")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ist_das_modell_nicht_zu_erreichen_sagt_ralph_neu_starten(tmp_path, bahn):
    """Kit-BL-697: Er riet, die Stufe von Hand zu bauen; an ihr lag es aber nicht."""
    repo = _ralph_projekt(tmp_path, bahn, {"TEAM_WEG_RALPH": "lokal", "TEAM_PROGRAMM_BAU": _befehl("exit4")})
    rc, aus = _ralph(repo, bahn)
    assert rc == 47 and "LM Studio prüfen" in aus and "denselben Befehl noch einmal starten" in aus, aus
    assert "von Hand bauen" not in aus, aus


@pytest.mark.parametrize("fall,werte,grund", [
    ("lokal_ohne_befehl", {"TEAM_WEG_RALPH": "lokal"}, "TEAM_PROGRAMM_BAU ist leer"),
    ("unbekannter_weg", {"TEAM_WEG_RALPH": "lokl"}, "ist unbekannt"),
    ("gemischt", {"TEAM_WEG_RALPH": "gemischt"}, "gibt es noch nicht"),
    ("ohne_platzhalter", {"TEAM_WEG_RALPH": "lokal",
                          "TEAM_PROGRAMM_BAU": "python werkzeug/attrappe.py {plan} 1 ok"},
     "traegt {stufe} nicht"),
    ("ohne_quelle", {"TEAM_WEG_RALPH": "lokal"}, "keine Abnahmequelle"),
])
@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_vorab_endet_mit_2_und_das_programm_lief_nicht(tmp_path, bahn, fall,
                                                             werte, grund):
    werte = dict(werte)
    if fall == "ohne_quelle":
        werte["TEAM_PROGRAMM_BAU"] = _befehl("ok")
    repo = _ralph_projekt(tmp_path, bahn, werte, mit_quelle=(fall != "ohne_quelle"))
    rc, aus = _ralph(repo, bahn)
    assert rc == 2, f"{bahn}/{fall}: Exit {rc}\n{aus}"
    assert grund in aus, f"{bahn}/{fall}:\n{aus}"
    assert not (repo / ".attrappe-lief").exists(), f"{bahn}/{fall}: Das Programm lief."
    assert not (repo / ".cli-lief").exists(), f"{bahn}/{fall}: Die CLI lief."
    assert _stand(repo) == "1"


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_entfernt_ruft_weiter_die_cli(tmp_path, bahn):
    """Der Weg von heute, ohne einen Wert: Default `entfernt`."""
    repo = _ralph_projekt(tmp_path, bahn, {"TEAM_PROGRAMM_BAU": _befehl("ok")})
    rc, aus = _ralph(repo, bahn)
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert (repo / ".cli-lief").exists(), f"{bahn}: Die CLI lief nicht.\n{aus}"
    assert not (repo / ".attrappe-lief").exists(), f"{bahn}: Das Programm lief."
    assert "Promise erhalten" in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_lokal_baut_entfernt_und_der_deckel_greift(tmp_path, bahn):
    """Baut das Programm entfernt, geht der Betrag durch dieselbe Pruefung wie
    ein CLI-Lauf: ueber dem Deckel kein Weiterschalten, der Commit bleibt."""
    repo = _ralph_projekt(tmp_path, bahn, {"TEAM_WEG_RALPH": "openrouter",
                                            "TEAM_PROGRAMM_BAU": _befehl("entfernt")})
    rc, aus = _ralph(repo, bahn, RALPH_BUDGET_USD="0.01", **SCHLUESSEL)
    assert rc == 1, f"{bahn}: Exit {rc}\n{aus}"
    assert "0.0421 USD gekostet" in aus and "SOFT-CAP" in aus, aus
    assert _stand(repo) == "1", f"{bahn}: Ueber dem Deckel weitergeschaltet"


# --- (3) Das Closeout ---------------------------------------------------------

def test_closeout_bucht_die_bauzeile_lokal_und_der_pruefer_schweigt(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    assert _fahre(repo, "ok", log=".ralph-logs/stufe-1-20261206-120000.json").returncode == 0
    umgebung = dict(os.environ, TEAM_DOMAENEN="produkt")
    r = subprocess.run([sys.executable, str(KOSTEN), "ralph-abschluss", "--kaskade",
                        "1", "--domaene", "produkt", "--archivieren"], cwd=repo,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=umgebung)
    assert r.returncode == 0, r.stdout + r.stderr
    zeile = (repo / ".budget-ledger").read_text(encoding="utf-8").strip().splitlines()[-1]
    felder = [f.strip() for f in zeile.split("|")]
    assert felder[1:6] == ["1", "0.0000", "lokal", "produkt", "ralph"], zeile
    assert "alle 1 Stufe(n) lokal" in felder[6], zeile
    quelle = json.loads(felder[7])["quellen"][0]
    stufe = quelle["stufen"][0]
    assert stufe["stufe"] == 1 and stufe["weg"] == "lokal", quelle
    assert isinstance(stufe["sekunden"], (int, float)), quelle
    assert stufe["tokens"] == {"qwen-lokal-27b": {"input": 1200, "output": 340}}, quelle
    # Die uebrigen Zeilen der Kaskade, wie ein vollstaendiges Closeout sie
    # bucht: die Aushaertung und die Rollen (hier ohne Logs, 0 USD). Dann ist
    # der Pruefer still — die Bauzeile findet er ohne Aenderung an P1.
    for args in (["architekt-abschluss", "--usd", "1.5", "--domaene", "produkt",
                  "--kaskade", "1"],
                 ["rollen-abschluss", "--kaskade", "1", "--domaene", "produkt"]):
        b = subprocess.run([sys.executable, str(KOSTEN), *args], cwd=repo,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=umgebung)
        assert b.returncode == 0, b.stdout + b.stderr
    p = subprocess.run([sys.executable, str(KOSTEN), "ledger-pruefen", "--kaskade", "1"],
                       cwd=repo, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=umgebung)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "ralph" not in p.stdout.lower(), p.stdout


def test_gemischte_buchung_behaelt_abo_und_nennt_die_lokalen(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    assert _fahre(repo, "ok", log=".ralph-logs/stufe-1-20261206-120000.json").returncode == 0
    (repo / ".ralph-logs" / "stufe-2-20261206-130000.json").write_text(json.dumps({
        "type": "result", "subtype": "success", "is_error": False,
        "total_cost_usd": 1.25, "num_turns": 9, "result": "ok",
        "modelUsage": {"claude-sonnet-5-5": {"inputTokens": 10, "outputTokens": 5,
                                             "costUSD": 1.25}}}), encoding="utf-8")
    r = subprocess.run([sys.executable, str(KOSTEN), "ralph-abschluss", "--kaskade",
                        "1", "--domaene", "produkt"], cwd=repo, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, TEAM_DOMAENEN="produkt"))
    assert r.returncode == 0, r.stdout + r.stderr
    zeile = (repo / ".budget-ledger").read_text(encoding="utf-8").strip().splitlines()[-1]
    assert "| 1.2500 | abo |" in zeile and "davon 1 Stufe(n) lokal" in zeile, zeile


def test_die_leser_nehmen_das_lokale_log(tmp_path):
    """summe, turns, modelle und die Eichung — jedes Verb, das die Log-Ordner
    liest, mit einem lokalen Log daneben (Falle aus der Uebergabe)."""
    repo = _grundrepo(tmp_path / "repo")
    assert _fahre(repo, "ok", log=".ralph-logs/stufe-1-20261206-120000.json").returncode == 0

    def kosten(*args):
        r = subprocess.run([sys.executable, str(KOSTEN), *args], cwd=repo,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        assert "Traceback" not in r.stderr, r.stderr
        return r

    assert kosten("summe", ".ralph-logs").stdout.strip() == "0.0000"
    turns = kosten("turns", ".ralph-logs").stdout
    assert "Programm-Stufe(n), ohne Turns" in turns and "lokal" in turns, turns
    modelle = kosten("modelle", ".ralph-logs")
    assert modelle.returncode == 0, modelle.stdout
    assert "ralph (Programm, lokal) qwen-lokal-27b" in modelle.stdout, modelle.stdout
    sys.path.insert(0, str(kit_pfad("tools")))
    import kosten as k
    log = str(repo / ".ralph-logs" / "stufe-1-20261206-120000.json")
    assert k.preise_nachrechnen([log]) == [], (
        "Ein lokales Log ist kein Eichpunkt der Preistabelle.")
    assert k.eichung_je_modell([log])["ohne_preis"] == {}, (
        "Das Modell eines lokalen Logs ist keine Luecke der Preistabelle.")


def test_entfernt_gebaut_zaehlt_unter_api(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    assert _fahre(repo, "entfernt", *OPENROUTER, log=".ralph-logs/stufe-1-20261206-120000.json",
                  umgebung=SCHLUESSEL).returncode == 0
    r = subprocess.run([sys.executable, str(KOSTEN), "summe", "--split", ".ralph-logs"],
                       cwd=repo, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert r.stdout.strip() == "0.0000\t0.0421", r.stdout


# --- (4) Die Vollautomatik und die Startpruefung -----------------------------

def _vollautomatik(tmp_path, bahn, ralph_exit):
    import test_bl330_333_336_startpruefung as h330
    repo = h330._vollautomatik(tmp_path, bahn)
    if bahn == "bash":
        datei = repo / "ralph.sh"
        datei.write_text(f'#!/usr/bin/env bash\necho "STUB ralph"\nexit {ralph_exit}\n',
                         encoding="utf-8", newline="\n")
        datei.chmod(0o755)
    else:
        (repo / "ralph.ps1").write_text(
            f"[Console]::Out.WriteLine('STUB ralph')\nexit {ralph_exit}\n",
            encoding="utf-8-sig")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "ralph-stub", check=False)
    return repo, h330


@pytest.mark.parametrize("bahn", BAHNEN)
def test_vollautomatik_stoppt_bei_47_mit_eigener_zeile(tmp_path, bahn):
    repo, h330 = _vollautomatik(tmp_path, bahn, 47)
    rc, aus = h330._starte(repo, bahn, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 47, f"{bahn}: Exit {rc}\n{aus}"
    assert "Lokale Stufe nicht quittiert (Kit-BL-352)" in aus, aus
    assert "endete mit Fehler" not in aus, aus
    assert "STUB harry" not in aus, f"{bahn}: Nach 47 lief der Sweep weiter.\n{aus}"


@pytest.mark.parametrize("bahn", BAHNEN)
def test_pruefen_nennt_den_weg_des_baus(tmp_path, bahn):
    repo, h330 = _vollautomatik(tmp_path, bahn, 0)
    import test_bl330_pruefen_ohne_start as h330p
    # Ohne Bytecode: Sonst laege nach der ersten Pruefung team/tools/__pycache__
    # im Baum, und die zweite warnte zu Recht vor einem schmutzigen Baum.
    still = {"TEAM_REDTEAM_FOCUS": "Naht A", "PYTHONDONTWRITEBYTECODE": "1"}
    rc, aus = h330p._pruefe(repo, bahn, "--pruefen", **still)
    assert rc == 0 and "der Bau entfernt, über die Agenten-CLI" in aus, aus
    rc, aus = h330p._pruefe(repo, bahn, "--pruefen", TEAM_WEG_RALPH="lokal",
                            TEAM_PROGRAMM_BAU="werkbank bau {plan} {stufe}", **still)
    # Welle S3: Der Weg kommt hier aus der Umgebung, und das steht dabei.
    assert rc == 0 and ("der Bau lokal (Umgebung, TEAM_WEG_RALPH), je Stufe: "
                        "werkbank bau {plan} {stufe}") in aus, aus
    rc, aus = h330p._pruefe(repo, bahn, "--pruefen", TEAM_WEG_RALPH="lokal", **still)
    assert rc == 2 and "TEAM_PROGRAMM_BAU ist leer" in aus, aus


def test_startpruefung_lehnt_ab_und_schweigt_im_normalfall(tmp_path):
    import test_bl330_333_336_startpruefung as h330
    repo = h330._repo(tmp_path)
    rc, aus = h330._voll(repo, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0 and "TEAM_WEG_RALPH" not in aus, aus
    rc, aus = h330._voll(repo, TEAM_REDTEAM_FOCUS="Naht A", TEAM_WEG_RALPH="lokal",
                         TEAM_PROGRAMM_BAU="x {plan} {stufe}",
                         TEAM_PROGRAMM_BAU_FRIST="drei Stunden")
    assert rc == 2 and "keine Zahl in Sekunden" in aus, aus
    rc, aus = h330._pruefe(repo, "plan", TEAM_WEG_RALPH="lokal")
    assert rc == 2 and "TEAM_PROGRAMM_BAU ist leer" in aus, aus
    rc, aus = h330._voll(repo, "2", TEAM_REDTEAM_FOCUS="Naht A", TEAM_WEG_RALPH="lokl")
    assert rc == 0, f"Ab Phase 2 baut niemand — der Weg ist egal.\n{aus}"


# --- (5) Leseschutz der Abnahmequellen (BL-352 (3)) --------------------------

@pytest.mark.parametrize("bahn", BAHNEN)
@pytest.mark.parametrize("weg,erwartet", [("lokal", "a.md */stufe-*/*"),
                                          ("entfernt", "a.md")])
def test_die_pruefrollen_sehen_die_quellen_als_fremd(tmp_path, bahn, weg, erwartet):
    _bahn_bereit(bahn)
    repo = tmp_path / "repo"
    repo.mkdir()
    kopiere_team_namensraum(repo / "team")
    schale = conftest.Schale(bahn)
    schale.config_schreiben(repo, {"TEAM_DOMAENEN": "produkt",
                                   "TEAM_PLAN_ORDNER": "plans/",
                                   "TEAM_PLAN_ORDNER_BESTAND": "a.md",
                                   "TEAM_WEG_RALPH": weg})
    r = schale.lauf([conftest.Variable("TEAM_PLAN_ORDNER_FREMD")], cwd=repo,
                    lib=repo / "team" / schale.lib_name)
    assert r.stdout.strip() == erwartet, f"{bahn}/{weg}: {r.stdout}{r.stderr}"


def test_der_statusbericht_schweigt_zu_den_quellen(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    werkzeug = kit_pfad("tools", "schreibzone.py")

    def zone(bestand):
        return subprocess.run([sys.executable, str(werkzeug), "pruefen",
                               "--plan-ordner", "plans/", "--bestand", bestand],
                              cwd=repo, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")

    assert "stufe-1/tests/test_zaehler.py" in zone("").stdout, (
        "Vorbedingung: ohne den Eintrag nennt der Hinweis die Quelle.")
    r = zone("*/stufe-*/*")
    assert r.returncode == 0 and r.stdout == "", r.stdout


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
