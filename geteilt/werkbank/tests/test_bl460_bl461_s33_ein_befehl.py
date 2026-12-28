"""Welle S33 (Kit-BL-460, Kit-BL-461): weniger Runden je Kaskade, aus Kaskade 3 und 4 in `Feld K`. Der Owner: „Du
darfst in der Wartezeit das Feldprojekt analysieren und weitere Verbesserungen vorbereiten.“ Auf den Vorschlag (A: beide
Teile, Empfehlung) dann: „Ja, in der Reihenfolge. S33 danach ohne weiteres einspielen, ich lasse das Feldprojekt solange
ruhen.“

(1) BL-460: aushaertung schreibt neben sequenz.md das Skript der Sequenz (sequenz.sh, unter Windows sequenz.ps1). Es
    setzt Zeiger und Stufe nur für eine neue Kaskade, sein Exit ist der der Kette, und entladen läuft danach immer,
    auch nach Strg+C. Die Zone der Aushärtung lässt es zu, verwerfen räumt es mit weg, und stand nennt im Schritt 3
    den einen Befehl in einer eigenen Zeile.
(2) BL-461: stand nennt im Schritt 2 Plan und Aushärtung in einer Zeile; das Briefing und das Howto sagen beides.
"""
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

import aushaertung
import stand
import werkbank
from test_bl19_aushaertung_verb import ORDNER as ORDNER9, PLAN as PLAN9, _aufbau

sys.path.insert(0, str(Path(aushaertung.__file__).resolve().parent.parent / "tools"))
import programmstufe  # noqa: E402

WURZEL = Path(__file__).resolve().parents[3]
PLAN = "plans/team-kaskade-5-probe.md"
STAMM = "plans/team-kaskade-5-probe"
SKRIPT = STAMM + "/sequenz.sh"
FOKUS = 'Kaskade 5 (Probe): Leere Eingabe für $1, `x` und "y" bleiben Text'
BASH = pytest.mark.skipif(os.name == "nt" or shutil.which("bash") is None, reason="braucht bash (Bahn bash)")

VOLL = """#!/usr/bin/env bash
echo "vollautomatik $* fokus=${TEAM_REDTEAM_FOCUS:-} plan=$(cat .ralph-plan) stufe=$(cat .ralph-state)" >> lauf.log
if [ "${1:-}" = "--pruefen" ]; then exit "${PRUEFEN_EXIT:-0}"; fi
if [ -n "${SCHLAF:-}" ]; then echo ja > laeuft; sleep "$SCHLAF"; fi
exit "${LAUF_EXIT:-0}"
"""
ARCHITEKT = """#!/usr/bin/env bash
echo "architekt $* fokus=${TEAM_REDTEAM_FOCUS:-}" >> lauf.log
exit "${ABSCHLUSS_EXIT:-0}"
"""
WERKBANK_ATTRAPPE = ("import sys\n\nwith open('lauf.log', 'a', encoding='utf-8') as f:\n"
                     "    f.write('werkbank ' + ' '.join(sys.argv[1:]) + '\\n')\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, inhalt):
    p = Path(repo) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(inhalt, encoding="utf-8")
    return p


# --- BL-460: das Skript neben der Sequenz ----------------------------------------------------------------------------

def test_aushaertung_schreibt_das_skript_neben_die_sequenz(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo)
    assert aushaertung.verb(PLAN9) == 0
    assert capsys.readouterr().out == f"Plan bereit: {PLAN9}\nSequenz: {ORDNER9}/sequenz.md\n"
    fokus = aushaertung.fokus(git_repo, PLAN9)
    kodierung = "utf-8-sig" if os.name == "nt" else "utf-8"
    skript = git_repo / ORDNER9 / aushaertung.skriptname()
    assert skript.read_bytes() == aushaertung.skript(PLAN9, fokus).encode(kodierung)
    sequenz = (git_repo / ORDNER9 / "sequenz.md").read_text(encoding="utf-8")
    assert f"dann als ein Befehl im Projektordner (Kit-BL-460):\n\n`{aushaertung.befehl(PLAN9)}`\n" in sequenz


def test_die_befehle_fuer_den_menschen():
    assert aushaertung.befehl(PLAN, "bash") == f'env -u OPENROUTER_API_KEY bash {SKRIPT}; echo "Exit $?"'
    assert aushaertung.befehl(PLAN, "pwsh") == ("Remove-Item Env:OPENROUTER_API_KEY -ErrorAction SilentlyContinue; "
                                                f'pwsh -NoProfile -File {STAMM}/sequenz.ps1; "Exit $LASTEXITCODE"')
    assert aushaertung.befehl_plan(PLAN, "bash") == (
        f"env -u OPENROUTER_API_KEY ./architekt.sh plan {STAMM}/auftrag.md && "
        f'env -u OPENROUTER_API_KEY ./architekt.sh aushaertung {PLAN}; echo "Exit $?"')
    assert aushaertung.befehl_plan(PLAN, "pwsh") == (
        "Remove-Item Env:OPENROUTER_API_KEY -ErrorAction SilentlyContinue; "
        f'.\\architekt.cmd plan {STAMM}/auftrag.md && .\\architekt.cmd aushaertung {PLAN}; "Exit $LASTEXITCODE"')
    assert aushaertung.skriptname("bash") == "sequenz.sh" and aushaertung.skriptname("pwsh") == "sequenz.ps1"


def _projekt(tmp_path):
    """Ein Projekt mit Attrappen der Vollautomatik, des Architekten und der Werkbank; jede schreibt nach lauf.log."""
    repo = tmp_path / "projekt"
    (repo / "src").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    for name, inhalt in (("vollautomatik.sh", VOLL), ("architekt.sh", ARCHITEKT)):
        _schreibe(repo, name, inhalt).chmod(0o755)
    _schreibe(repo, "team/werkbank/werkbank.py", WERKBANK_ATTRAPPE)
    aushaertung.skript_schreiben(repo, PLAN, FOKUS, "bash")
    return repo


def _umgebung(**werte):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("TEAM_", "WERKBANK_", "OPENROUTER"))}
    env.update(werte)
    return env


def _fahren(repo, **werte):
    """Das Skript wie der Mensch es fährt, aber aus einem Unterordner: Es wechselt selbst in die Wurzel."""
    return subprocess.run(["bash", str(repo / SKRIPT)], cwd=repo / "src", env=_umgebung(**werte),
                          capture_output=True, text=True, encoding="utf-8", timeout=60)


def _log(repo):
    return (repo / "lauf.log").read_text(encoding="utf-8").splitlines()


@BASH
def test_eine_neue_kaskade_setzt_zeiger_und_stufe_und_die_kette_laeuft(tmp_path):
    repo = _projekt(tmp_path)
    _schreibe(repo, ".ralph-plan", "plans/team-kaskade-4-vorher.md\n")
    _schreibe(repo, ".ralph-state", "2\n")
    r = _fahren(repo)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Kaskade 5 ab Stufe 1" in r.stdout
    assert (repo / ".ralph-plan").read_text(encoding="utf-8") == PLAN + "\n"
    assert _log(repo) == [f"vollautomatik --pruefen fokus={FOKUS} plan={PLAN} stufe=1",
                          f"vollautomatik  fokus={FOKUS} plan={PLAN} stufe=1",
                          "architekt abschluss fokus=",
                          "werkbank entladen"]


@BASH
def test_nach_einem_halt_faehrt_derselbe_befehl_ab_der_stufe_des_loops_weiter(tmp_path):
    """Bisher setzte Schritt 1 der Sequenz .ralph-state auf 1; nach einem Halt galt nur Schritt 2."""
    repo = _projekt(tmp_path)
    _schreibe(repo, ".ralph-plan", PLAN + "\n")
    _schreibe(repo, ".ralph-state", "3\n")
    r = _fahren(repo)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Kaskade 5 ab Stufe 3" in r.stdout
    assert (repo / ".ralph-state").read_text(encoding="utf-8") == "3\n"
    assert _log(repo)[0].endswith(f"plan={PLAN} stufe=3")


@BASH
@pytest.mark.parametrize("werte, code, kette", [
    ({"ABSCHLUSS_EXIT": "46"}, 46, ["vollautomatik", "vollautomatik", "architekt"]),
    ({"LAUF_EXIT": "1"}, 1, ["vollautomatik", "vollautomatik"]),
    ({"PRUEFEN_EXIT": "3"}, 3, ["vollautomatik"]),
])
def test_der_exit_ist_der_der_kette_und_entladen_laeuft_immer(tmp_path, werte, code, kette):
    """Im Block aus sequenz.md lief entladen zuletzt; sein Exit 0 verdeckte etwa Exit 46 des Abschlusses."""
    repo = _projekt(tmp_path)
    r = _fahren(repo, **werte)
    assert r.returncode == code, r.stdout + r.stderr
    log = _log(repo)
    assert [z.split()[0] for z in log] == kette + ["werkbank"] and log[-1] == "werkbank entladen", log


@BASH
def test_strg_c_beendet_die_kette_und_entladen_laeuft_noch(tmp_path):
    repo = _projekt(tmp_path)
    p = subprocess.Popen(["bash", SKRIPT], cwd=repo, env=_umgebung(SCHLAF="30"), start_new_session=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        ende = time.monotonic() + 30
        while not (repo / "laeuft").exists() and time.monotonic() < ende:
            time.sleep(0.05)
        assert (repo / "laeuft").exists(), "die Attrappe der Vollautomatik lief nicht an"
        os.killpg(p.pid, signal.SIGINT)
        p.communicate(timeout=30)
    finally:
        if p.poll() is None:
            os.killpg(p.pid, signal.SIGKILL)
            p.communicate()
    assert p.returncode == 130
    assert [z.split()[0] for z in _log(repo)] == ["vollautomatik", "vollautomatik", "werkbank"], _log(repo)


@pytest.mark.skipif(shutil.which("shellcheck") is None, reason="shellcheck fehlt")
def test_das_skript_besteht_shellcheck(tmp_path):
    """Mit den Regeln der Werkbank für Bash (wege.py): ab der Stufe info; ein $ im Fokus bleibt Text."""
    pfad = aushaertung.skript_schreiben(tmp_path, PLAN, FOKUS, "bash")
    r = subprocess.run(["shellcheck", "--shell=bash", "--severity=info", "--format=gcc", str(pfad)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_das_skript_fuer_pwsh_faehrt_dieselben_schritte(tmp_path):
    """Blind geschrieben (plans/windows-nachweis.md): dieselben Schritte, entladen im finally, das auch nach Strg+C
    läuft; mit BOM wie die Skripte des Kits."""
    pfad = aushaertung.skript_schreiben(tmp_path, PLAN, "Fokus", "pwsh")
    assert pfad.name == "sequenz.ps1" and pfad.read_bytes().startswith(b"\xef\xbb\xbf")
    text = pfad.read_text(encoding="utf-8-sig")
    for zeile in ("Set-Location (git rev-parse --show-toplevel)\n",
                  f"if ($zeiger -ne '{PLAN}') {{\n",
                  "$env:TEAM_REDTEAM_FOCUS = 'Fokus'\n",
                  "    .\\vollautomatik.cmd --pruefen && .\\vollautomatik.cmd && .\\architekt.cmd abschluss\n",
                  "    $code = $LASTEXITCODE\n",
                  "} finally {\n",
                  "    python team/werkbank/werkbank.py entladen\n",
                  "exit $code\n"):
        assert zeile in text, zeile
    assert text.index("} finally {") < text.index("werkbank.py entladen") < text.index("exit $code")


def test_die_zone_der_aushaertung_laesst_das_skript_zu():
    def lag_nicht(pfad):
        return False

    for name in ("sequenz.sh", "sequenz.ps1"):
        geschrieben = [f"{STAMM}/sequenz.md", f"{STAMM}/{name}", f"{STAMM}/stufe-2/tests/test_b.py"]
        assert programmstufe.architekt_zone("aushaertung", geschrieben, PLAN, 5, lag_nicht) == []
    gruende = programmstufe.architekt_zone("aushaertung", [f"{STAMM}/anders.sh"], PLAN, 5, lag_nicht)
    assert len(gruende) == 1 and "ausserhalb seiner Zone" in gruende[0] and "anders.sh" in gruende[0], gruende
    assert programmstufe.architekt_zone("plan", [PLAN, SKRIPT], PLAN, 5, lag_nicht) != [], "nur die Aushärtung"


def test_verwerfen_raeumt_das_skript_mit_weg(git_repo, monkeypatch, capsys):
    _schreibe(git_repo, STAMM + "/auftrag.md", "Auftrag\n")
    for name in (PLAN, STAMM + "/stufe-1/tests/test_a.py", STAMM + "/sequenz.md", SKRIPT):
        _schreibe(git_repo, name, "x\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs(plan): Kaskade 5 - Plan")
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["verwerfen", PLAN]) == 0
    assert f"{PLAN}: verworfen, 4 Dateien" in capsys.readouterr().out
    assert not (git_repo / SKRIPT).exists() and (git_repo / STAMM / "auftrag.md").is_file()
    assert SKRIPT in _git(git_repo, "show", "--name-only", "--format=", "HEAD").split()


# --- stand: der Befehl in einer eigenen Zeile -----------------------------------------------------------------------

def test_naechster_schritt_und_befehl():
    da = {"auftrag": True, "plan": True, "sequenz": True, "skript": True, "fragen": False, "doc": False}
    assert stand.naechster_schritt(PLAN, da, 0, 4, [], False, 5).startswith(
        "Schritt 3: Die Sequenz fährt der Mensch mit einem Befehl, der Zeile unten; gebaut sind 0 von 4 Stufen.")
    assert stand.naechster_befehl(PLAN, da, 0, 4) == aushaertung.befehl(PLAN)
    weiter = stand.naechster_schritt(PLAN, da, 2, 4, [], False, 5, "3", "b4d94fc 12.12. 13:10 chore: x")
    assert "Derselbe Befehl fährt ab Stufe 3 weiter, er lässt .ralph-state stehen." in weiter
    assert "danach kam das Update (b4d94fc 12.12. 13:10 chore: x): erst neu starten" in weiter
    assert "Schritt 2 der Sequenz" not in weiter
    assert stand.naechster_befehl(PLAN, da, 4, 4) == "", "alle Stufen gebaut: der Closeout"
    alt = dict(da, skript=False)
    assert "nur mit Schritt 2 der Sequenz" in stand.naechster_schritt(PLAN, alt, 2, 4, [], False, 5, "3")
    assert stand.naechster_befehl(PLAN, alt, 2, 4) == "", "ein Plan von vor S33: der Block aus sequenz.md"
    erst = {"auftrag": True, "plan": False, "sequenz": False, "fragen": False, "doc": False}
    assert stand.naechster_schritt(PLAN, erst, 0, 0, [], False, 5) == (
        f"Schritt 2: Auftrag committen, falls nicht committet; dann der Mensch: architekt plan {STAMM}/auftrag.md, bei "
        f"Exit 0 gleich architekt aushaertung {PLAN}, in einem Befehl, der Zeile unten (Kit-BL-461).")
    assert stand.naechster_befehl(PLAN, erst, 0, 0) == aushaertung.befehl_plan(PLAN)
    # Plan ohne Sequenz: die Aushärtung allein (seit Welle S98, Kit-BL-691; vorher ohne Zeile)
    assert stand.naechster_befehl(PLAN, dict(erst, plan=True), 0, 2) == aushaertung.befehl_aushaertung(PLAN)


def test_stand_druckt_den_befehl_fuer_den_menschen(git_repo, monkeypatch, capsys):
    # ein Auftrag in der Form, die plan verlangt: seit Welle S46 prüft stand sie vor dem Plan (Kit-BL-495)
    _schreibe(git_repo, STAMM + "/auftrag.md", "**Plan:** Kaskade 5 — Probe\n**Typ:** Bau\n**Auftrag:** Probe.\n"
                                               "**Vorbild:** keins\n---\n\n## Lage\n\n- Probe.\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs(auftrag): Kaskade 5")
    monkeypatch.chdir(git_repo)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert aus.endswith(f"\nBefehl für den Menschen, wörtlich: {aushaertung.befehl_plan(PLAN)}\n"), aus
    _schreibe(git_repo, PLAN, "# Kaskade 5 — Probe\n\n## Stufe 1 — a\n\n## Stufe 2 — b\n")
    _schreibe(git_repo, STAMM + "/sequenz.md", "# Sequenz\n")
    aushaertung.skript_schreiben(git_repo, PLAN, "Fokus")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs(plan): Kaskade 5 - Plan")
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert f"Skript {STAMM}/{aushaertung.skriptname()}: " in aus and "docs(plan): Kaskade 5 - Plan" in aus, aus
    assert "Nächster Schritt laut Briefing: Schritt 3: Die Sequenz fährt der Mensch mit einem Befehl" in aus, aus
    assert aus.endswith(f"\nBefehl für den Menschen, wörtlich: {aushaertung.befehl(PLAN)}\n"), aus


# --- das Briefing und das Howto ---------------------------------------------------------------------------------------

def test_das_briefing_und_das_howto_sagen_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file() or not howto.is_file():
        pytest.skip("Briefing und Howto liegen hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert "„Befehl für den Menschen, wörtlich:“" in text
    assert ("{{RUF}}architekt{{ENDUNG}} plan {{PLAN_ORDNER}}/team-kaskade-<N>-<name>/auftrag.md && "
            "{{RUF}}architekt{{ENDUNG}} aushaertung {{PLAN_ORDNER}}/team-kaskade-<N>-<name>.md") in text
    assert "Die Sequenz gibst du wörtlich und ganz" in text, "nur noch für einen Plan von vor S33"
    how = howto.read_text(encoding="utf-8")
    assert 'env -u OPENROUTER_API_KEY bash plans/team-kaskade-1-THEMA/sequenz.sh; echo "Exit $?"' in how
    assert ("env -u OPENROUTER_API_KEY ./architekt.sh plan plans/team-kaskade-1-THEMA/auftrag.md && "
            "env -u OPENROUTER_API_KEY ./architekt.sh aushaertung plans/team-kaskade-1-THEMA.md") in how
    assert "unset OPENROUTER_API_KEY" not in how
