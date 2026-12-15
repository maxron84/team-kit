"""Welle S39 (Kit-BL-478): Die Frage, ob der Berater selbst fährt, steht fett, je Antwort eine Zeile. Der Owner,
2026-12-15, als der Berater sie in der ersten Kaskade mit S37 als einen Absatz stellte: „"Soll ich den Befehl fahren"
das kann man auch ansehnlicher formatieren!“ Die Frage gibt stand vor, der Berater übernimmt sie wörtlich; darum steht
sie dort in ihren vier Zeilen. Eine Antwort mit Fettschrift oder als Zeile der Liste zählt wie das bloße A.
"""
import subprocess
from pathlib import Path

import pytest

import aushaertung
import consultant
import stand

WURZEL = Path(__file__).resolve().parents[3]
PLAN = "plans/team-kaskade-7-probe.md"
STAMM = PLAN[:-3]


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def test_die_frage_steht_in_vier_zeilen():
    assert stand.FRAGE_BLOCK == ("**Soll ich den Befehl selbst im Terminal fahren?**\n"
                                 "- **A** — ja, und die Kaskade weiter bis zum Ende; ich halte nur an, wenn ich dich "
                                 "brauche.\n"
                                 "- **B** — ja, nur diesen Lauf.\n"
                                 "- **C** — nein, du fährst ihn selbst.")
    assert stand.SELBST.startswith("Selbst fahren (Kit-BL-463): Vor dem Befehl fragst du den Menschen, genau in "
                                   "diesen vier Zeilen:\n**Soll ich den Befehl selbst im Terminal fahren?**\n")


def test_stand_druckt_sie_vor_der_zeile(git_repo, monkeypatch, capsys):
    kopf = ("# Kaskade 7 — Probe\n\n**Plan:** Kaskade 7 — Probe\n**Typ:** Bau\n**Stufen:** 1–1\n**Auftrag:** Probe\n"
            "**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=0\n\n---\n\n## Stufe 1 — a\n")
    for name, inhalt in ((f"{STAMM}/auftrag.md", "## Entscheide\n\n- 1: A\n"), (PLAN, kopf),
                         (f"{STAMM}/sequenz.md", "# Sequenz\n")):
        pfad = git_repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    aushaertung.skript_schreiben(git_repo, PLAN, "Fokus")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs(plan): Kaskade 7")
    monkeypatch.chdir(git_repo)
    assert stand.stand(git_repo) == 0
    zeilen = capsys.readouterr().out.split("\n")
    i = zeilen.index("**Soll ich den Befehl selbst im Terminal fahren?**")
    assert zeilen[i + 1:i + 4] == ["- **A** — ja, und die Kaskade weiter bis zum Ende; ich halte nur an, wenn ich "
                                   "dich brauche.", "- **B** — ja, nur diesen Lauf.",
                                   "- **C** — nein, du fährst ihn selbst."], zeilen
    assert zeilen[-2] == f"Befehl für den Menschen, wörtlich: {aushaertung.befehl(PLAN)}", "die Zeile bleibt die letzte"
    lage = stand.lage_aus_text("\n".join(zeilen))
    assert lage["zeile"] == aushaertung.befehl(PLAN) and lage["kaskade"] == 7


@pytest.mark.parametrize("text, art", [
    ("**A**", "A"), ("**A** — ja, und die Kaskade weiter bis zum Ende; ich halte nur an, wenn ich dich brauche.", "A"),
    ("- **B** — ja, nur diesen Lauf.", "B"), ("*ja*", "A"), ("`B`", "B"), ("**C** — nein, du fährst ihn selbst.", None),
    ("- C", None), ("**Weiter.**", None),
])
def test_eine_antwort_mit_fettschrift_zaehlt(text, art):
    assert consultant.freigabe(text) == art


def test_das_briefing_sagt_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert "Du stellst sie wörtlich, in ihren vier Zeilen (die Frage fett, je Antwort eine Zeile)" in text
