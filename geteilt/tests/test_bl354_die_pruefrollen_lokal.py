#!/usr/bin/env python3
"""BL-354 (Welle S2 von Skizze H), BL-364: die Pruefrollen lokal.

DIE LAGE (`Feld H`)
    Harry, Marv, Frank und Axel liefen dort zuletzt lokal, je ueber ein Verb
    einer Werkbank (`harry`, `marv`, `frank`, `axel`) — von Hand, neben dem
    Kit: Der Mensch startete jedes Verb, setzte die Staende und buchte
    nichts. Das Kit kannte fuer die Pruefrollen nur die Agenten-CLI.

WAS GEBAUT IST (Uebergabe, S2; die drei Fragen vor S2 am 2026-12-06 wie
empfohlen entschieden)
    * `TEAM_WEG_HARRY`, `_MARV`, `_FRANK`, `_AXEL` (`entfernt` Default,
      `lokal`), `TEAM_PROGRAMM_<ROLLE>` (`{plan}` und `{von}` fuer die Sweeps,
      `{hm}` fuer Frank und Axel), `TEAM_PROGRAMM_ROLLEN_FRIST`,
      `TEAM_PROGRAMM_PROTOKOLL`.
    * `programmstufe.py rolle`: vorab die Platzhalter, die festen Pfade des
      Programms und ein sauberer Baum (Exit 2); Stub, Frist, Abbruch wie beim
      Bau; danach die Quittung (Zone, Baum, Abnahmetests, Exit 0 mit Commit —
      sonst 47) und die Abbildung des Programm-Exits auf den Ausgang der
      Rolle. Den Stand der Sweeps fuehrt das Kit, die Token kommen aus dem
      Protokoll des Programms.
    * Die Einstiege der Rollen rufen es bei `lokal`; Frank prueft danach den
      Dreisatz wie heute. Die Fix-Phase kennt 46 von Axel, 2 und 47 von
      allen Rollen.
    * Die Startpruefung verlangt bei lokalen Sweeps den fokus-Zaun des Plans
      statt `TEAM_REDTEAM_FOCUS` und lehnt unbekannte Wege, fehlende Befehle
      und Projekte ab, deren Pfade nicht zu denen des Programms passen.
    * `kosten.py`: Die Zeile der Rollen traegt `auth` `lokal`, je Lauf Rolle,
      Weg, Sekunden und Token im Quellenfeld (`laeufe`).

DIE ATTRAPPE
    `werkzeug/rolle.py <rolle> <argumente…> <art>` schreibt, wie die Werkbank
    schreibt: Fundblock und Auftrag fuer Frank (Commits `docs(frank)` und
    `docs(beute)`), Fix mit Trailern und den Eintrag unter `### Fixes`, Akte
    und Status — und je Anfrage eine Zeile in `notizen/protokoll.jsonl`. Sie
    haelt ihre Argumente in `.attrappe-<rolle>` fest, damit ein Fall zeigen
    kann, was sie bekam und ob sie lief.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import (entrypoint_pfad, kit_pfad, kopiere_team_namensraum,  # noqa: E402
                      ueberspringe_ohne_bahn, verlange_bash, verlange_pwsh,
                      werkzeug_wert)

WERKZEUG = kit_pfad("tools", "programmstufe.py")
KOSTEN = kit_pfad("tools", "kosten.py")
STARTPRUEFUNG = kit_pfad("tools", "startpruefung.py")
PLAN = "plans/team-kaskade-7-zaehler.md"
STAMM = "plans/team-kaskade-7-zaehler"
QUELLE = f"{STAMM}/stufe-1/tests/test_zaehler.py"
BAHNEN = ("bash", "pwsh")
LF = b"\n"

PLAN_TEXT = ("# Kaskade 7 — Zaehler\nRALPH_CAP=1\n\n"
             "## Stufe 1 — Der Zaehler\n\nBaut `src/zaehler.py`.\n\n"
             "```fokus\n"
             "naht: zaehler.zaehle: gibt genau 1 zurueck\n"
             "bewusst: doppelt bleibt, wie es ist\n"
             "marv: leere Eingabe\n"
             "```\n")
ABNAHME = ("from src.zaehler import zaehle\n\n\n"
           "def test_zaehlt():\n    assert zaehle() == 1\n")
CHANGELOG = ("# Changelog\n\n## [Unreleased]\n\n### Added\n\n### Fixes\n\n"
             "## [0.1.0] — 2026-11-01\n\n### Added\n\n- Alt.\n")
BEUTEBUCH = "# Beutebuch\n\n## Funde\n"
FUND = ("\n### HM-1 — Doppelt zaehlt falsch\n"
        "- **Angreifer**: Harry (lokal)\n"
        "- **Schweregrad**: mittel\n"
        "- **Status**: {status}\n"
        "- **Stand**: 2026-12-06 — lokal (werkbank.py harry), Punkt 1\n"
        "- **Reproschritte**: 1. `doppelt()` aufrufen\n"
        "- **Erwartung**: Zusicherung \"doppelt gibt 2\": `doppelt()` ist 2\n"
        "- **Realität**: `doppelt()` gibt 3\n"
        "- **Ort des Fixes**: `src/zaehler.py` (`doppelt`)\n"
        "- **Reproducer-Test**: `tests/test_hm1_zaehler.py`\n")
GITIGNORE = (".team-logs/\n.ralph-logs/\n.ralph-state\n.ralph-plan\n.harry-state\n"
             ".marv-state\n.vollautomatik-state\n.ralph-uebersprungen\n"
             ".team-gate-rot\n.team-focus-harry\n.team-focus-marv\n"
             ".frank-attempts\n.budget-ledger.lock\n.team-loop.lock\n"
             ".team-loop.lock.d/\n.team-protokolle/\n__pycache__/\n/notizen/\n"
             ".attrappe-*\n.cli-lief\n")

ATTRAPPE = r'''import json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")  # wie werkbank.py: Unter Windows ginge sonst cp1252 in die Pipe
rolle, art, args = sys.argv[1], sys.argv[-1], sys.argv[2:-1]
with open(f".attrappe-{rolle}", "a", encoding="utf-8") as fh:
    fh.write(" ".join(args) + "\n")
print(f"Attrappe {rolle}: {' '.join(args)} ({art})", flush=True)
BB = "plans/beutebuch.md"


def git(*a):
    subprocess.run(["git", *a], check=True, capture_output=True)


def protokoll(name, prompt, ausgabe, denken, modell="lokal/qwen-test-27b"):
    os.makedirs("notizen", exist_ok=True)
    with open(os.path.join("notizen", "protokoll.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"zeit": "2026-12-06T12:00:00+01:00", "quelle": "x",
                             "art": name, "modell": modell, "ergebnis": "ok",
                             "grund": "", "exit": 0, "sekunden": 1.0,
                             "prompt_token": prompt, "ausgabe_token": ausgabe,
                             "denk_token": denken, "versuch": 1, "commit": None}) + "\n")


def buch():
    with open(BB, encoding="utf-8") as fh:
        return fh.read()


def schreibe(pfad, text):
    os.makedirs(os.path.dirname(pfad) or ".", exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def status_von(hm):
    im = False
    for z in buch().split("\n"):
        if z.startswith("### "):
            im = z.startswith(f"### {hm} ")
        elif im and z.startswith("- **Status**:"):
            return z.split(":", 1)[1].strip()
    return None


def status(hm, neu):
    zeilen, im = buch().split("\n"), False
    for i, z in enumerate(zeilen):
        if z.startswith("### "):
            im = z.startswith(f"### {hm} ")
        elif im and z.startswith("- **Status**:"):
            zeilen[i] = f"- **Status**: {neu}"
    schreibe(BB, "\n".join(zeilen))


def naechste():
    nummern = [int(n) for n in re.findall(r"^### HM-(\d+)", buch(), re.M)]
    return f"HM-{max(nummern, default=0) + 1}"


if rolle in ("harry", "marv"):
    protokoll(rolle, 900, 150, 40)
    if art == "fund":
        hm = naechste()
        nr = hm.split("-")[1]
        block = ("\n### " + hm + " — Doppelt zaehlt falsch\n- **Angreifer**: Harry (lokal)\n"
                 "- **Schweregrad**: mittel\n- **Status**: an Frank übergeben\n"
                 "- **Stand**: 2026-12-06 — lokal (werkbank.py harry), Punkt 1\n"
                 "- **Reproschritte**: 1. `doppelt()` aufrufen\n"
                 "- **Erwartung**: Zusicherung \"doppelt gibt 2\": `doppelt()` ist 2\n"
                 "- **Realität**: `doppelt()` gibt 3\n"
                 "- **Ort des Fixes**: `src/zaehler.py` (`doppelt`)\n"
                 f"- **Reproducer-Test**: `tests/test_hm{nr}_zaehler.py`\n")
        schreibe(BB, buch().rstrip("\n") + "\n" + block)
        auftrag = f"plans/frank/hm-{nr}.md"
        quelle = f"plans/frank/hm-{nr}/stufe-1/tests/test_hm{nr}_zaehler.py"
        schreibe(auftrag, f"# Frank lokal: {hm}\n")
        schreibe(quelle, "def test_x():\n    assert False\n")
        git("add", "--", auftrag, quelle)
        git("commit", "-q", "-m", f"docs(frank): {hm} Auftrag und Reproducer-Test für Frank lokal")
        git("add", "--", BB)
        git("commit", "-q", "-m", f"docs(beute): Harry lokal: {hm} — Doppelt zaehlt falsch")
        print(f"Punkt 1: Fund {hm}", flush=True)
        print("Punkt 2: geprüft, ohne Befund", flush=True)
    elif art == "ohne":
        print("Punkt 1: geprüft, ohne Befund", flush=True)
    elif art == "an-max":
        print("Punkt 1: an Max — auch in Teilen ohne Antwort (Teil 1 von 2): leere Antwort", flush=True)
        print("Punkt 2: geprüft, ohne Befund", flush=True)
        sys.exit(7)
    elif art == "falsch":
        print(f"werkbank: {rolle}: fokus: keine naht", file=sys.stderr, flush=True)
        sys.exit(3)
    elif art == "lmstudio":
        print("Punkt 1: Halt, LM Studio: nicht erreichbar", flush=True)
        sys.exit(4)
    elif art == "uebergriff":
        schreibe("src/zaehler.py", "def zaehle():\n    return 1\n# vom Sweep\n")
        git("add", "--", "src/zaehler.py")
        git("commit", "-q", "-m", "docs(beute): Harry lokal: nichts")
    elif art == "abnahme":
        with open(sys.argv[2][:-3] + "/stufe-1/tests/test_zaehler.py", "a", encoding="utf-8") as fh:
            fh.write("# vom Sweep geaendert\n")
        git("add", "-A", "plans")
        git("commit", "-q", "-m", "docs(beute): Harry lokal: Abnahme angefasst")
    elif art == "schmutzig":
        schreibe("liegt-herum.txt", "x\n")
    sys.exit(0)

hm = args[0]
nr = hm.split("-")[1]
if rolle == "frank":
    if art == "status":
        art = "ok" if status_von(hm) == "Fix-Plan liegt vor" else "an-axel"
    protokoll("abnahme", 800, 200, 50)
    if art == "ok":
        ziel = f"tests/test_hm{nr}_zaehler.py"
        schreibe(ziel, "from src.zaehler import doppelt\n\n\ndef test_doppelt():\n    assert doppelt() == 2\n")
        schreibe("src/zaehler.py", "def zaehle():\n    return 1\n\n\ndef doppelt():\n    return 2\n")
        git("add", "--", "src/zaehler.py", ziel)
        git("commit", "-q", "-m",
            f"fix(uat): Doppelt zaehlt richtig ({hm})\n\nGebaut von der Werkbank.\n\n"
            f"Werkbank-Plan: plans/frank/hm-{nr}.md, Stufe 1\n"
            "Werkbank-Modell: lokal/qwen-test-27b\n"
            "Werkbank-Token: prompt 2000, ausgabe 300, denken 100\n")
        protokoll("bau", 2000, 300, 100)
        kurz = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True,
                              text=True, encoding="utf-8", errors="replace").stdout.strip()
        with open("CHANGELOG.md", encoding="utf-8") as fh:
            text = fh.read()
        text = text.replace("### Fixes\n", f"### Fixes\n\n- **Doppelt zaehlt richtig ({hm}, {kurz}).** "
                            f"Behoben von Frank lokal (werkbank.py frank); Nachweis `{ziel}`.\n", 1)
        schreibe("CHANGELOG.md", text)
        status(hm, f"erledigt (Frank-Fix, {kurz})")
        git("add", "--", "CHANGELOG.md", BB)
        git("commit", "-q", "-m", f"docs: {hm} erledigt, CHANGELOG ({hm})")
        sys.exit(0)
    if art in ("an-axel", "zu-lang", "an-mensch"):
        neu = "an Mensch eskaliert" if art == "an-mensch" else "an Axel übergeben"
        code = 7 if art == "zu-lang" else 6
        status(hm, neu)
        git("add", "--", BB)
        git("commit", "-q", "-m", f"docs(beute): {hm} {neu} (Frank lokal Exit {code})")
        print(f"{hm}: nicht behoben (bau Exit {code})", file=sys.stderr, flush=True)
        sys.exit(code)
    if art == "falsch":
        print(f"werkbank: frank: {hm}: der Fund nennt keine vorhandene Datei unter src/",
              file=sys.stderr, flush=True)
        sys.exit(3)
    if art == "lmstudio":
        sys.exit(4)
    if art == "ohne-dreisatz":
        schreibe("src/zaehler.py", "def zaehle():\n    return 1\n# halb\n")
        git("add", "--", "src/zaehler.py")
        git("commit", "-q", "-m", f"docs: halb ({hm})")
        sys.exit(0)

if rolle == "axel":
    protokoll("axel", 1500, 400, 120, modell=os.environ.get("ATTRAPPE_MODELL", "lokal/qwen-test-27b"))
    if art in ("keine-akte", "an-max"):
        sys.exit(6 if art == "keine-akte" else 7)
    akten = "plans/ermittlungsakten"
    os.makedirs(akten, exist_ok=True)
    ax = 1 + max([int(m.group(1)) for m in (re.fullmatch(r"AX-(\d+)\.md", n)
                  for n in os.listdir(akten)) if m] or [0])
    akte = f"{akten}/AX-{ax}.md"
    schreibe(akte, f"# AX-{ax} — Doppelt (Bezug: {hm})\n\n## Root-Cause\n\nUrsache: Code.\n\n"
                   "## Warum Franks Versuche scheiterten\n\nFalsche Stelle.\n\n"
                   "## Schrittweiser Fix-Plan\n\n1. `doppelt` gibt 2.\n")
    neu = {"ok": "Fix-Plan liegt vor", "mensch": "an Mensch eskaliert",
           "doppel": f"überholt (Doppel von HM-9, AX-{ax})", "test-neu": "Fix-Plan liegt vor",
           "uebergriff": "Fix-Plan liegt vor"}[art]
    status(hm, neu)
    pfade = [akte, BB]
    if art == "test-neu":
        schreibe("tests/test_bestand.py", "def test_bestand():\n    assert True  # neu\n")
        pfade.append("tests/test_bestand.py")
    if art == "uebergriff":
        schreibe("src/zaehler.py", "def zaehle():\n    return 1\n# von Axel\n")
        pfade.append("src/zaehler.py")
    git("add", "--", *pfade)
    git("commit", "-q", "-m", f"docs(akte): AX-{ax} zu {hm} — Ursache Code, {neu}")
    sys.exit(0)
sys.exit(1)
'''


def _git(repo, *args, check=True):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          check=check).stdout.strip()


def _befehl(rolle, art):
    platz = "{plan} {von}" if rolle in ("harry", "marv") else "{hm}"
    return f"{conftest.PYTHON_BEFEHL} werkzeug/rolle.py {rolle} {platz} {art}"


def _grundrepo(repo, fund_status=None, changelog=CHANGELOG, gitignore=GITIGNORE):
    """Plan mit fokus-Zaun und Abnahmequelle, Code nach Stufe 1, Beutebuch,
    CHANGELOG und Attrappe — zwei Commits: der Plan, dann der Bau."""
    for ordner in ("src", "tests", "plans", "werkzeug"):
        (repo / ordner).mkdir(parents=True, exist_ok=True)
    (repo / "src" / "__init__.py").write_bytes(b"")
    (repo / "tests" / "test_bestand.py").write_bytes(
        b"def test_bestand():" + LF + b"    assert True" + LF)
    (repo / "CHANGELOG.md").write_bytes(changelog.encode("utf-8"))
    buch = BEUTEBUCH + (FUND.format(status=fund_status) if fund_status else "")
    (repo / "plans" / "beutebuch.md").write_bytes(buch.encode("utf-8"))
    (repo / PLAN).write_bytes(PLAN_TEXT.encode("utf-8"))
    (repo / QUELLE).parent.mkdir(parents=True, exist_ok=True)
    (repo / QUELLE).write_bytes(ABNAHME.encode("utf-8"))
    (repo / "werkzeug" / "rolle.py").write_text(ATTRAPPE, encoding="utf-8", newline="\n")
    (repo / ".ralph-plan").write_bytes(PLAN.encode("utf-8") + LF)
    (repo / ".ralph-state").write_bytes(b"2" + LF)
    (repo / ".gitignore").write_bytes(gitignore.encode("utf-8"))
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"],
                   ["config", "user.name", "T"],
                   ["config", "core.autocrlf", "false"], ["add", "-A"],
                   ["commit", "-qm", "plan: Kaskade 7"]):
        _git(repo, *befehl)
    (repo / "src" / "zaehler.py").write_bytes(
        b"def zaehle():" + LF + b"    return 1" + LF + LF + LF
        + b"def doppelt():" + LF + b"    return 3" + LF)
    shutil.copy(repo / QUELLE, repo / "tests" / "test_zaehler.py")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "feat(stufe1): Der Zaehler")
    return repo


# Die Werte, die die Bibliothek dem Werkzeug mitgibt — hier von Hand.
UMGEBUNG = {"TEAM_PRODUKTIVCODE": "src/", "TEAM_TEST_ORDNER": "tests/",
            "TEAM_PLAN_ORDNER": "plans/", "TEAM_BEUTEBUCH": "plans/beutebuch.md",
            "TEAM_ERMITTLUNGSAKTEN": "plans/ermittlungsakten",
            "TEAM_CHANGELOG": "CHANGELOG.md", "TEAM_FIX_PRAEFIX": "fix(uat)"}


# --- (1) Das Werkzeug, ohne Bahn ---------------------------------------------

def _rolle(repo, rolle, art, *zusatz, befehl=None, log=None, umgebung=None,
           protokoll="notizen/protokoll.jsonl"):
    if not WERKZEUG.is_file():
        pytest.fail(f"{WERKZEUG.name} fehlt")
    (repo / ".team-logs").mkdir(exist_ok=True)
    log = log or f".team-logs/{rolle}-20261206-120000.json"
    argumente = ["rolle", "--rolle", rolle, "--befehl",
                 befehl if befehl is not None else _befehl(rolle, art),
                 "--log", log, "--protokoll", protokoll]
    if rolle in ("harry", "marv", "axel"):
        argumente += ["--zone", "^(tests/|plans/)"]
    if rolle in ("harry", "marv"):
        argumente += ["--plan", PLAN, "--stand-datei", f".{rolle}-state"]
    else:
        argumente += ["--hm", "HM-1"]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for name in list(env):
        if name.startswith("TEAM_") and name != "TEAM_PYTHON":
            env.pop(name)
    env.update(UMGEBUNG)
    env.update(umgebung or {})
    return subprocess.run([sys.executable, str(WERKZEUG), *argumente, *zusatz],
                          cwd=repo, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, timeout=300)


def _log(repo, name):
    return json.loads((repo / ".team-logs" / name).read_text(encoding="utf-8"))


def _status(repo, hm="HM-1"):
    im = False
    for zeile in (repo / "plans" / "beutebuch.md").read_text(encoding="utf-8").split("\n"):
        if zeile.startswith("### "):
            im = zeile.startswith(f"### {hm} ")
        elif im and zeile.startswith("- **Status**:"):
            return zeile.split(":", 1)[1].strip()
    return None


def test_sweep_mit_fund_setzt_den_stand_und_zaehlt_die_token(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    kopf = _git(repo, "rev-parse", "HEAD")
    plan_commit = _git(repo, "rev-parse", "HEAD~1")
    r = _rolle(repo, "harry", "fund")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Attrappe harry:" in r.stdout, (
        "Die Ausgabe des Programms kam nicht auf die Konsole.\n" + r.stdout)
    assert (repo / ".harry-state").read_text(encoding="utf-8").strip() == kopf, (
        "Der Stand gehoert dem Kit: nach Ausgang 0 der HEAD vor dem Lauf.")
    argumente = (repo / ".attrappe-harry").read_text(encoding="utf-8").split()
    assert argumente == [PLAN, plan_commit], (
        f"Ohne Stand beginnt der Sweep beim Commit, der den Plan anlegte: {argumente}")
    d = _log(repo, "harry-20261206-120000.json")
    assert (d["type"], d["subtype"], d["is_error"]) == ("result", "success", False)
    assert d["team_rolle"] == "harry" and d["team_weg"] == "lokal", d
    assert d["total_cost_usd"] == 0 and d["num_turns"] == 0
    assert "team_versuch" not in d, "Der Stub wurde nicht durch das Ergebnis ersetzt."
    p = d["team_programm"]
    assert p["exit"] == 0 and p["ausgang"] == 0 and p["quittiert"] and p["stand_gesetzt"]
    assert p["token_quelle"] == "protokoll", p
    assert p["token"] == {"prompt": 900, "ausgabe": 150, "denken": 40}, p
    assert d["modelUsage"]["lokal/qwen-test-27b"]["inputTokens"] == 900
    assert [c["betreff"] for c in p["commits"]] == [
        "docs(frank): HM-1 Auftrag und Reproducer-Test für Frank lokal",
        "docs(beute): Harry lokal: HM-1 — Doppelt zaehlt falsch"]
    assert "ABDECKUNG 1: Fund HM-1" in d["result"], d["result"]
    assert "ABDECKUNG 2: geprüft, ohne Befund" in d["result"], d["result"]
    assert (repo / ".team-logs" / "harry-20261206-120000.ausgabe").is_file()


def test_sweep_mit_stand_nimmt_ihn_als_von(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    plan_commit = _git(repo, "rev-parse", "HEAD~1")
    (repo / ".marv-state").write_text(plan_commit + "\n", encoding="utf-8")
    r = _rolle(repo, "marv", "ohne")
    assert r.returncode == 0, r.stdout + r.stderr
    argumente = (repo / ".attrappe-marv").read_text(encoding="utf-8").split()
    assert argumente == [PLAN, plan_commit], argumente
    assert "Lokal" not in r.stderr


def test_sweep_an_max_zaehlt_als_gelaufen_und_nennt_den_punkt(tmp_path):
    """Exit 7 (ein Punkt blieb auch in Teilen ohne Antwort): Der Sweep zaehlt
    als gelaufen, der Abschlussbericht nennt den Punkt (Entscheid des Owners
    2026-12-06)."""
    repo = _grundrepo(tmp_path / "repo")
    kopf = _git(repo, "rev-parse", "HEAD")
    r = _rolle(repo, "harry", "an-max")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (repo / ".harry-state").read_text(encoding="utf-8").strip() == kopf
    p = _log(repo, "harry-20261206-120000.json")["team_programm"]
    assert p["exit"] == 7 and p["an_max"] == [
        "ABDECKUNG 1: an Max — auch in Teilen ohne Antwort (Teil 1 von 2): leere Antwort"], p
    abdeckung = subprocess.run([sys.executable, str(KOSTEN), "abdeckung", ".team-logs"],
                               cwd=repo, capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
    assert "⚠ ABDECKUNG 1: an Max" in abdeckung.stdout, abdeckung.stdout


@pytest.mark.parametrize("art,ausgang,grund", [
    ("falsch", 2, "lehnte ab, bevor es das Modell fragte"),
    ("lmstudio", 42, "erreichte das lokale Modell nicht"),
    ("uebergriff", 47, "ausserhalb seiner Zone committet"),
    ("abnahme", 47, "ändert Abnahmetests des Architekten"),
    ("schmutzig", 47, "nicht sauber"),
])
def test_sweep_ausgaenge(tmp_path, art, ausgang, grund):
    repo = _grundrepo(tmp_path / "repo")
    kopf = _git(repo, "rev-parse", "HEAD")
    r = _rolle(repo, "harry", art)
    assert r.returncode == ausgang, f"{art}: Exit {r.returncode}\n{r.stdout}{r.stderr}"
    assert grund in r.stdout + r.stderr, f"{art}:\n{r.stdout}{r.stderr}"
    assert not (repo / ".harry-state").exists(), f"{art}: Der Stand wurde gesetzt."
    if art in ("uebergriff", "abnahme"):
        assert _git(repo, "rev-parse", "HEAD") != kopf, (
            f"{art}: Der Commit des Programms wurde zurueckgerollt — entschieden "
            f"ist: kein Rollback, der Mensch entscheidet.")


@pytest.mark.parametrize("fall,grund", [
    ("ohne_platzhalter", "traegt {von} nicht"),
    ("produktivcode", "die Werkbank erwartet 'src'"),
    ("notizen", "notizen/ steht nicht in der .gitignore"),
    ("schmutzig", "nicht sauber"),
])
def test_vorab_laeuft_das_programm_nicht(tmp_path, fall, grund):
    gitignore = GITIGNORE.replace("/notizen/\n", "") if fall == "notizen" else GITIGNORE
    repo = _grundrepo(tmp_path / "repo", gitignore=gitignore)
    befehl, umgebung = None, None
    if fall == "ohne_platzhalter":
        befehl = f"{conftest.PYTHON_BEFEHL} werkzeug/rolle.py harry {{plan}} x ohne"
    if fall == "produktivcode":
        umgebung = {"TEAM_PRODUKTIVCODE": "app/"}
    if fall == "schmutzig":
        (repo / "notiz.md").write_text("fremde Arbeit\n", encoding="utf-8")
    r = _rolle(repo, "harry", "ohne", befehl=befehl, umgebung=umgebung)
    assert r.returncode == 2, f"{fall}: Exit {r.returncode}\n{r.stdout}{r.stderr}"
    assert grund in r.stderr, f"{fall}:\n{r.stderr}"
    assert "Das Programm lief nicht" in r.stderr, r.stderr
    assert not (repo / ".attrappe-harry").exists(), f"{fall}: Das Programm lief."
    assert not (repo / ".team-logs" / "harry-20261206-120000.json").exists(), (
        f"{fall}: Ohne Lauf darf kein Stub liegen bleiben.")


def test_frank_vorab_verlangt_fixes_im_unreleased_block(tmp_path):
    ohne = CHANGELOG.replace("### Fixes\n\n", "")
    repo = _grundrepo(tmp_path / "repo", fund_status="an Frank übergeben", changelog=ohne)
    r = _rolle(repo, "frank", "ok")
    assert r.returncode == 2, r.stdout + r.stderr
    assert "fehlt '### Fixes'" in r.stderr, r.stderr
    assert not (repo / ".attrappe-frank").exists()


@pytest.mark.parametrize("art,ausgang,status", [
    ("ok", 0, "erledigt (Frank-Fix, "),
    ("an-axel", 1, "an Axel übergeben"),
    ("an-mensch", 46, "an Mensch eskaliert"),
    ("zu-lang", 46, "an Mensch eskaliert"),
    ("falsch", 5, "an Frank übergeben"),
    ("lmstudio", 42, "an Frank übergeben"),
])
def test_frank_ausgaenge(tmp_path, art, ausgang, status):
    repo = _grundrepo(tmp_path / "repo", fund_status="an Frank übergeben")
    r = _rolle(repo, "frank", art)
    assert r.returncode == ausgang, f"{art}: Exit {r.returncode}\n{r.stdout}{r.stderr}"
    assert (_status(repo) or "").startswith(status), f"{art}: {_status(repo)}"
    assert _git(repo, "status", "--porcelain") == "", f"{art}: Baum nicht sauber"
    if art == "zu-lang":
        # Exit 7 heisst im Kit: an den Menschen — das Programm hatte den Fund
        # an Axel gegeben, das Kit setzt den Status und committet ihn.
        assert _git(repo, "log", "-1", "--format=%s").startswith(
            "docs(beute): HM-1 an Mensch eskaliert (Frank lokal Exit 7"), _git(repo, "log", "-3")
        assert "Frank lokal endete mit Exit 7" in (
            repo / "plans" / "beutebuch.md").read_text(encoding="utf-8")


def test_frank_token_aus_dem_protokoll_ohne_doppelte_zaehlung(tmp_path):
    """Der Fix-Commit traegt die Token des Baus im Trailer, das Protokoll
    dieselben dazu und die des Testschreibers — gezaehlt wird das Protokoll,
    der Trailer nicht noch einmal."""
    repo = _grundrepo(tmp_path / "repo", fund_status="an Frank übergeben")
    assert _rolle(repo, "frank", "ok").returncode == 0
    p = _log(repo, "frank-20261206-120000.json")["team_programm"]
    assert p["token"] == {"prompt": 2800, "ausgabe": 500, "denken": 150}, p
    assert p["token_quelle"] == "protokoll"


def test_frank_ohne_protokoll_nimmt_die_trailer(tmp_path):
    repo = _grundrepo(tmp_path / "repo", fund_status="an Frank übergeben")
    assert _rolle(repo, "frank", "ok", protokoll="").returncode == 0
    d = _log(repo, "frank-20261206-120000.json")
    assert d["team_programm"]["token"] == {"prompt": 2000, "ausgabe": 300, "denken": 100}
    assert d["team_programm"]["token_quelle"] == "trailer"


@pytest.mark.parametrize("art,ausgang,status", [
    ("ok", 0, "Fix-Plan liegt vor"),
    ("mensch", 46, "an Mensch eskaliert"),
    ("doppel", 0, "überholt (Doppel von HM-9"),
    ("keine-akte", 1, "an Axel übergeben"),
    ("an-max", 46, "an Mensch eskaliert"),
    ("test-neu", 0, "Fix-Plan liegt vor"),
    ("uebergriff", 47, "Fix-Plan liegt vor"),
])
def test_axel_ausgaenge(tmp_path, art, ausgang, status):
    repo = _grundrepo(tmp_path / "repo", fund_status="an Axel übergeben")
    r = _rolle(repo, "axel", art)
    assert r.returncode == ausgang, f"{art}: Exit {r.returncode}\n{r.stdout}{r.stderr}"
    assert (_status(repo) or "").startswith(status), f"{art}: {_status(repo)}"
    if art == "uebergriff":
        assert "ausserhalb seiner Zone committet" in r.stderr, r.stderr


def test_ein_modell_ueber_openrouter_heisst_entfernt(tmp_path):
    """Seit Welle S3 heisst dieser Weg `openrouter` und ist bestellt
    (`--weg openrouter`); lokal bestellt haelt derselbe Lauf an (siehe
    test_bl354_s3_der_zuruf)."""
    repo = _grundrepo(tmp_path / "repo", fund_status="an Axel übergeben")
    r = _rolle(repo, "axel", "ok", "--weg", "openrouter",
               umgebung={"ATTRAPPE_MODELL": "openrouter/qwen/qwen3.8-27b",
                         "OPENROUTER_API_KEY": "sk-or-attrappe"})
    assert r.returncode == 0, r.stdout + r.stderr
    assert _log(repo, "axel-20261206-120000.json")["team_weg"] == "openrouter"


def test_fokus_zaun_wie_die_werkbank_ihn_liest():
    sys.path.insert(0, str(kit_pfad("tools")))
    import programmstufe
    naht, bewusst, marv = programmstufe.fokus_zaun(PLAN_TEXT)
    assert naht == ["zaehler.zaehle: gibt genau 1 zurueck"] and bewusst and marv
    for text, grund in (("# Plan\n", "gefunden: 0"),
                        (PLAN_TEXT + PLAN_TEXT, "gefunden: 2"),
                        ("```fokus\nbewusst: x\n```\n", "keine Zeile naht:"),
                        ("```fokus\nnaht: x\nsonst etwas\n```\n", "unbekannte Zeile"),
                        ("```fokus\nnaht: x\n", "nicht geschlossen")):
        with pytest.raises(ValueError, match=grund):
            programmstufe.fokus_zaun(text)
    # Ein fokus-Zaun IN einem anderen Zaun zaehlt nicht.
    eingebettet = "````markdown\n```fokus\nnaht: x\n```\n````\n" + PLAN_TEXT
    assert programmstufe.fokus_zaun(eingebettet)[0] == ["zaehler.zaehle: gibt genau 1 zurueck"]


# --- (2) Das Closeout und die Leser ------------------------------------------

def test_closeout_bucht_die_rollenzeile_lokal(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    assert _rolle(repo, "harry", "fund").returncode == 0
    assert _rolle(repo, "frank", "ok", log=".team-logs/frank-HM-1-20261206-130000.json"
                  ).returncode == 0
    umgebung = dict(os.environ, TEAM_DOMAENEN="produkt")
    r = subprocess.run([sys.executable, str(KOSTEN), "rollen-abschluss", "--kaskade", "7",
                        "--domaene", "produkt"], cwd=repo, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=umgebung)
    assert r.returncode == 0, r.stdout + r.stderr
    zeile = (repo / ".budget-ledger").read_text(encoding="utf-8").strip().splitlines()[-1]
    felder = [f.strip() for f in zeile.split("|")]
    assert felder[1:6] == ["7", "0.0000", "lokal", "produkt", "roles"], zeile
    assert "alle 2 Lauf/Laeufe lokal" in felder[6], zeile
    laeufe = json.loads(felder[7])["quellen"][0]["laeufe"]
    assert [(l["rolle"], l["weg"]) for l in laeufe] == [("frank", "lokal"),
                                                        ("harry", "lokal")], laeufe
    assert laeufe[1]["tokens"] == {"lokal/qwen-test-27b": {"input": 900, "output": 150}}
    turns = subprocess.run([sys.executable, str(KOSTEN), "turns", ".team-logs"], cwd=repo,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
    assert "2 Programm-Lauf/Laeufe, ohne Turns" in turns.stdout, turns.stdout


# --- (3) Die Startpruefung ---------------------------------------------------

def _startpruefung(repo, phase="1", **werte):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for name in list(env):
        if name.startswith("TEAM_") and name != "TEAM_PYTHON":
            env.pop(name)
    env.update(UMGEBUNG)
    env.update(werte)
    r = subprocess.run([sys.executable, str(STARTPRUEFUNG), "vollautomatik",
                        "--ab-phase", phase], cwd=repo, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env)
    return r.returncode, r.stdout + r.stderr


ALLE_LOKAL = {"TEAM_WEG_HARRY": "lokal", "TEAM_WEG_MARV": "lokal",
              "TEAM_WEG_FRANK": "lokal", "TEAM_WEG_AXEL": "lokal",
              "TEAM_PROGRAMM_HARRY": "w harry {plan} {von}",
              "TEAM_PROGRAMM_MARV": "w marv {plan} {von}",
              "TEAM_PROGRAMM_FRANK": "w frank {hm}", "TEAM_PROGRAMM_AXEL": "w axel {hm}"}


def test_startpruefung_lokal_braucht_den_zaun_statt_der_variable(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    rc, aus = _startpruefung(repo, **ALLE_LOKAL)
    assert rc == 0, aus
    assert "Red-Team-Fokus beim Start: fokus-Zaun des Plans (lokal: Harry, Marv" in aus, aus
    (repo / PLAN).write_text("# Plan ohne Zaun\nRALPH_CAP=1\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "plan ohne zaun")
    rc, aus = _startpruefung(repo, **ALLE_LOKAL)
    assert rc == 2 and "fokus-Zaun des Plans" in aus and "gefunden: 0" in aus, aus
    # Ist nur einer lokal, verlangt der andere die Variable weiter.
    rc, aus = _startpruefung(repo, TEAM_WEG_HARRY="lokal",
                             TEAM_PROGRAMM_HARRY="w {plan} {von}")
    assert rc == 2 and "Kein Red-Team-Fokus" in aus, aus


@pytest.mark.parametrize("werte,grund", [
    ({"TEAM_WEG_FRANK": "lokl"}, "TEAM_WEG_FRANK='lokl' ist unbekannt"),
    ({"TEAM_WEG_AXEL": "gemischt"}, "die Auswahl je Stufe gibt es nur beim Bau"),
    ({"TEAM_WEG_AXEL": "lokal"}, "TEAM_PROGRAMM_AXEL ist leer"),
    ({"TEAM_WEG_FRANK": "lokal", "TEAM_PROGRAMM_FRANK": "w frank"}, "traegt {hm} nicht"),
    (dict(ALLE_LOKAL, TEAM_PRODUKTIVCODE="app/"), "die Werkbank erwartet 'src'"),
    (dict(ALLE_LOKAL, TEAM_FIX_PRAEFIX="fix"), "die Werkbank erwartet 'fix(uat)'"),
    (dict(ALLE_LOKAL, TEAM_PROGRAMM_ROLLEN_FRIST="lang"), "keine Zahl in Sekunden"),
])
def test_startpruefung_lehnt_ab(tmp_path, werte, grund):
    repo = _grundrepo(tmp_path / "repo")
    rc, aus = _startpruefung(repo, TEAM_REDTEAM_FOCUS="Naht A", **werte)
    assert rc == 2 and grund in aus, aus


def test_startpruefung_warnt_vor_dem_zweiten_fokus_und_schweigt_sonst(tmp_path):
    repo = _grundrepo(tmp_path / "repo")
    rc, aus = _startpruefung(repo, TEAM_REDTEAM_FOCUS_2="Naht B", **ALLE_LOKAL)
    assert rc == 3 and "lokal gibt es ihn nicht" in aus, aus
    rc, aus = _startpruefung(repo, TEAM_REDTEAM_FOCUS="Naht A")
    assert rc == 0 and "TEAM_WEG" not in aus and "lokal" not in aus, aus
    rc, aus = _startpruefung(repo, "4", TEAM_WEG_HARRY="lokl")
    assert rc == 0, f"Ab Phase 4 sweept niemand — Harrys Weg ist egal.\n{aus}"


# --- (4) Die Einstiege, auf beiden Bahnen -------------------------------------

# Die Agenten-CLI als Attrappe: Ein Rollenlauf ueber sie hinterlaesst
# `.cli-lief`; die Frage nach der Version (team-status) nicht.
CLI_BASH = ('#!/usr/bin/env bash\n[ "${1:-}" = "--version" ] && { echo "0.0.0 (Attrappe)"; exit 0; }\n'
            "touch .cli-lief\nexit 1\n")
CLI_PWSH = ("if ($args.Count -gt 0 -and $args[0] -eq '--version') { '0.0.0 (Attrappe)'; exit 0 }\n"
            "New-Item -ItemType File -Path '.cli-lief' -Force | Out-Null\nexit 1\n")


def _bahn_bereit(bahn):
    ueberspringe_ohne_bahn(bahn)
    if bahn == "bash":
        verlange_bash()
    else:
        verlange_pwsh()


def _projekt(tmp_path, bahn, rollen, werte, fund_status=None, mit_vollautomatik=False):
    _bahn_bereit(bahn)
    endung = ".sh" if bahn == "bash" else ".ps1"
    repo = tmp_path / "repo"
    repo.mkdir()
    for name in rollen:
        wrapper = entrypoint_pfad(f"{name}{endung}")
        if not wrapper.is_file():
            pytest.skip(f"{wrapper.name} liegt in dieser Ablage nicht")
        shutil.copy(wrapper, repo / wrapper.name)
    kopiere_team_namensraum(repo / "team")
    if bahn == "bash":
        stub = tmp_path / "claude-stub.sh"
        stub.write_text(CLI_BASH, encoding="utf-8", newline="\n")
        stub.chmod(0o755)
        stub_wert = stub.as_posix()
    else:
        stub = tmp_path / "claude-stub.ps1"
        stub.write_text(CLI_PWSH, encoding="utf-8-sig", newline="\n")
        stub_wert = str(stub)
    konfig = {
        "TEAM_DOMAENEN": "produkt", "TEAM_PRODUKTIVCODE": "src/",
        "TEAM_TEST_ORDNER": "tests/", "TEAM_PLAN_ORDNER": "plans/",
        "TEAM_BEUTEBUCH": "plans/beutebuch.md",
        "TEAM_BEUTEBUCH_TOOL": werkzeug_wert("team/tools/beutebuch.py"),
        "TEAM_KOSTEN_TOOL": werkzeug_wert("team/tools/kosten.py"),
        "TEAM_CLAUDE_BIN": stub_wert, "TEAM_CHANGELOG": "CHANGELOG.md",
        "TEAM_BACKLOG": "plans/backlog.md", "TEAM_ROADMAP": "plans/roadmap.md",
        "TEAM_ERMITTLUNGSAKTEN": "plans/ermittlungsakten",
        "TEAM_FEAT_PRAEFIX": "feat", "TEAM_FIX_PRAEFIX": "fix(uat)",
        # Wie die Vorlage sie ableitet (team.config.*, Guard Linie 3).
        "TEAM_WHITELIST_REDTEAM": "^(tests/|plans/)", "TEAM_WHITELIST_AXEL": "^plans/",
    }
    konfig.update(werte)
    conftest.Schale(bahn).config_schreiben(repo, konfig)
    _grundrepo(repo, fund_status=fund_status)
    return repo


def _starte(repo, bahn, name, **env):
    if bahn == "bash":
        befehl = [conftest.BASH or "bash", str(repo / f"{name}.sh")]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(repo / f"{name}.ps1")]
    umgebung = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for weg in ("ANTHROPIC_API_KEY", "TEAM_SMOKE_TEST", "TEAM_SMOKE_TEST_SCHNELL",
                "TEAM_REDTEAM_FOCUS", "TEAM_REDTEAM_FOCUS_2", "TEAM_EINZELTEST",
                "TEAM_WEITERER_CODE", "TEAM_CHANGELOG", "TEAM_WEG_RALPH",
                "TEAM_WEG_HARRY", "TEAM_WEG_MARV", "TEAM_WEG_FRANK", "TEAM_WEG_AXEL"):
        umgebung.pop(weg, None)
    umgebung.update(AUTH_MODE="abo", TEAM_LOCK_HELD="1", TEAM_BENACHRICHTIGUNG="0", **env)
    r = subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=600)
    return r.returncode, r.stdout + r.stderr


def _lokal(rolle, art):
    return {f"TEAM_WEG_{rolle.upper()}": "lokal",
            f"TEAM_PROGRAMM_{rolle.upper()}": _befehl(rolle, art)}


@pytest.mark.parametrize("bahn", BAHNEN)
def test_harry_lokal_sweept_ueber_das_programm(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, ["harry"], _lokal("harry", "fund"))
    kopf = _git(repo, "rev-parse", "HEAD")
    rc, aus = _starte(repo, bahn, "harry")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert "Lokal geprüft: 1 neue(r) Fund(e)" in aus, aus
    assert "Attrappe harry:" in aus, f"{bahn}: Die Ausgabe des Programms fehlt.\n{aus}"
    assert not (repo / ".cli-lief").exists(), f"{bahn}: Die CLI lief trotz lokal."
    assert (repo / ".harry-state").read_text(encoding="utf-8").strip() == kopf
    assert _status(repo) == "an Frank übergeben"
    fokus = (repo / ".team-logs" / "fokus-harry.txt").read_text(encoding="utf-8")
    assert fokus.startswith("fokus-Zaun des Plans (lokal"), fokus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_marv_lokal_vorab_abgelehnt_endet_mit_2(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, ["marv"], _lokal("marv", "falsch"))
    rc, aus = _starte(repo, bahn, "marv")
    assert rc == 2, f"{bahn}: Exit {rc}\n{aus}"
    assert "fokus: keine naht" in aus, aus
    assert not (repo / ".marv-state").exists()
    assert not (repo / ".cli-lief").exists()


@pytest.mark.parametrize("art,erwartet,zeile", [
    ("ok", 0, "lokal erledigt (Dreisatz verifiziert)"),
    ("an-axel", 1, "das Programm hat den Fund selbst weitergegeben"),
    ("zu-lang", 46, "an den Menschen eskaliert"),
    ("ohne-dreisatz", 43, "der Dreisatz ist nicht vollständig"),
])
@pytest.mark.parametrize("bahn", BAHNEN)
def test_frank_lokal(tmp_path, bahn, art, erwartet, zeile):
    repo = _projekt(tmp_path, bahn, ["frank"], _lokal("frank", art),
                    fund_status="an Frank übergeben")
    kopf = _git(repo, "rev-parse", "HEAD")
    rc, aus = _starte(repo, bahn, "frank")
    assert rc == erwartet, f"{bahn}/{art}: Exit {rc}\n{aus}"
    assert zeile in aus, f"{bahn}/{art}:\n{aus}"
    assert not (repo / ".cli-lief").exists(), f"{bahn}/{art}: Die CLI lief."
    assert not (repo / ".frank-attempts").exists(), (
        f"{bahn}/{art}: Lokal gibt es keinen Versuchszaehler — das Programm gibt "
        f"den Fund selbst weiter.")
    assert _git(repo, "rev-parse", "HEAD") != kopf, (
        f"{bahn}/{art}: Die Commits des Programms wurden zurueckgerollt.")


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_lauf_in_derselben_sekunde_ueberschreibt_kein_log(tmp_path, bahn):
    """Die Logs tragen die Sekunde im Namen. Zwei lokale Laeufe in derselben
    Sekunde ueberschrieben das Log des ersten — gefunden im Selbsttest des
    Installers, an zwei Laeufen von Frank in einer Fix-Phase. `team_log_frei`
    waehlt einen freien Namen daneben."""
    _bahn_bereit(bahn)
    repo = tmp_path / "repo"
    repo.mkdir()
    kopiere_team_namensraum(repo / "team")
    schale = conftest.Schale(bahn)
    schale.config_schreiben(repo, {"TEAM_DOMAENEN": "produkt"})
    (repo / ".team-logs").mkdir()
    pfad = ".team-logs/frank-HM-1-lokal-20261206-120000.json"

    def frei():
        r = schale.lauf([conftest.Ausgabe("team_log_frei", pfad)], cwd=repo,
                        lib=repo / "team" / schale.lib_name)
        return r.stdout.strip().replace("\\", "/")

    assert frei() == pfad
    (repo / pfad).write_text("{}", encoding="utf-8")
    assert frei() == pfad[:-5] + "-2.json"
    (repo / (pfad[:-5] + "-2.json")).write_text("{}", encoding="utf-8")
    assert frei() == pfad[:-5] + "-3.json"


@pytest.mark.parametrize("art,erwartet", [("ok", 0), ("an-max", 46)])
@pytest.mark.parametrize("bahn", BAHNEN)
def test_axel_lokal(tmp_path, bahn, art, erwartet):
    repo = _projekt(tmp_path, bahn, ["axel"], _lokal("axel", art),
                    fund_status="an Axel übergeben")
    rc, aus = _starte(repo, bahn, "axel")
    assert rc == erwartet, f"{bahn}/{art}: Exit {rc}\n{aus}"
    assert not (repo / ".cli-lief").exists()
    assert _status(repo) == ("Fix-Plan liegt vor" if art == "ok" else "an Mensch eskaliert")


# --- (5) Die Vollautomatik, alles lokal, bis zum Abschlussbericht -------------

@pytest.mark.parametrize("bahn", BAHNEN)
def test_vollautomatik_ganz_lokal_bis_zum_abschlussbericht(tmp_path, bahn):
    """Die Abnahmekaskade im Kleinen: Ralph baut lokal (S1), Harry findet,
    Marv nicht, Frank scheitert und gibt an Axel, Axel legt den Fix-Plan
    vor, Frank fixt — die CLI laeuft nie, niemand setzt einen Stand von
    Hand."""
    import test_bl352_die_programmstufe_im_bau as h352
    werte = {"TEAM_WEG_RALPH": "lokal",
             "TEAM_PROGRAMM_BAU": f"{conftest.PYTHON_BEFEHL} werkzeug/attrappe.py "
                                  f"{{plan}} {{stufe}} ok"}
    werte.update(_lokal("harry", "fund"))
    werte.update(_lokal("marv", "ohne"))
    werte.update(_lokal("frank", "status"))
    werte.update(_lokal("axel", "ok"))
    repo = _projekt(tmp_path, bahn, ["ralph", "harry", "marv", "frank", "axel",
                                     "vollautomatik", "team-status"], werte)
    # Der Bau der Stufe 1 kommt hier aus dem Programm: zurueck auf den Stand
    # des Plans, die Attrappe des Baus aus S1 dazu.
    _git(repo, "reset", "-q", "--hard", "HEAD~1")
    (repo / ".ralph-state").write_bytes(b"1" + LF)
    (repo / "werkzeug" / "attrappe.py").write_text(h352.ATTRAPPE, encoding="utf-8",
                                                   newline="\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "attrappe des baus")
    rc, aus = _starte_mit(repo, bahn, "vollautomatik", "--pruefen")
    assert rc == 0, f"{bahn}: --pruefen Exit {rc}\n{aus}"
    assert "lokal über ihr Programm: Harry, Marv, Frank, Axel (Kit-BL-354)" in aus, aus
    rc, aus = _starte(repo, bahn, "vollautomatik")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert "ABSCHLUSSBERICHT" in aus, aus
    assert not (repo / ".cli-lief").exists(), f"{bahn}: Die CLI lief.\n{aus}"
    assert _status(repo).startswith("erledigt (Frank-Fix, "), _status(repo)
    assert "Axel hat eine Ermittlungsakte geliefert" in aus, aus
    assert "Frank hat einen Fund gefixt" in aus, aus
    assert "ABDECKUNG 1: Fund HM-1" in aus, f"{bahn}: Der Bericht nennt die Punkte nicht.\n{aus}"
    logs = [json.loads(p.read_text(encoding="utf-8"))
            for p in (repo / ".team-logs").glob("*.json")]
    logs = [d for d in logs if isinstance(d, dict) and d.get("team_rolle")]
    assert sorted(d["team_rolle"] for d in logs) == ["axel", "frank", "frank",
                                                      "harry", "marv"], logs
    assert {d["team_weg"] for d in logs} == {"lokal"}, logs
    assert (repo / ".harry-state").is_file() and (repo / ".marv-state").is_file()
    assert "plans/frank/hm-1.md" not in aus, (
        f"{bahn}: Die Auftraege des Programms unter plans/frank/ sind Team-"
        f"Artefakte, kein fremder Bestand (schreibzone.py).\n{aus}")


def _starte_mit(repo, bahn, name, *argumente):
    if bahn == "bash":
        befehl = [conftest.BASH or "bash", str(repo / f"{name}.sh"), *argumente]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File",
                  str(repo / f"{name}.ps1"), *argumente]
    umgebung = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", AUTH_MODE="abo",
                    TEAM_LOCK_HELD="1", TEAM_BENACHRICHTIGUNG="0")
    for weg in ("TEAM_REDTEAM_FOCUS", "TEAM_REDTEAM_FOCUS_2", "TEAM_WEG_RALPH"):
        umgebung.pop(weg, None)
    r = subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
                       timeout=300)
    return r.returncode, r.stdout + r.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
