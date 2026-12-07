#!/usr/bin/env python3
"""Skizze H, Welle S5c: der Architekt der Werkbank im Kit — plan, aushaertung, abschluss.

WAS SICH AENDERT
    Seit Welle S4 faehrt der Einstieg `architekt` ein Programm je Verb (`TEAM_PROGRAMM_PLAN`,
    `_AUSHAERTUNG`, `_ABSCHLUSS`). Bis S5c war das die Werkbank aus `Feld H` mit festen Pfaden: Den Auftrag las
    sie nur unter plans/, `aushaertung` verlangte den Plan-Ordner in TEAM_PLAN_ORDNER_BESTAND (Exit 7, im Kit 46),
    und `abschluss` lief nie ueber OpenRouter. Jetzt bringt das Kit die drei Verben selbst mit
    (team/werkbank/werkbank.py, install --lokal), und sie nehmen die Pfade aus der Konfiguration.

WAS HIER GEPRUEFT WIRD
    (1) Fuer die Werkbank des Kits gelten beim Architekten keine festen Pfade; der Auftrag liegt unter dem
        Plan-Ordner aus TEAM_PLAN_ORDNER. Ein anderes Programm behaelt plans/ und die Pruefung.
    (2) Durchs Werkzeug: `abschluss` ohne --lokal endet offen (Exit 7 → 46) mit der Fragen-Datei neben dem Plan,
        gebucht unter seiner Kaskade; `plan` mit dem Auftrag unter einem anderen Plan-Ordner erreicht das Modell
        nicht (Exit 4 → 42) — das Programm lief also, ohne Karte.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import kit_pfad  # noqa: E402
import test_bl354_s3_der_zuruf as h3  # noqa: E402
import test_bl354_s4_der_architekt as h4  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]
WERKZEUG = kit_pfad("tools", "programmstufe.py")
KIT_BEFEHL = "{py} team/werkbank/werkbank.py {verb}"
KOPF = ("# Kaskade 7 — Probe\n\n**Plan:** Kaskade 7 — Probe\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
AUFTRAG_TEXT = ("# Kaskade 12 — Probe\n\n**Plan:** Kaskade 12 — Probe\n**Typ:** Bau\n**Auftrag:** Probe\n"
                "**Vorbild:** keins\n\n---\n\nBaue `app/probe.py` mit einer Funktion wert, die 1 liefert.\n")


def _programmstufe():
    werkzeuge = str(kit_pfad("tools"))
    if werkzeuge not in sys.path:
        sys.path.insert(0, werkzeuge)
    import programmstufe
    return programmstufe


def _werkbank_quelle():
    for kandidat in (WURZEL / "geteilt" / "werkbank", WURZEL / "team" / "werkbank"):
        if (kandidat / "werkbank.py").is_file():
            return kandidat
    pytest.skip("Die Werkbank liegt in dieser Ablage nicht (eine Installation ohne --lokal).")


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True).stdout.strip()


def _projekt(tmp_path, dateien):
    """Ein Projekt mit der Werkbank des Kits unter team/werkbank/ und beutebuch.py unter team/tools/, committet."""
    quelle = _werkbank_quelle()
    repo = tmp_path / "repo"
    repo.mkdir()
    shutil.copytree(quelle, repo / "team" / "werkbank",
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "tests"))
    (repo / "team" / "tools").mkdir(parents=True)
    shutil.copy(kit_pfad("tools", "beutebuch.py"), repo / "team" / "tools" / "beutebuch.py")
    for name, text in dateien.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8", newline="\n")
    (repo / ".gitignore").write_text(".team-logs/\n/notizen/\n__pycache__/\n", encoding="utf-8")
    for befehl in (["init", "-q"], ["config", "user.email", "t@l"], ["config", "user.name", "T"],
                   ["add", "-A"], ["commit", "-qm", "Projekt mit der Werkbank des Kits"]):
        _git(repo, *befehl)
    return repo


def _architekt(repo, verb, ziel_option, ziel, tmp_path, **umgebung):
    env = h3._ohne_team(dict(os.environ, TEAM_DOMAENEN="produkt", PYTHONDONTWRITEBYTECODE="1",
                             WERKBANK_NOTIZEN=str(tmp_path / "notizen"),
                             WERKBANK_SPERRE=str(tmp_path / "sperre.lock"),
                             WERKBANK_LMS=str(tmp_path / "kein-lm-studio" / "lms"),
                             WERKBANK_URL="http://127.0.0.1:9/kein-lm-studio"))
    env.pop("WERKBANK_OPENROUTER", None)
    env.update(umgebung)
    befehl = KIT_BEFEHL.format(py=conftest.PYTHON_BEFEHL, verb=verb) + (" {auftrag}" if verb == "plan" else " {plan}")
    return subprocess.run([sys.executable, str(WERKZEUG), "architekt", "--verb", verb, "--befehl", befehl,
                           "--log", f".team-logs/architekt/architekt-{verb}.json", "--ledger", ".budget-ledger",
                           ziel_option, ziel], cwd=repo, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env, timeout=300)


# --- (1) Keine festen Pfade fuer die Werkbank des Kits ------------------------------------------

def test_fuer_den_architekten_der_werkbank_des_kits_gelten_keine_festen_pfade(tmp_path):
    werkzeug = _programmstufe()
    umgebung = {"TEAM_PLAN_ORDNER": "plaene/", "TEAM_TEST_ORDNER": "pruefungen/", "TEAM_PRODUKTIVCODE": "app/",
                "WERKBANK_NOTIZEN": str(tmp_path / "notizen")}
    kit = KIT_BEFEHL.format(py="python3", verb="plan") + " {auftrag}"
    assert werkzeug.feste_pfade_befunde(["architekt"], umgebung, str(tmp_path), befehle={"architekt": kit}) == []
    fremd = "python3 src/werkbank.py plan {auftrag}"
    befunde = " | ".join(werkzeug.feste_pfade_befunde(["architekt"], umgebung, str(tmp_path),
                                                      befehle={"architekt": fremd}))
    assert "die Werkbank erwartet 'plans'" in befunde and "die Werkbank erwartet 'src'" in befunde, befunde


def test_der_auftrag_liegt_unter_dem_plan_ordner_der_konfiguration():
    werkzeug = _programmstufe()
    assert werkzeug.auftrag_muster("plaene/").match("plaene/team-kaskade-12-probe/auftrag.md").group(1) == "12"
    assert not werkzeug.auftrag_muster("plaene").match("plans/team-kaskade-12-probe/auftrag.md")
    assert werkzeug.AUFTRAG_RE.match("plans/team-kaskade-12-probe/auftrag.md"), "Die Vorgabe bleibt plans/."


# --- (2) Durchs Werkzeug ------------------------------------------------------------------------

def test_abschluss_ohne_lokal_ist_offen_mit_den_fragen_neben_dem_plan(tmp_path):
    repo = _projekt(tmp_path, {"plans/team-kaskade-7-probe.md": KOPF, "plans/beutebuch.md": "# Beutebuch\n"})
    r = _architekt(repo, "abschluss", "--plan", "plans/team-kaskade-7-probe.md", tmp_path)
    assert r.returncode == 46, r.stdout + r.stderr
    assert (repo / "plans" / "kaskade-7-abschluss-fragen.md").is_file(), r.stdout + r.stderr
    assert "NICHT quittiert" not in r.stderr, r.stderr
    zeilen = h4._architekten(repo, 7)
    assert len(zeilen) == 1 and zeilen[0]["auth"] == "lokal", h4._ledger(repo)


def test_plan_mit_einem_anderen_plan_ordner_erreicht_das_programm(tmp_path):
    repo = _projekt(tmp_path, {"plaene/team-kaskade-12-probe/auftrag.md": AUFTRAG_TEXT, "app/__init__.py": ""})
    r = _architekt(repo, "plan", "--auftrag", "plaene/team-kaskade-12-probe/auftrag.md", tmp_path,
                   TEAM_PLAN_ORDNER="plaene/", TEAM_PRODUKTIVCODE="app/", TEAM_TEST_ORDNER="pruefungen/")
    assert r.returncode == 42, r.stdout + r.stderr
    assert "liegt nicht unter" not in r.stderr and "festen Pfaden" not in r.stderr, r.stderr
    assert "LM Studio" in r.stdout + r.stderr, r.stdout + r.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
