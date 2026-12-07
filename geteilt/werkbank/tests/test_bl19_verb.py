"""Abnahme K12, Stufe 4 (BL-19): `werkbank.py abschluss` schreibt erst die Fragen-Datei (Exit 7), mit
allen Antworten das Abschluss-Doc (Exit 0) und überschreibt nie (Exit 3).

Im Kit (Welle S5c) an einem Test-Repo mit dem Kopf von Kaskade 10: In `Feld H` lasen die Tests das echte Repo
mit K10. Im Ordner der Werkbank gibt es keinen Plan, dort endete jeder Lauf mit „Plan fehlt“ — also mit Exit 3
aus dem falschen Grund. Hier gibt es den Plan, und jeder Test prüft seinen eigenen Befund."""
import os
import subprocess
import sys
from pathlib import Path

WERKBANK = Path(__file__).resolve().parent.parent
K10 = "plans/team-kaskade-10-verdichten-bilder.md"
KOPF = ("# Kaskade 10 — Verdichten, Bilder\n\n**Plan:** Kaskade 10 — Verdichten, Bilder\n**Typ:** Bau\n"
        "**Stufen:** 1\n**Auftrag:** Testausgabe verdichten, Bildmessung\n**Vorbild:** keins\nRALPH_CAP=1\n"
        "BUDGET_EMPFEHLUNG_USD=10\n\n---\n")


def _lauf(repo, *args):
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    return subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "abschluss", *args],
                          cwd=repo, env=env, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def _plan(repo):
    pfad = repo / K10
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(KOPF, encoding="utf-8", newline="\n")


def test_nie_ueberschreiben(git_repo, tmp_path):
    _plan(git_repo)
    ziel = tmp_path / "k10.md"
    ziel.write_text("alt", encoding="utf-8")
    r = _lauf(git_repo, K10, "--ziel", str(ziel))
    assert r.returncode == 3 and "werkbank: abschluss: Abschluss-Doc gibt es schon" in r.stderr, r.stderr
    assert ziel.read_text(encoding="utf-8") == "alt"
    assert not (tmp_path / "k10-fragen.md").exists()


def test_ohne_ziel_gibt_es_das_doc_schon(git_repo):
    # Vorgabe ist das Doc neben dem Plan, plans/kaskade-10-abschluss.md; das gibt es, also Exit 3 und nichts
    # geschrieben
    _plan(git_repo)
    (git_repo / "plans" / "kaskade-10-abschluss.md").write_text("# Abschluss\n", encoding="utf-8")
    r = _lauf(git_repo, K10)
    assert r.returncode == 3 and "werkbank: abschluss: Abschluss-Doc gibt es schon" in r.stderr, r.stderr
    assert not (git_repo / "plans" / "kaskade-10-abschluss-fragen.md").exists()


def test_kein_plan_einer_kaskade(git_repo, tmp_path):
    (git_repo / "plans").mkdir()
    (git_repo / "plans" / "backlog.md").write_text("# Backlog\n", encoding="utf-8")
    ziel = tmp_path / "ziel"
    ziel.mkdir()
    for plan, befund in (("plans/backlog.md", ""), ("plans/team-kaskade-99-gibt-es-nicht.md", "Plan fehlt")):
        r = _lauf(git_repo, plan, "--ziel", str(ziel / "x.md"))
        assert r.returncode == 3 and "werkbank: abschluss:" in r.stderr and befund in r.stderr, plan + r.stderr
    assert list(ziel.iterdir()) == []
