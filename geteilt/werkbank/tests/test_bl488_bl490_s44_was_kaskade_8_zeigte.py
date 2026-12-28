"""Welle S44 (Kit-BL-488 bis Kit-BL-490): Was der Anfang von Kaskade 8 in `Feld K` zeigte. Der Owner nach dem Lauf:
„A und außerdem ist der Lauf gerade durch mit einer "Guten Nachricht" an der Stelle habe ich angehalten, du darfst
analysieren und handeln.“

(1) BL-488: plan hielt dreimal, weil Stufe 1 nichts Neues bringt (ihre Abnahmetests waren ohne Änderung grün). Der
    Berater las das als Tests, die nichts prüfen, und schärfte zweimal den Auftrag, bis er selbst sah, dass das
    Verhalten schon stand. stand nennt jetzt die grünen Tests, zählt die Halte und sagt, was zuerst zu prüfen ist.
(2) BL-489: Der Auftrag beruhte auf einer Vermutung von Marv (ohne roten Test), die falsch war. stand nennt sie jetzt
    mit ihren Reproschritten: erst prüfen, dann planen.
(3) BL-490: Einen hinfälligen Auftrag wollte der Berater von Hand löschen; werkbank.py verwerfen <auftrag> nimmt ihn
    jetzt zurück, solange keine Stufe gebaut und kein Doc da ist.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import stand

WURZEL = Path(__file__).resolve().parents[3]
WERKBANK = Path(__file__).resolve().parents[1] / "werkbank.py"  # im Projekt unter team/werkbank
PLAN = "plans/team-kaskade-8-werte.md"
AUFTRAG = "plans/team-kaskade-8-werte/auftrag.md"
STUFE = "plans/team-kaskade-8-werte/stufe-1/tests/test_k8_stufe1.py"
NOTIZ = "notizen/marv/team-kaskade-7-x-punkt-2.md"
HALT = ("Plan geschrieben: plans/team-kaskade-8-werte.md; Stufe 1 bringt nichts Neues: Ihre Abnahmetests sind schon "
        "ohne Änderung grün. Steht das Verhalten schon, braucht es keinen Bau; sonst prüfen die Tests nichts "
        "(Kit-BL-448).")


def _git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")


def _commit(repo, nachricht):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)


def _auftrag(lage="- Neu."):
    return ("**Plan:** Kaskade 8 — Werte\n**Typ:** Bau\n**Auftrag:** Ein Wert mit Leerzeichen wird gesäubert.\n"
            f"**Vorbild:** keins\n---\n## Lage\n\n{lage}\n\n## Schnittstelle\n\n- lies_wert säubert den Wert\n")


def _protokoll(*eintraege):
    pfad = Path(os.environ["WERKBANK_NOTIZEN"]) / "protokoll.jsonl"  # conftest: eigene Notizen je Test
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "a", encoding="utf-8") as f:
        for zeit, ergebnis, grund in eintraege:
            f.write(json.dumps({"zeit": zeit, "quelle": PLAN, "art": "plan", "modell": None, "ergebnis": ergebnis,
                                "grund": grund, "exit": 7 if ergebnis == "fehler" else 0}) + "\n")


def _projekt(repo, lage="- Neu."):
    _schreibe(repo, "src/werkzeug.sh", "echo start\n")
    _schreibe(repo, AUFTRAG, _auftrag(lage))
    _commit(repo, "docs(plan): Auftrag Kaskade 8")


def _roter_plan(repo):
    """Der Stand nach dem Halt: Plan und Abnahmetests liegen uncommittet, der Entwurf im Notizordner ist neuer."""
    _schreibe(repo, PLAN, "# Kaskade 8 — Werte\n\n## Stufe 1 — säubern\n")
    _schreibe(repo, STUFE, "def test_trimmt_den_wert():\n    pass\n\n\n"
                           "def test_nur_leerzeichen_gibt_den_ersatz():\n    pass\n")
    entwurf = Path(os.environ["WERKBANK_NOTIZEN"]) / "plan" / "team-kaskade-8-werte-20991231-235959.md"
    entwurf.parent.mkdir(parents=True, exist_ok=True)
    entwurf.write_text("# Entwurf\n", encoding="utf-8")


def _stand(repo, capsys, monkeypatch):
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: None)
    assert stand.stand(repo) == 0
    return capsys.readouterr().out


def _schritt(aus):
    return aus.split("Nächster Schritt laut Briefing: ", 1)[1].split("\n", 1)[0]


JETZT = "2099-12-31T23:59:00+01:00"


# --- BL-488: Stufe 1 bringt nichts Neues -----------------------------------------------------------------------------

def test_der_halt_nennt_die_gruenen_tests_und_was_zuerst_zu_pruefen_ist(git_repo, capsys, monkeypatch):
    _projekt(git_repo)
    _protokoll(("2026-01-01T00:00:00+01:00", "fehler", HALT), (JETZT, "fehler", HALT))  # der erste lag vor dem Auftrag
    _roter_plan(git_repo)
    aus = _stand(git_repo, capsys, monkeypatch)
    assert ("Stufe 1 bringt nichts Neues (Kit-BL-448): Ihre Abnahmetests sind gegen den heutigen Code grün "
            "(test_trimmt_den_wert, test_nur_leerzeichen_gibt_den_ersatz). Prüfen sie, was der Auftrag verlangt, "
            "steht das Verhalten schon (Kit-BL-488).") in aus, aus
    schritt = _schritt(aus)
    assert schritt.startswith("Schritt 2: Erst prüfen, ob das Verhalten schon steht (Kit-BL-488). Lies die "
                              "Abnahmetests unter plans/team-kaskade-8-werte/stufe-1/ (sie sind gegen den heutigen "
                              "Code grün)"), schritt
    assert f"danach den Plan verwerfen (werkbank.py verwerfen {PLAN})" in schritt, schritt
    assert f"leg dem Menschen als A vor, ihn zurückzunehmen (werkbank.py verwerfen {AUFTRAG}, Kit-BL-490)" in schritt
    assert "den Lauf nur in der Stufe, die den Startblock ändert (Welle S12a)." in schritt, schritt
    assert "Mal für diesen Auftrag" not in aus, "der Halt vor dem Auftrag zählt nicht"
    assert "Befehl für den Menschen" not in aus, aus


def test_beim_zweiten_halt_sagt_es_stand_deutlich(git_repo, capsys, monkeypatch):
    _projekt(git_repo)
    _protokoll((JETZT, "fehler", HALT), (JETZT, "fehler", HALT))
    _roter_plan(git_repo)
    aus = _stand(git_repo, capsys, monkeypatch)
    assert "Stufe 1 bringt nichts Neues (Kit-BL-448), zum 2. Mal für diesen Auftrag: " in aus, aus
    assert _schritt(aus).endswith(" Es ist das 2. Mal für diesen Auftrag: Ein schärferer Auftrag hat es nicht "
                                  "geändert, das Verhalten steht sehr wahrscheinlich schon."), aus


def test_nach_dem_verwerfen_kommt_es_vor_dem_naechsten_plan(git_repo, capsys, monkeypatch):
    _projekt(git_repo)
    _protokoll((JETZT, "fehler", HALT))
    aus = _stand(git_repo, capsys, monkeypatch)
    schritt = _schritt(aus)
    assert schritt.startswith("Schritt 2: Auftrag committen, falls nicht committet; dann der Mensch: architekt plan"), \
        schritt
    assert (" Vorher: Der letzte Lauf von plan hielt, weil Stufe 1 nichts Neues bringt (oben); erst prüfen, ob das "
            f"Verhalten schon steht. Steht es, ist der Auftrag hinfällig (werkbank.py verwerfen {AUFTRAG}); ein "
            "schärferer Auftrag ändert daran nichts (Kit-BL-488).") in schritt, schritt
    assert "Befehl für den Menschen, wörtlich: " in aus, "plan noch einmal bleibt die Wahl des Menschen"


def test_ein_gruener_lauf_hebt_es_auf(git_repo, capsys, monkeypatch):
    _projekt(git_repo)
    _protokoll((JETZT, "fehler", HALT), (JETZT, "ok", ""))
    aus = _stand(git_repo, capsys, monkeypatch)
    assert "bringt nichts Neues" not in aus and "Kit-BL-488" not in aus, aus
    assert stand.nichts_neues(git_repo, PLAN) == (1, 1, False, "")


# --- BL-489: ein Auftrag auf einer Vermutung -------------------------------------------------------------------------

VERMUTUNG = ("# Vermutung Marv lokal: Punkt 2 aus plans/team-kaskade-7-x.md\n\nGrund: kein roter Test (Code 6)\n\n"
             "## Antwort\n\n### HM-14 — Leerzeichen umgehen den Ersatzwert\n- **Status**: an Frank übergeben\n"
             "- **Reproschritte**: 1. `printf '3\\n   \\n' | bash src/werkzeug.sh`\n")


def test_ein_auftrag_auf_einer_vermutung_wird_erst_geprueft(git_repo, capsys, monkeypatch):
    _schreibe(git_repo, NOTIZ, VERMUTUNG)
    _projekt(git_repo, lage=f"- Vermutung von Marv ({NOTIZ}): Leerzeichen umgehen den Ersatzwert.")
    aus = _stand(git_repo, capsys, monkeypatch)
    assert (f"Der Auftrag stützt sich auf eine Vermutung ohne roten Test ({NOTIZ}). Bevor plan läuft, prüfst du sie "
            f"mit ihren Reproschritten ({NOTIZ}: 1. `printf '3\\n   \\n' | bash src/werkzeug.sh`), in einem Ordner "
            "unter /tmp, mit Attrappen wie ein Test. Zeigt der Lauf schon das erwartete Verhalten, ist sie falsch: "
            f"Leg dem Menschen als A vor, den Auftrag zurückzunehmen (werkbank.py verwerfen {AUFTRAG}), keine Kaskade "
            "dafür (Kit-BL-489).") in aus, aus
    assert _schritt(aus).endswith(" Vorher die Vermutung prüfen (oben, Kit-BL-489)."), aus
    assert "Befehl für den Menschen, wörtlich: " in aus, aus


def test_nur_eine_vermutung_zaehlt(git_repo):
    _schreibe(git_repo, NOTIZ, "# Notiz Marv lokal: Punkt 2\n\nkein Befund\n")
    _projekt(git_repo, lage=f"- Siehe {NOTIZ}.")
    assert stand.vermutungen(git_repo, AUFTRAG) == []
    _schreibe(git_repo, AUFTRAG, _auftrag("- Eine Vermutung aus dem Gespräch."))
    assert stand.vermutungen(git_repo, AUFTRAG) == [("", "")]
    assert stand.vermutung_satz([("", "")], AUFTRAG).startswith(
        "Der Auftrag stützt sich auf eine Vermutung ohne roten Test. Bevor plan läuft, prüfst du sie, in einem Ordner")


# --- BL-490: verwerfen nimmt einen Auftrag zurück --------------------------------------------------------------------

def _verwerfen(repo, pfad):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("TEAM_", "CLAUDE"))}
    return subprocess.run([sys.executable, str(WERKBANK), "verwerfen", pfad], cwd=repo, capture_output=True,
                          text=True, encoding="utf-8", env=env)


def test_verwerfen_nimmt_einen_auftrag_zurueck(git_repo, capsys, monkeypatch):
    _projekt(git_repo)
    _schreibe(git_repo, PLAN, "# Kaskade 8 — Werte\n\n## Stufe 1 — säubern\n")
    _schreibe(git_repo, STUFE, "def test_trimmt_den_wert():\n    pass\n")
    _schreibe(git_repo, "plans/team-kaskade-8-werte/sequenz.md", "# Sequenz\n")
    _commit(git_repo, "docs(plan): Plan Kaskade 8")
    vorher = _git(git_repo, "rev-parse", "HEAD").strip()
    r = _verwerfen(git_repo, AUFTRAG)
    assert r.returncode == 0, r.stderr
    assert r.stdout.startswith(f"{AUFTRAG}: zurückgenommen, 4 Dateien ("), r.stdout
    assert "committet als " in r.stdout and "die Zeilen in .budget-ledger bleiben" in r.stdout, r.stdout
    # seit Welle S45 (Kit-BL-492) hält zurueckgenommen.md die Nummer
    assert sorted(p.name for p in (git_repo / "plans" / "team-kaskade-8-werte").iterdir()) == ["zurueckgenommen.md"]
    assert not (git_repo / PLAN).exists()
    assert _git(git_repo, "log", "-1", "--format=%s").strip() == ("docs(plan): Kaskade 8 - Auftrag zurückgenommen, "
                                                                 "keine Stufe gebaut (Kit-BL-490)")
    assert sorted(_git(git_repo, "diff", "--name-only", vorher, "HEAD").split()) == sorted(
        [AUFTRAG, PLAN, STUFE, "plans/team-kaskade-8-werte/sequenz.md",
         "plans/team-kaskade-8-werte/zurueckgenommen.md"])
    assert _git(git_repo, "status", "--porcelain") == ""
    assert "Schritt 1: der Auftrag" in _stand(git_repo, capsys, monkeypatch)


def test_ein_auftrag_ohne_commit_laesst_nur_die_nummer_zurueck(git_repo):
    """Seit Welle S45 (Kit-BL-492) committet verwerfen auch hier, nur die Datei, die die Nummer hält."""
    _schreibe(git_repo, "src/werkzeug.sh", "echo start\n")
    _commit(git_repo, "start")
    _schreibe(git_repo, AUFTRAG, _auftrag())
    r = _verwerfen(git_repo, AUFTRAG)
    assert r.returncode == 0 and "committet als" in r.stdout, r.stdout + r.stderr
    assert not (git_repo / AUFTRAG).exists() and _git(git_repo, "status", "--porcelain") == ""
    assert _git(git_repo, "show", "--name-only", "--format=", "HEAD").split() == [
        "plans/team-kaskade-8-werte/zurueckgenommen.md"]


@pytest.mark.parametrize("fall", ["gebaut", "abgeschlossen"])
def test_nach_einem_bau_oder_dem_abschluss_nimmt_es_nichts_zurueck(git_repo, fall):
    _projekt(git_repo)
    _schreibe(git_repo, PLAN, "# Kaskade 8 — Werte\n\n## Stufe 1 — säubern\n")
    _commit(git_repo, "docs(plan): Plan Kaskade 8")
    if fall == "gebaut":
        _schreibe(git_repo, "src/werkzeug.sh", "echo neu\n")
        _commit(git_repo, "feat(stufe-1): säubern")
    else:
        _schreibe(git_repo, "plans/kaskade-8-abschluss.md", "# Abschluss\n")
        _commit(git_repo, "docs: Abschluss")
    r = _verwerfen(git_repo, AUFTRAG)
    assert r.returncode == 1, r.stdout + r.stderr
    assert ("1 Stufe(n) schon gebaut" if fall == "gebaut" else "Kaskade 8 ist abgeschlossen") in r.stderr, r.stderr
    assert (git_repo / AUFTRAG).exists() and _git(git_repo, "status", "--porcelain") == ""


# --- Briefing und Hilfe ---------------------------------------------------------------------------------------------

def _text(*teile):
    pfad = WURZEL.joinpath(*teile)
    if not pfad.is_file():
        pytest.skip(f"{pfad.name} liegt hier nicht (Installation des Projekts)")
    return " ".join(pfad.read_text(encoding="utf-8").split())


def test_briefing_und_hilfe_sagen_es():
    briefing = _text("bootstrap", "consultant.md")
    assert ("Stützt er sich auf eine Vermutung (eine Notiz einer Prüfrolle ohne roten Test), prüfst du sie vorher mit "
            "ihren Reproschritten") in briefing
    assert ("Hält `plan`, weil Stufe 1 nichts Neues bringt (ihre Abnahmetests sind ohne Änderung grün), prüfst du "
            "zuerst, ob das Verhalten schon steht") in briefing
    assert "`{{PYTHON}} team/werkbank/werkbank.py verwerfen <auftrag>` ihn zurück" in briefing
    assert "den Lauf des ganzen Skripts nur in der Stufe, die seinen Startblock ändert" in briefing
    r = subprocess.run([sys.executable, str(WERKBANK), "--hilfe"], capture_output=True, text=True, encoding="utf-8")
    assert "  verwerfen <auftrag>           Nimmt einen hinfaelligen Auftrag zurueck (Welle S44)" in r.stdout
