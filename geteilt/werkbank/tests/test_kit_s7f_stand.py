"""Skizze H, Welle S7f (BL-392): stand findet den Auftrag, solange es keinen Plan-Zeiger gibt.

DER FUND (2026-12-08)
    In `Feld J` lag der Auftrag von Kaskade 1 committet, `.ralph-plan` fehlte — es entsteht erst mit der Sequenz —, und
    `werkbank.py stand` nannte trotzdem „Schritt 1: der Auftrag dieser Kaskade“. Das Briefing lässt den Berater stand
    am Anfang jedes Gesprächs und nach jeder Verdichtung fahren; er hätte einen zweiten Auftrag beginnen können.

WAS HIER GEPRUEFT WIRD
    Ohne .ralph-plan nimmt stand den Plan zum Auftrag der höchsten Kaskade im Plan-Ordner: mit dem Auftrag allein
    Schritt 2 (architekt plan), mit dem Plan Schritt 3 (architekt aushaertung). Ohne Auftrag bleibt es bei Schritt 1.
"""
import subprocess

import stand
from test_kit_s5c_architekt import _schreibe

AUFTRAG_1 = "plans/team-kaskade-1-systemstand/auftrag.md"
AUFTRAG_2 = "plans/team-kaskade-2-beratung/auftrag.md"
PLAN_2 = "plans/team-kaskade-2-beratung.md"
QUELLE = "(.ralph-plan fehlt; der Plan zum Auftrag der höchsten Kaskade)"


def _auftrag(n):
    return f"**Plan:** Kaskade {n} — X\n**Typ:** Produkt\n**Auftrag:** x\n**Vorbild:** keins\n---\n\n## Lage\n\n- x\n"


def _commit(repo, text):
    for befehl in (["add", "-A"], ["commit", "-qm", text]):
        subprocess.run(["git", "-C", str(repo), *befehl], check=True, capture_output=True)


def test_ohne_zeiger_nennt_stand_den_auftrag_und_schritt_2(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    assert stand.stand(git_repo) == 0
    assert "Schritt 1: der Auftrag" in capsys.readouterr().out
    _schreibe(git_repo, AUFTRAG_1, _auftrag(1))
    _commit(git_repo, "auftrag k1")
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert f"Kaskade 1: Plan plans/team-kaskade-1-systemstand.md {QUELLE}" in aus, aus
    assert f"Auftrag {AUFTRAG_1}: " in aus and "auftrag k1" in aus, aus
    assert ("Schritt 2: Der Auftrag ist fertig und committet, schreib ihn nicht noch einmal. Jetzt der Mensch: "
            f"architekt plan {AUFTRAG_1}") in aus, aus  # Welle S105 (Kit-BL-723)
    assert "Schritt 1" not in aus


def test_der_hoechste_auftrag_zaehlt_und_ein_plan_heisst_schritt_3(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _schreibe(git_repo, AUFTRAG_1, _auftrag(1))
    _schreibe(git_repo, AUFTRAG_2, _auftrag(2))
    _schreibe(git_repo, PLAN_2, "# Kaskade 2 — X\n\n## Stufe 1 — a\n")
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert f"Kaskade 2: Plan {PLAN_2} {QUELLE}" in aus, aus
    assert "Schritt 3: Der Plan steht, seine Sequenz fehlt noch. " in aus and f"aushaertung {PLAN_2}" in aus, aus
