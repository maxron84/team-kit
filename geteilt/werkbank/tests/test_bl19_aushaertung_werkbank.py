"""Abnahme K13, Stufe 10 (BL-19): werkbank.py kennt das Verb aushaertung mit --lokal; die Hilfe nennt
Schalter und Exit-Codes; ein echter Aufruf in einem Test-Repo meldet fehlende Abnahmetests (Exit 7)."""
import os
import subprocess
import sys
from pathlib import Path

import aushaertung
import werkbank

WURZEL = Path(__file__).resolve().parent.parent
PLAN = "plans/team-kaskade-9-probe.md"


def _start(*args, cwd):
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    return subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), *args], cwd=cwd, env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def test_schalter_lokal(monkeypatch):
    aufrufe = []
    monkeypatch.setattr(aushaertung, "verb", lambda *args: aufrufe.append(args) or 0)
    assert werkbank.main(["aushaertung", PLAN, "--lokal"]) == 0
    assert werkbank.main(["aushaertung", PLAN]) == 0
    # Im Kit (Welle S5c): ohne Schalter None — die Werkbank nimmt dann entfernt; einen Zuruf fuer Ralph gibt es
    # nicht mehr, den Weg des Baus kennt das Kit.
    assert aufrufe == [(PLAN, True), (PLAN, None)]


def test_hilfe_nennt_verb_schalter_und_exitcodes():
    r = _start("--hilfe", cwd=WURZEL)
    assert r.returncode == 0, r.stderr[-300:]
    block = r.stdout[r.stdout.index("  aushaertung <plan> [--lokal]"):r.stdout.index("Umgebungsvariablen")]
    for muss in ("--lokal", "Exit 3", "Exit 4", "Exit 6", "Exit 7", "Exit 130"):
        assert muss in block, muss


def test_echter_aufruf_ohne_tests(git_repo):
    (git_repo / "plans").mkdir()
    (git_repo / PLAN).write_text(
        "# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1\n**Auftrag:** Probe\n"
        "**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n\n## Stufe 1 — Titel\n\nText.\n\n"
        "```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_a.py\n```\n", encoding="utf-8")
    r = _start("aushaertung", PLAN, cwd=git_repo)
    assert r.returncode == 7, r.stderr[-300:]
    assert r.stdout == "Abnahmetests fehlen: plans/team-kaskade-9-probe/stufe-1/tests/test_a.py\n"
    assert _start("aushaertung", cwd=git_repo).returncode == 2
