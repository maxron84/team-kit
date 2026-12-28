"""BL-447 bis BL-450 (Skizze H, Welle S27): was Kaskade 2 im Feld unnötig stolpern ließ.

WAS IM FELD PASSIERT IST (2026-12-13)
    Stufe 2 des Plans war nach Stufe 1 schon erfüllt: ihr Abnahmetest grün, bevor sie gebaut war. bau lehnte sie
    zweimal ab („Abnahmetests ohne Änderung grün“, Exit 47), `stand` riet danach „weiter ab Stufe 2“, und der Berater
    baute den Lauf der Sequenz in den Befehl für den Abschluss ein. Vorher hielt die Startprüfung mit Exit 3, weil die
    Zeilen der Läufe des Architekten in `.budget-ledger` nicht committet waren. Zuletzt nannte `stand` für die
    Buchung der Kosten `<domaene>`, und der Berater riet den Namen des Projekts.

GEPRÜFT
    Der Plan legt eine letzte Stufe, die nichts Neues bringt, mit der Stufe davor zusammen, ohne einen Test zu
    verlieren, und hält an, wenn schon Stufe 1 nichts Neues bringt (BL-448). `stand` nennt nach so einer Ablehnung
    den Closeout (BL-449), den uncommitteten Ledger (BL-447) und die Domäne aus der Konfiguration (BL-450).
"""
import inspect
import json
import subprocess
from pathlib import Path

import pytest

import bauauftrag
import planer
import stand
import wege

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
PLAN = "plans/team-kaskade-2-neu.md"
STAMM = "plans/team-kaskade-2-neu"
WURZEL = Path(__file__).resolve().parents[3]
TEST_1 = "from probe import wert\n\n\ndef test_wert_ist_eins():\n    assert wert() == 1\n"
TEST_2 = "from probe import doppelt\n\n\ndef test_doppelt_ist_zwei():\n    assert doppelt() == 2\n"
ABGELEHNT = "Abnahmetests ohne Änderung grün — sie prüfen nichts, oder die Stufe ist schon gebaut"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8", newline="\n")


def _commit(repo, nachricht):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)


def _auftrag():
    return {"plan": PLAN, "pfad": f"{STAMM}/auftrag.md", "rumpf": "## Lage\n\n- Probe.\n",
            "kopf": {"Plan": "Kaskade 2 — Neu", "Typ": "Bau", "Auftrag": "wert liefert 1", "Vorbild": "keins"},
            "sprache": wege.SPRACHEN["python"]}


def _plan(repo, wert="2", doppelt="wert() * 2", test_2=TEST_2):
    """Ein Plan mit zwei Stufen an src/probe.py: Stufe 1 setzt wert auf 1, Stufe 2 schreibt doppelt neu."""
    _schreibe(repo, "pyproject.toml", PYPROJECT)
    _schreibe(repo, "src/probe.py", f"def wert():\n    return {wert}\n\n\ndef doppelt():\n    return wert() * 2\n")
    schnitt = [{"nr": 1, "titel": "Wert", "datei": "src/probe.py", "neu": False, "funktionen": ["wert"],
                "inhalt": "wert liefert 1"},
               {"nr": 2, "titel": "Doppelt", "datei": "src/probe.py", "neu": False, "funktionen": ["doppelt"],
                "inhalt": "doppelt liefert das Doppelte"}]
    texte = ["wert liefert 1.\n\n```python\ndef wert():\n    return 1\n```",
             f"doppelt liefert das Doppelte.\n\n```python\ndef doppelt():\n    return {doppelt}\n```"]
    _schreibe(repo, PLAN, planer.plan_text(_auftrag(), schnitt, texte, ["- naht src/probe.py.wert: liefert 1"]))
    _schreibe(repo, f"{STAMM}/stufe-1/tests/test_k2_stufe1.py", TEST_1)
    _schreibe(repo, f"{STAMM}/stufe-2/tests/test_k2_stufe2.py", test_2)
    _commit(repo, "plan")
    return schnitt, texte


# --- BL-448: eine Stufe, die nichts Neues bringt, schon im Plan ----------------------------------------------------

def test_plan_text_nennt_die_tests_einer_zusammengelegten_stufe():
    schnitt = [{"nr": 1, "titel": "Wert", "datei": "src/probe.py", "neu": False, "funktionen": ["wert"],
                "inhalt": "x", "abnahme_dazu": ["tests/test_k2_stufe2.py"]}]
    text = planer.plan_text(_auftrag(), schnitt, ["x\n\n```python\ndef wert():\n    return 1\n```"], ["- f"])
    assert "abnahme: tests/test_k2_stufe1.py\nabnahme: tests/test_k2_stufe2.py\n```" in text, text


def test_die_letzte_stufe_ohne_neues_wandert_mit_ihrem_test_zur_stufe_davor(git_repo):
    """Der Fall aus dem Feld: Stufe 2 ist nach Stufe 1 schon grün; vorher lehnte bau sie ab."""
    schnitt, texte = _plan(git_repo)
    a = _auftrag()
    assert planer.ueberfluessige_zusammenlegen(git_repo, a, schnitt, texte, ["- naht src/probe.py.wert: x"]) == [2]
    assert [s["nr"] for s in schnitt] == [1] and len(texte) == 1
    plan = (git_repo / PLAN).read_text(encoding="utf-8")
    assert "## Stufe 2" not in plan and "RALPH_CAP=1" in plan, plan
    assert [ab.ziel for ab in bauauftrag.lies(git_repo, PLAN, 1).abnahme] == [
        "tests/test_k2_stufe1.py", "tests/test_k2_stufe2.py"]
    assert (git_repo / STAMM / "stufe-1/tests/test_k2_stufe2.py").read_text(encoding="utf-8") == TEST_2
    assert not (git_repo / STAMM / "stufe-2").exists()
    assert planer.ueberfluessig_halt(git_repo, a, schnitt, texte) is None


def test_eine_stufe_mit_neuem_bleibt(git_repo):
    schnitt, texte = _plan(git_repo, doppelt="wert() * 3",
                           test_2="from probe import doppelt\n\n\ndef test_dreifach():\n    assert doppelt() == 3\n")
    assert planer.ueberfluessige_zusammenlegen(git_repo, _auftrag(), schnitt, texte, ["- f"]) == []
    assert len(schnitt) == 2 and (git_repo / STAMM / "stufe-2/tests/test_k2_stufe2.py").is_file()


def test_bringt_schon_stufe_eins_nichts_neues_haelt_der_plan_an(git_repo):
    """wert liefert schon 1: Der Auftrag steht, oder der Test prüft nichts; das entscheidet der Mensch (Exit 7)."""
    schnitt, texte = _plan(git_repo, wert="1")
    a = _auftrag()
    planer.ueberfluessige_zusammenlegen(git_repo, a, schnitt, texte, ["- f"])
    code, meldung = planer.ueberfluessig_halt(git_repo, a, schnitt, texte)
    assert code == 7 and "Stufe 1 bringt nichts Neues: Ihre Abnahmetests sind schon ohne Änderung grün" in meldung



def test_der_lauf_von_plan_prueft_nach_der_selbstpruefung():
    """Ohne Modell lässt sich _schritte hier nicht fahren; der Fall hält fest, dass es beides ruft, nach der
    Schleife."""
    quelle = inspect.getsource(planer._schritte)
    schleife = quelle.index("code, grund = selbst(")
    assert schleife < quelle.index("ueberfluessige_zusammenlegen(wurzel, a, schnitt, texte, fokus)")
    assert quelle.index("ueberfluessige_zusammenlegen(") < quelle.index("ueberfluessig_halt(wurzel, a, schnitt, texte)")

# --- BL-447, BL-449, BL-450: stand nach dem Bau -------------------------------------------------------------------

def _nach_dem_bau(repo, monkeypatch, eintraege, ledger_offen=False):
    """Plan, Sequenz, Stufe 1 gebaut; das Protokoll der Werkbank mit den Einträgen von bau."""
    _plan(repo)
    _schreibe(repo, ".ralph-plan", PLAN + "\n")
    _schreibe(repo, f"{STAMM}/sequenz.md", "# Sequenz\n")
    _schreibe(repo, ".budget-ledger", "2026-12-13 | 2 | 0.0000 | lokal | produkt | architekt | plan\n")
    _schreibe(repo, ".gitignore", "notizen/\n")
    _commit(repo, "sequenz")
    _schreibe(repo, "src/probe.py", "def wert():\n    return 1\n\n\ndef doppelt():\n    return wert() * 2\n")
    _commit(repo, "feat(stufe1): wert liefert 1")
    if ledger_offen:
        with open(repo / ".budget-ledger", "a", encoding="utf-8") as f:
            f.write("2026-12-13 | 2 | 0.0000 | lokal | produkt | ralph | Bau\n")
    _schreibe(repo, "notizen/protokoll.jsonl", "".join(
        json.dumps({"zeit": "2026-12-13T15:34:28+01:00", "quelle": f"{PLAN}#stufe-{nr}", "art": "bau",
                    "ergebnis": ergebnis, "grund": grund, "exit": 0 if ergebnis == "ok" else 3}) + "\n"
        for nr, ergebnis, grund in eintraege))
    monkeypatch.chdir(repo)
    monkeypatch.setenv("WERKBANK_NOTIZEN", "notizen")
    monkeypatch.delenv("TEAM_DOMAENEN", raising=False)
    monkeypatch.setattr(stand, "letzter_eintrag", lambda: None)


def test_nach_der_ablehnung_der_letzten_stufe_kommt_der_closeout(git_repo, monkeypatch, capsys):
    _nach_dem_bau(git_repo, monkeypatch, [(1, "ok", ""), (2, "abgelehnt", ABGELEHNT)])
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "Stufe 2: bau lehnte sie ab, ihre Abnahmetests sind ohne Änderung grün (Protokoll)." in aus, aus
    assert (f"Nächster Schritt laut Briefing: Schritt 4: Stufe 2 bringt nichts Neues, die Stufen davor sind gebaut; "
            "das dem Menschen in einem Satz sagen und den Closeout empfehlen, der Mensch: architekt abschluss "
            f"{PLAN}") in aus, aus
    assert "Weiter ab Stufe" not in aus and "Dazu .budget-ledger committen" not in aus, aus



def test_nach_dem_closeout_zaehlt_die_ablehnung_nicht_mehr(git_repo, monkeypatch, capsys):
    """Der Stand im Feld nach Kaskade 2: Fragen und Doc liegen; der Closeout ist schon gefahren."""
    _nach_dem_bau(git_repo, monkeypatch, [(1, "ok", ""), (2, "abgelehnt", ABGELEHNT)])
    _schreibe(git_repo, "plans/kaskade-2-abschluss-fragen.md", "# Fragen\n")
    _schreibe(git_repo, "plans/kaskade-2-abschluss.md", "# Kaskade 2 — Abschluss-Protokoll\n")
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "bau lehnte sie ab" not in aus, aus
    assert "Nächster Schritt laut Briefing: Schritt 4: Doc und Fragen committen" in aus, aus

def test_ein_spaeterer_bau_hebt_die_ablehnung_auf(git_repo, monkeypatch, capsys):
    _nach_dem_bau(git_repo, monkeypatch, [(1, "ok", ""), (2, "abgelehnt", ABGELEHNT), (2, "ok", "")])
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert "bau lehnte sie ab" not in aus and "Nächster Schritt laut Briefing: Schritt 3: Die Sequenz" in aus, aus


def test_ein_offener_ledger_steht_im_naechsten_schritt(git_repo, monkeypatch, capsys):
    _nach_dem_bau(git_repo, monkeypatch, [(1, "ok", "")], ledger_offen=True)
    assert stand.stand(git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Dazu .budget-ledger committen: Die Läufe haben dort Zeilen gebucht, und die Startprüfung der Sequenz "
            "hält an einem Baum an, der nicht leer ist (Exit 3, Kit-BL-447).") in aus, aus


def test_die_domaene_kommt_aus_der_konfiguration(tmp_path, monkeypatch):
    monkeypatch.delenv("TEAM_DOMAENEN", raising=False)
    assert stand.domaene(tmp_path) == "<domaene>"
    (tmp_path / ".budget-ledger").write_text("2026-12-13 | 2 | 0.0000 | lokal | produkt | ralph | Bau\n",
                                             encoding="utf-8")
    assert stand.domaene(tmp_path) == "produkt"
    (tmp_path / "team.config.sh").write_text('TEAM_DOMAENEN="${TEAM_DOMAENEN:-kunde kit}"\n', encoding="utf-8")
    assert stand.domaene(tmp_path) == "kunde"
    monkeypatch.setenv("TEAM_DOMAENEN", "umgebung")
    assert stand.domaene(tmp_path) == "umgebung"
    da = {"doc": True, "fragen": True, "sequenz": True, "plan": True, "auftrag": True}
    assert "--rollen-abschluss 2 produkt." in stand.naechster_schritt(PLAN, da, 2, 2, [], False, 2, "3", "",
                                                                       "produkt")


def test_das_briefing_sagt_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = briefing.read_text(encoding="utf-8")
    assert "bucht eine Zeile in `.budget-ledger`; die committest du mit, sonst hält die Startprüfung" in text
    assert "die Domäne nennt `stand` im Schritt 4." in text
    assert "fährst du die Sequenz nicht noch einmal\nund baust sie in keinen Befehl ein" in text
