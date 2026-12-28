"""Welle S98 (Kit-BL-691): Legt ein anderes Programm während eines Laufs eine Datei an, hält die Kaskade nicht mehr an,
und fehlt nach dem Plan nur die Aushärtung, hat der Berater eine Zeile dafür.

Im Feld O schrieb die Erweiterung für Dart 30 s nach dem Start von plan die Datei devtools_options.yaml in die Wurzel.
Der Plan endete nach 17 min 37 s gut, der Einstieg aber mit Exit 47, und stand nannte danach keinen Befehl: Der Berater
sagte dem Menschen, einen Lauf mit dem Modell könne er nicht selbst fahren, obwohl dessen Freigabe A galt. 26 Minuten
für einen Schritt von 0,2 s."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import aushaertung
import consultant
import flutterprojekt
import stand

WURZEL = Path(__file__).resolve().parents[3]
PLAN, STAMM = "plans/team-kaskade-1-probe.md", "plans/team-kaskade-1-probe"
AUFTRAG = f"{STAMM}/auftrag.md"


# --- (1) .gitignore ---------------------------------------------------------------------------------------------------

def test_die_datei_der_erweiterung_fuer_dart_bleibt_aus_git(tmp_path):
    (tmp_path / ".gitignore").write_text("/.dart_tool/\n", encoding="utf-8")
    assert "devtools_options.yaml" in flutterprojekt._ignorieren(tmp_path), "auch ein altes Projekt bekommt die Zeile"


# --- (2) die Zeile für die Aushärtung allein ------------------------------------------------------------------------

def test_die_zeile_fuer_die_aushaertung_allein():
    assert aushaertung.befehl_aushaertung(PLAN, "bash") == (
        f'env -u OPENROUTER_API_KEY ./architekt.sh aushaertung {PLAN}; echo "Exit $?"')
    assert aushaertung.befehl_aushaertung(PLAN, "pwsh") == (
        "Remove-Item Env:OPENROUTER_API_KEY -ErrorAction SilentlyContinue; "
        f'.\\architekt.cmd aushaertung {PLAN}; "Exit $LASTEXITCODE"')
    for modul in (consultant, stand):
        assert modul.art_der_zeile(aushaertung.befehl_aushaertung(PLAN), PLAN) == "aushaertung"
        assert modul.art_der_zeile(aushaertung.befehl_plan(PLAN), PLAN) == "plan"
    assert consultant.bewertung("aushaertung", 0)[0] and not consultant.bewertung("aushaertung", 47)[0]


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


def test_stand_nennt_nach_einem_plan_ohne_sequenz_die_aushaertung(git_repo, monkeypatch, capsys):
    (git_repo / STAMM).mkdir(parents=True)
    (git_repo / AUFTRAG).write_text("**Plan:** Kaskade 1 — Probe\n**Typ:** Bau\n**Auftrag:** Probe.\n"
                                    "**Vorbild:** keins\n---\n\n## Lage\n\n- Probe.\n", encoding="utf-8")
    (git_repo / PLAN).write_text("# Kaskade 1 — Probe\n\n## Stufe 1 — a\n\n## Stufe 2 — b\n", encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs(plan): Kaskade 1 - Plan")
    monkeypatch.chdir(git_repo)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    zeile = aushaertung.befehl_aushaertung(PLAN)
    assert aus.endswith(f"\nBefehl für den Menschen, wörtlich: {zeile}\n"), aus
    assert "Schritt 3: Der Plan steht, seine Sequenz fehlt noch." in aus and "Kit-BL-691" in aus, aus
    assert "Kaskade 1 — Probe: Der Plan steht. Als Nächstes prüft das Kit ihn noch einmal" in aus, aus
    assert stand.lage_aus_text(aus)["zeile"] == zeile, "werkbank.py fahren findet sie, die Freigabe A gilt weiter"


# --- (3) was nebenher entsteht --------------------------------------------------------------------------------------

WERKBANK = r'''import os, pathlib, sys
verb, ziel, fremd = sys.argv[1:4]
stamm = os.path.dirname(ziel)
pathlib.Path(stamm + "/stufe-1/tests").mkdir(parents=True)
pathlib.Path(stamm + ".md").write_text("# Kaskade 1\n", encoding="utf-8")
pathlib.Path(stamm + "/stufe-1/tests/test_a.py").write_text("def test_a():\n    assert False\n", encoding="utf-8")
if fremd != "-":
    pathlib.Path(fremd).parent.mkdir(parents=True, exist_ok=True)
    with open(fremd, "a", encoding="utf-8") as f:
        f.write("x\n")
'''


def _plan(repo, fremd, ordner="team", code="code/", tests="pruefung/"):
    werkzeug = WURZEL / ("geteilt" if (WURZEL / "geteilt").is_dir() else "team") / "tools" / "programmstufe.py"
    if not werkzeug.is_file():
        pytest.skip("programmstufe.py liegt hier nicht")
    datei = repo / ordner / "werkbank" / "werkbank.py"
    datei.parent.mkdir(parents=True)
    datei.write_text(WERKBANK, encoding="utf-8")
    (repo / STAMM).mkdir(parents=True)
    (repo / AUFTRAG).write_text("**Plan:** Kaskade 1 — Probe\n", encoding="utf-8")
    (repo / "notiz.txt").write_text("alt\n", encoding="utf-8")
    (repo / ".gitignore").write_text(".team-logs/\n.budget-ledger\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "docs(auftrag): Kaskade 1")
    log = repo / ".team-logs" / "plan.json"
    lauf = subprocess.run(
        [sys.executable, "-B", str(werkzeug), "architekt", "--verb", "plan", "--auftrag", AUFTRAG, "--befehl",
         f'"{sys.executable}" -B {ordner}/werkbank/werkbank.py plan {{auftrag}} {fremd}', "--log", str(log)],
        cwd=repo, capture_output=True, text=True, encoding="utf-8", timeout=120,
        env={**os.environ, "TEAM_PLAN_ORDNER": "plans/", "TEAM_PRODUKTIVCODE": code, "TEAM_TEST_ORDNER": tests,
             "TEAM_DOMAENEN": "produkt"})
    return lauf, json.loads(log.read_text(encoding="utf-8"))["team_programm"]


@pytest.mark.parametrize("fremd", ["devtools_options.yaml", ".vscode/settings.json", "bild-vom-handy.png",
                                   "unterlagen/notiz.md"])
def test_eine_neue_datei_nebenher_haelt_einen_guten_plan_nicht_an(git_repo, fremd):
    lauf, daten = _plan(git_repo, fremd)
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr
    assert f"Während des Laufs neu im Projekt, aber nicht von ihm: {fremd}." in lauf.stdout, lauf.stdout
    assert daten["quittiert"] and daten["nebenher"] == [fremd] and fremd not in daten["geschrieben"], daten


@pytest.mark.parametrize("fremd", ["code/neu.txt", "pruefung/daten.json", "plans/andere.md", "team/zettel.md",
                                   "conftest.py", "pytest.ini", "werkzeug/hilfe.sh", ".env", "notiz.txt"])
def test_was_einen_bau_aendern_kann_haelt_wie_bisher_an(git_repo, fremd):
    lauf, daten = _plan(git_repo, fremd)
    assert lauf.returncode == 47, lauf.stdout + lauf.stderr
    assert "ausserhalb seiner Zone" in lauf.stderr and fremd in lauf.stderr, lauf.stderr
    assert not daten["quittiert"] and daten["nebenher"] == [] and fremd in daten["geschrieben"], daten


def test_ein_anderes_programm_hat_diesen_spielraum_nicht(git_repo):
    lauf, daten = _plan(git_repo, "devtools_options.yaml", ordner="fremd", code="src/", tests="tests/")
    assert lauf.returncode == 47 and daten["nebenher"] == [], lauf.stdout + lauf.stderr
