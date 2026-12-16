"""Welle S38 (Kit-BL-474 bis Kit-BL-477): Was die Kaskade nach Kaskade 6 in `Feld K` zeigte. Der Owner brach sie am
2026-12-15 ab und schrieb: „du kannst eine Analyse fahren und das Update einspielen, Reihenfolge nach deinem
Ermessen.“ Der Plan lief fünfmal:

(1) BL-475: Viermal hielt plan an, weil die Vorlage zwei vorhandene Tests rot machte. Rot waren sie nur im ganzen
    Lauf: Zwei andere Tests legten eine Konfigurationsdatei im Projektordner an, sobald die Vorlage das Skript bis zum
    Schreiben kommen ließ, und die zwei lasen sie. plan nannte nur die zwei; der Berater suchte anderthalb Stunden.
    plan fährt jetzt die roten allein und sagt, welche Datei welche Tests anlegen.
(2) BL-474: Einmal lief plan grün und legte Stufe 2 mit Stufe 1 zusammen (Kit-BL-448); das stand nur auf dem
    Bildschirm. Der Berater sah eine Stufe, wo der Auftrag zwei entschied, hielt das für einen Fehler des Modells und
    verwarf den grünen Plan. Jetzt steht es im Plan (Annahmen), im Protokoll und in stand; das Briefing sagt, dass ein
    grüner Plan erst auf Wort des Menschen verworfen wird.
(3) BL-476: Der Berater nannte die Kaskade 8, obwohl die höchste 6 war, und wollte danach eine 7 schreiben, die stand
    nie gefunden hätte. stand sagt es, das Briefing nennt die Regel.
(4) BL-477: Für einen eskalierten Fund, dem ein Entscheid im Auftrag widersprach, empfahl der Berater wieder eine
    Kaskade. stand nennt jetzt die Entscheide und Axels Befund gleich daneben.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import planer
import selbstpruefung
import stand
import wege

WURZEL = Path(__file__).resolve().parents[3]
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
# Der Täter legt im Arbeitsordner eine Datei an, das Opfer verlangt, dass es sie nicht gibt; allein ist es grün.
TAETER = 'from pathlib import Path\n\n\ndef test_schreibt():\n    Path(".konfig").write_text("x=1\\n")\n'
OPFER = 'from pathlib import Path\n\n\ndef test_liest():\n    assert not Path(".konfig").exists()\n'
EHRLICH = "from probe import wert\n\n\ndef test_wert():\n    assert wert() == 2\n"
ROT = "def test_immer_rot():\n    assert 1 == 2\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8", newline="\n")


def _projekt(repo):
    _schreibe(repo, "pyproject.toml", PYPROJECT)
    _schreibe(repo, "src/probe.py", "def wert():\n    return 2\n")
    _schreibe(repo, "tests/test_a_taeter.py", TAETER)
    _schreibe(repo, "tests/test_b_opfer.py", OPFER)
    _schreibe(repo, "tests/test_c_ehrlich.py", EHRLICH)
    _schreibe(repo, "tests/test_d_rot.py", ROT)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "projekt")


# --- BL-475: rot nur im ganzen Lauf -------------------------------------------------------------------------------

def test_spuren_findet_das_opfer_und_den_taeter(git_repo, monkeypatch):
    _projekt(git_repo)
    monkeypatch.chdir(git_repo)
    tests = ["tests/test_a_taeter.py", "tests/test_b_opfer.py", "tests/test_c_ehrlich.py"]
    gruen, _ = selbstpruefung.tests_gruen(git_repo, [], tests)
    assert not gruen, "im ganzen Lauf ist das Opfer rot"
    allein, neu, von = selbstpruefung.spuren(git_repo, [], tests, ["tests/test_b_opfer.py"])
    assert (allein, neu, von) == (["tests/test_b_opfer.py"], [".konfig"], {".konfig": ["tests/test_a_taeter.py"]})
    assert not (git_repo / ".konfig").exists(), "alles lief in Wegwerf-Kopien"
    assert selbstpruefung.spuren(git_repo, [], tests + ["tests/test_d_rot.py"], ["tests/test_d_rot.py"]) == (
        [], [], {}), "ein Test, der auch allein rot ist, hat keine Spur"


def test_der_satz_zu_den_spuren():
    satz = planer.spuren_satz(["tests/test_b_opfer.py"], [".konfig"], {".konfig": ["tests/test_a_taeter.py"]})
    assert satz.startswith("Allein laufen tests/test_b_opfer.py grün: Rot werden sie erst nach anderen Tests")
    assert "Der Lauf legt im Projektordner an: .konfig von tests/test_a_taeter.py." in satz, satz
    assert "Geänderte Datei: tests/test_a_taeter.py), passt plan sie an" in satz, "seit Welle S41 (Kit-BL-480)"
    assert planer.spuren_satz(["t.py"], [], {}).endswith("die Reihenfolge der Tests macht den Unterschied.")


def test_plan_haelt_mit_der_ursache_statt_mit_dem_opfer(git_repo, monkeypatch):
    """Der Fall aus dem Feld im Kleinen: Die Vorlage ändert wert(), die Tests der Datei laufen gegen sie; das Opfer
    ist rot, weil der Täter vorher seine Datei anlegt. Kein Modell: Der Halt kommt vor dem Testschreiber."""
    _projekt(git_repo)
    monkeypatch.chdir(git_repo)
    tests = ["tests/test_a_taeter.py", "tests/test_b_opfer.py", "tests/test_c_ehrlich.py"]
    monkeypatch.setattr(planer, "bestand_tests", lambda wurzel, a, schnitt, nr: tests)
    schnitt = [{"nr": 1, "titel": "Wert", "datei": "src/probe.py", "neu": False, "funktionen": ["wert"],
                "inhalt": "x"}]
    texte = ["wert bleibt.\n\n```python\ndef wert():\n    return 2\n```"]
    a = {"plan": "plans/team-kaskade-2-x.md", "text": "Auftrag ohne Testdatei", "sprache": wege.SPRACHEN["python"]}
    code, satz = planer.bestand_pruefen(git_repo, a, "http://127.0.0.1:9", git_repo / "notizen", schnitt, texte,
                                        schnitt[0], {})
    assert code == 7 and satz.startswith("Die Vorlage macht vorhandene Tests rot: tests/test_b_opfer.py"), satz
    assert "Allein laufen tests/test_b_opfer.py grün" in satz and ".konfig von tests/test_a_taeter.py" in satz, satz
    assert satz.endswith("erst werkbank.py verwerfen plans/team-kaskade-2-x.md (Kit-BL-475)"), satz


# --- BL-474: eine Stufe, die entfiel, steht im Plan, im Protokoll und in stand ---------------------------------------

def test_die_annahme_und_der_grund_im_protokoll(tmp_path):
    a = {"plan": "plans/team-kaskade-2-x.md", "pfad": "plans/team-kaskade-2-x/auftrag.md", "rumpf": "## Lage\n",
         "kopf": {"Plan": "Kaskade 2 — X", "Typ": "Bau", "Auftrag": "x", "Vorbild": "keins"},
         "sprache": wege.SPRACHEN["python"], "entfallen": [2]}
    schnitt = [{"nr": 1, "titel": "Wert", "datei": "src/probe.py", "neu": False, "funktionen": ["wert"],
                "inhalt": "x"}]
    text = planer.plan_text(a, schnitt, ["x\n\n```python\ndef wert():\n    return 1\n```"], ["- f"])
    assert ("- Stufe 2 entfiel beim Planen: Ihre Abnahmetests waren nach der Stufe davor schon grün und prüfen jetzt "
            "sie (Kit-BL-448). Darum hat der Plan weniger Stufen als der Auftrag; das ist kein Fehler des Modells "
            "(Kit-BL-474).\n") in text, text
    assert "entfiel" not in planer.plan_text(dict(a, entfallen=[]), schnitt, ["x\n\n```python\nx = 1\n```"], ["- f"])
    meldung = ("Plan geschrieben: plans/team-kaskade-2-x.md, 1 Stufen, jede Stufe gegen ihre Tests grün; Stufe 2 "
               "entfiel, ihre Tests waren nach der Stufe davor schon grün und prüfen jetzt sie (Kit-BL-448).\nNächster "
               "Schritt: architekt aushaertung plans/team-kaskade-2-x.md")
    planer._ende(tmp_path, a, 0, meldung, 0)
    planer._ende(tmp_path, a, 0, "Plan geschrieben: x, 2 Stufen.", 0)
    zeilen = [json.loads(z) for z in (tmp_path / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()]
    assert zeilen[0]["grund"] == ("Stufe 2 entfiel, ihre Tests waren nach der Stufe davor schon grün und prüfen "
                                  "jetzt sie (Kit-BL-448).") and zeilen[0]["ergebnis"] == "ok"
    assert zeilen[1]["grund"] == "", "ohne Stufe, die entfiel, bleibt der Grund leer"


def test_zusammenlegen_merkt_sich_die_stufe(git_repo, monkeypatch):
    monkeypatch.setattr(planer, "stufe_ueberfluessig", lambda wurzel, plan, schnitt, texte, nr: nr == 2)
    monkeypatch.setattr(planer.bauauftrag, "lies", lambda wurzel, plan, nr: type("A", (), {"abnahme": []})())
    a = {"plan": "plans/team-kaskade-2-x.md", "pfad": "plans/team-kaskade-2-x/auftrag.md", "rumpf": "## Lage\n",
         "kopf": {"Plan": "Kaskade 2 — X", "Typ": "Bau", "Auftrag": "x", "Vorbild": "keins"},
         "sprache": wege.SPRACHEN["python"]}
    schnitt = [{"nr": n, "titel": "W", "datei": "src/probe.py", "neu": False, "funktionen": ["wert"], "inhalt": "x"}
               for n in (1, 2)]
    texte = ["x\n\n```python\ndef wert():\n    return 1\n```"] * 2
    (git_repo / "plans").mkdir()
    assert planer.ueberfluessige_zusammenlegen(git_repo, a, schnitt, texte, ["- f"]) == [2]
    assert a["entfallen"] == [2]
    assert "- Stufe 2 entfiel beim Planen" in (git_repo / a["plan"]).read_text(encoding="utf-8")


def test_stand_nennt_die_stufe_die_entfiel(git_repo, monkeypatch, capsys):
    plan = "plans/team-kaskade-2-x.md"
    _schreibe(git_repo, "plans/team-kaskade-2-x/auftrag.md", "## Entscheide\n\n- 1: A — zwei Stufen\n")
    _schreibe(git_repo, plan, "# Kaskade 2 — X\n\n## Stufe 1 — a\n\n## Annahmen\n\n"
                              + planer.entfallen_annahme([2]))
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "plan")
    monkeypatch.chdir(git_repo)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Plan: Stufe 2 entfiel beim Planen: Ihre Abnahmetests waren nach der Stufe davor schon grün und prüfen "
            "jetzt sie (Kit-BL-448). Darum hat der Plan weniger Stufen als der Auftrag; das ist kein Fehler des "
            "Modells (Kit-BL-474). Den Plan deshalb nicht verwerfen.\n") in aus, aus


# --- BL-476: die Nummer der Kaskade -------------------------------------------------------------------------------

def test_stand_sagt_wenn_eine_nummer_fehlt(git_repo, monkeypatch, capsys):
    _schreibe(git_repo, "plans/team-kaskade-6-a/auftrag.md", "## Lage\n")
    _schreibe(git_repo, "plans/team-kaskade-6-a.md", "# Kaskade 6\n\n## Stufe 1 — a\n")
    _schreibe(git_repo, "plans/kaskade-6-abschluss.md", "# Abschluss\n")
    _schreibe(git_repo, "plans/team-kaskade-8-b/auftrag.md", "## Lage\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "kaskaden")
    monkeypatch.chdir(git_repo)
    assert stand.kaskaden_nummern(git_repo) == [6, 8]
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Kaskade 8 folgt auf Kaskade 6, die Nummern dazwischen fehlen. Das bleibt so und ist in Ordnung: Benenne "
            "keine Kaskade um, auch diese nicht (Kit-BL-492). Erst eine neue Kaskade nach ihr trägt die 9, nie eine "
            "kleinere: stand folgt immer der höchsten Nummer (Kit-BL-476).") in aus, aus  # Wortlaut seit Welle S45
    _schreibe(git_repo, "plans/team-kaskade-7-c/auftrag.md", "## Lage\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "sieben")
    assert stand.stand(git_repo) == 0
    assert "Kit-BL-476" not in capsys.readouterr().out, "ohne Lücke kein Satz"


# --- BL-477: Entscheide und Axels Befund neben dem eskalierten Fund -------------------------------------------------

def test_stand_nennt_entscheide_und_axels_befund(git_repo, monkeypatch, capsys):
    _schreibe(git_repo, "plans/team-kaskade-6-a/auftrag.md",
              "Plan: Kaskade 6 — A\n---\n## Lage\n\n- x\n\n## Entscheide\n\n- 1: A — zwei Fragen beim Start\n"
              "- 3: A — nur zwei Abfragen, weiteres ist kein Teil dieser Kaskade\n\n## Schnittstelle\n\n- y\n")
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n\n### HM-8 — Fehlende dritte Abfrage\n\n"
                                              "- **Status**: an Mensch eskaliert\n")
    _schreibe(git_repo, "plans/ermittlungsakten/AX-4.md",
              "# AX-4 — Fehlende dritte Abfrage (Bezug: HM-8)\n\n## Root-Cause\n\nUrsache: Test (tests/test_hm8.py). "
              "Der Test verlangt mehr, als der Fund zusagt.\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "k6")
    monkeypatch.chdir(git_repo)
    monkeypatch.setenv(stand.OHNE_BEWEIS, "1")
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Offen im Beutebuch: HM-8 (an Mensch eskaliert) — Akte AX-4: Ursache: Test (tests/test_hm8.py). Der Test "
            "verlangt mehr, als der Fund zusagt.") in aus, aus
    assert ("Die Entscheide dort: - 1: A — zwei Fragen beim Start - 3: A — nur zwei Abfragen, weiteres ist kein Teil "
            "dieser Kaskade\n") in aus, aus
    assert stand.entscheide(git_repo, "plans/fehlt.md") == [] and stand.axels_befund(git_repo, "HM-9") == ""


# --- das Briefing ---------------------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("`<N>` ist die höchste Nummer im Plan-Ordner plus eins, auch für eine Kaskade, die du vorziehst: `stand` "
            "folgt immer der höchsten.") in text
    assert ("Hat der Plan weniger Stufen als der Auftrag, nennt er unter Annahmen, welche entfiel, weil ihre Tests nach "
            "der Stufe davor schon grün waren: Das ist richtig so. Weicht ein grüner Plan sonst vom Auftrag ab, legst "
            "du es dem Menschen vor; `verwerfen` erst auf seine Antwort.") in text
    assert ("Sagt `plan`, rote Tests seien allein grün und andere Tests legten eine Datei im Projektordner an, ist das "
            "die Ursache, und du suchst nicht weiter") in text, "seit Welle S41 mit dem Weg (Kit-BL-480)"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))

