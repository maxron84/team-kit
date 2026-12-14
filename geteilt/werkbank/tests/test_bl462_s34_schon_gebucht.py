"""Welle S34 (Kit-BL-462): Sind die Kosten einer Kaskade schon gebucht, nennt stand im Schritt 4 nur noch den Commit.

Beim Nachsehen nach dem Update auf S33 (2026-12-14) lag in `Feld K` die Buchung von Kaskade 4 uncommittet in
.budget-ledger, gebucht vor S32, das den Commit im selben Befehl nennt. stand nannte trotzdem „bucht der Mensch die
Kosten: team-status --rollen-abschluss 4 …“. An einer Kopie geprüft: Die zweite Buchung endet mit Exit 1, schreibt
nichts und schlägt --addieren oder --ersetzen vor; der Berater hätte eine Runde mehr gebraucht und womöglich
--ersetzen gegeben. Der Owner auf den Vorschlag, den Fix nach dem grünen Nachweis einzuspielen: „ja“.
"""
import subprocess
from pathlib import Path

import pytest

import stand

WURZEL = Path(__file__).resolve().parents[3]
PLAN = "plans/team-kaskade-4-probe.md"
ZEILE = '2026-12-14 | {n} | 0.0000 | lokal | produkt | {rolle} | Notiz | {{"v":2}}\n'
DA = {"auftrag": True, "plan": True, "sequenz": True, "fragen": True, "doc": True}


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, inhalt, anhaengen=False):
    p = Path(repo) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a" if anhaengen else "w", encoding="utf-8") as f:
        f.write(inhalt)
    return p


def test_kosten_gebucht_liest_den_ledger(tmp_path):
    assert not stand.kosten_gebucht(tmp_path, 4), "ohne Ledger"
    _schreibe(tmp_path, ".budget-ledger", ZEILE.format(n=4, rolle="architekt") + ZEILE.format(n=14, rolle="roles"))
    assert not stand.kosten_gebucht(tmp_path, 4), "die Zeile des Architekten hat keinen Rohlog, 14 ist nicht 4"
    _schreibe(tmp_path, ".budget-ledger", ZEILE.format(n=4, rolle="ralph"), anhaengen=True)
    assert stand.kosten_gebucht(tmp_path, 4) and not stand.kosten_gebucht(tmp_path, 5)


def test_schritt_4_nennt_nur_noch_den_commit():
    schritt = stand.naechster_schritt(PLAN, DA, 1, 1, [], False, 4, "2", "", "produkt", gebucht=True)
    assert schritt.startswith("Schritt 4: Die Kosten von Kaskade 4 sind gebucht, nicht noch einmal buchen (auch nicht "
                              "mit --addieren oder --ersetzen).")
    assert "--rollen-abschluss" not in schritt and "git add .budget-ledger und ein Commit" in schritt
    # wie bisher ohne die neue Angabe (Feldtests rufen mit zehn Argumenten)
    assert "bucht der Mensch die Kosten: team-status --rollen-abschluss 4 produkt." in stand.naechster_schritt(
        PLAN, DA, 1, 1, [], False, 4, "2", "", "produkt")


def test_stand_liest_die_buchung_aus_dem_ledger(git_repo, monkeypatch, capsys):
    """Der Fall aus dem Feld: Doc committet, die Buchung von Kaskade 4 liegt uncommittet im Ledger."""
    for name, inhalt in (("plans/team-kaskade-4-probe/auftrag.md", "Auftrag\n"),
                         (PLAN, "# Kaskade 4 — Probe\n\n## Stufe 1 — a\n"),
                         ("plans/team-kaskade-4-probe/sequenz.md", "# Sequenz\n"),
                         ("plans/kaskade-4-abschluss-fragen.md", "# Fragen\n"),
                         ("plans/kaskade-4-abschluss.md", "# Abschluss\n"),
                         (".budget-ledger", ZEILE.format(n=4, rolle="architekt"))):
        _schreibe(git_repo, name, inhalt)
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs: Kaskade 4")
    monkeypatch.chdir(git_repo)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "bucht der Mensch die Kosten: team-status --rollen-abschluss 4" in aus, aus
    _schreibe(git_repo, ".budget-ledger", ZEILE.format(n=4, rolle="roles") + ZEILE.format(n=4, rolle="ralph"),
              anhaengen=True)
    assert stand.stand(git_repo) == 0
    schritt = capsys.readouterr().out.split("Nächster Schritt laut Briefing: ")[1]
    assert schritt.startswith("Schritt 4: Die Kosten von Kaskade 4 sind gebucht, nicht noch einmal buchen"), schritt
    assert "--rollen-abschluss" not in schritt and "Dazu .budget-ledger committen" in schritt, schritt


def test_das_briefing_sagt_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Sagt `stand`, die Kosten seien schon gebucht, buchst du nicht noch einmal, auch nicht mit `--addieren` "
            "oder `--ersetzen`: nur der Commit.") in text
    assert "die Domäne nennt `stand` im Schritt 4." in text, "der Satz aus S27 bleibt"
