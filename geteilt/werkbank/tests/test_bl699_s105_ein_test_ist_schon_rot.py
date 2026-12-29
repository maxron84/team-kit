"""Skizze H, Welle S105 (Kit-BL-699): Ein Test ist rot, ohne dass eine Kaskade lief; ein Frank-Fix behebt ihn.

plan, bau und jeder andere Frank-Fix verlangen eine grüne Suite. Wurde ein Test ohne Kaskade rot, etwa weil jemand den
Code von Hand änderte, hielt alles an, und reparieren musste es der Mensch, der kein Techniker ist.

WAS HIER GEPRUEFT WIRD
    (1) Die Zeile Rot: <Testdatei> in frankfix.md, und welchen Code ein Test prüft.
    (2) Das Teilen der Testdatei: Die roten gehen als Reproducer zu Frank, die grünen bleiben, wo sie sind.
    (3) Der Lauf mit einem Modell als Attrappe: Fund, Fix, alles wieder grün; zwei rote Dateien; schon grün; nicht zu
        laden; Frank scheitert, und die Suite ist trotzdem wieder grün.
    (4) plan, bau und stand nennen den Weg, und ein Frank-Fix nur mit Zeilen Rot: wartet auf keine Kaskade.
"""
import subprocess
import sys

import pytest

import axel
import bau
import frank
import frankfix
import planer
import stand
from test_bl536_s58_das_diagramm import _commit, _schreibe
from test_bl552_s64_spontane_frank_fixes import _frankfix, _git, _status_setzen

PREIS = '"""preis: rechnet."""\n\n\ndef summe(preis, stueck):\n    """Der Preis für alle Stücke."""\n    return preis * stueck\n'
KAPUTT = PREIS.replace("preis * stueck", "preis + stueck")
KASSE = '"""kasse: druckt."""\n\n\ndef bon(betrag):\n    """Eine Zeile."""\n    return f"Summe: {betrag} Euro"\n'
TESTS = '''"""Tests der Stufe 1."""
import pytest

import preis

EINS = 1


@pytest.fixture
def drei():
    return 3


def test_null():
    assert preis.summe(0, 0) == 0


# zwei Stück kosten doppelt
@pytest.mark.parametrize("stueck", [2, 4])
def test_mehrere(stueck, drei):
    assert preis.summe(drei, stueck) == drei * stueck


def test_heisst_noch_so():
    assert callable(preis.summe)
'''
BUCH = "# Beutebuch\n\n## Funde\n\n### HM-7 — alt\n- **Status**: erledigt (Frank-Fix, 1234567)\n"
ZWEITE = 'import kasse\n\n\ndef test_bon():\n    assert kasse.bon(3) == "Summe: 3 €"\n'


@pytest.fixture
def projekt(git_repo, monkeypatch):
    """Ein Projekt, dessen Code jemand von Hand kaputt machte; die Tests laden aus src/."""
    for name, text in (("src/preis.py", PREIS), ("src/kasse.py", KASSE), ("tests/test_k1_stufe1.py", TESTS),
                       ("tests/conftest.py", "import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path("
                                             "__file__).resolve().parents[1] / \"src\"))\n"),
                       ("plans/beutebuch.md", BUCH), ("CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n")):
        _schreibe(git_repo, name, text)
    _commit(git_repo, "feat: Stufe 1")
    _schreibe(git_repo, "src/preis.py", KAPUTT)
    _commit(git_repo, "von Hand")
    monkeypatch.chdir(git_repo)
    return git_repo


def _suite(repo):
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=repo,
                          capture_output=True, text=True, encoding="utf-8", timeout=120, check=False)


@pytest.fixture
def frank_kann(monkeypatch):
    """Frank ohne Modell: Er setzt den richtigen Code, legt den Test des Auftrags in die Suite und erledigt den Fund."""
    spur = []

    def fake(wurzel, hm=None):
        spur.append((hm, _suite(wurzel).returncode))
        f = frank.fund((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
        quelle = wurzel / frank.quelle_pfad(hm, f["reproducer"])
        _schreibe(wurzel, f["reproducer"], quelle.read_text(encoding="utf-8"))
        _schreibe(wurzel, "src/preis.py", PREIS)
        _schreibe(wurzel, "src/kasse.py", KASSE.replace("Euro", "€"))
        _commit(wurzel, f"fix(frank): {hm}")
        _status_setzen(wurzel, hm, "erledigt (Frank-Fix, abc1234)", f"docs: {hm} erledigt")
        return 0, f"{hm} erledigt"
    monkeypatch.setattr(frank, "frank", fake)
    monkeypatch.setattr(frankfix, "diagramm_neu", lambda *_: None)
    return spur


# --- (1) die Zeile --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("zeile", [
    "Rot: tests/test_x.py", "- Rot: `tests/test_x.py`", "Rot: tests/test_x.py::test_a", "Rot: `tests/test_x.py::test_a[1-b]`"])
def test_die_zeile_nennt_die_testdatei(zeile):
    eintrag, = frankfix.eintraege(f"# Frank-Fix\n\n{zeile}\n")
    assert (eintrag["art"], eintrag["rot"], eintrag["code"]) == ("rot", "tests/test_x.py", [])


def test_mit_dem_code_dahinter_und_neben_anderen_fehlern():
    liste = frankfix.eintraege("Rot: tests/test_x.py, `src/a.py`, src/b.py\nAus: notizen/harry/a.md\n\nGemeldet: Weg.\n### T\n- x\n"
                               "Rot: tests/test_y.py\n")
    assert [e["art"] for e in liste] == ["rot", "notiz", "block", "rot"] and liste[0]["code"] == ["src/a.py", "src/b.py"]
    assert liste[2]["block"] == "### T\n- x"


@pytest.mark.parametrize("zeile, grund", [
    ("Rot: src/preis.py", "ist keine Testdatei unter tests/"), ("Rot: tests/test_fehlt.py", "gibt es nicht"),
    ("Rot: tests/test_k1_stufe1.py, src/fehlt.py", "src/fehlt.py liegt nicht unter src/")])
def test_was_nicht_stimmt_sagt_schon_stand(projekt, zeile, grund):
    _frankfix(projekt, f"# Frank-Fix\n\n{zeile}\n")
    assert grund in frankfix.vorpruefung(projekt)
    assert frankfix.main([], projekt) == frankfix.EXIT_FALSCH


@pytest.mark.parametrize("text, code", [
    ("import preis\n", ["src/preis.py"]), ("from preis import summe\n", ["src/preis.py"]),
    ("import os, kasse\nimport preis\n", ["src/kasse.py", "src/preis.py"]),
    ('SKRIPT = WURZEL / "src" / "kasse.py"\n', ["src/kasse.py"]), ("# preise steigen\n", [])])
def test_welchen_code_ein_test_prueft(projekt, text, code):
    assert frankfix.code_zum_test(projekt, text) == code


# --- (2) das Teilen -------------------------------------------------------------------------------------------------

def test_die_gruenen_bleiben_die_roten_gehen():
    rest, rote = frankfix.rot_teilen(TESTS, ["test_mehrere", "test_mehrere"])
    assert "test_mehrere" not in rest and "zwei Stück" not in rest and "parametrize" not in rest
    assert all(t in rest for t in ("def test_null", "def test_heisst_noch_so", "def drei", "EINS = 1", "import preis"))
    assert "test_null" not in rote and "test_heisst_noch_so" not in rote
    assert all(t in rote for t in ("# zwei Stück kosten doppelt\n@pytest.mark.parametrize", "def drei", "import preis"))
    compile(rest, "rest", "exec"), compile(rote, "rote", "exec")


def test_sind_alle_rot_geht_die_ganze_datei():
    assert frankfix.rot_teilen(TESTS, ["test_null", "test_mehrere", "test_heisst_noch_so"]) == (None, TESTS)
    klasse = "class TestX:\n    def test_a(self):\n        assert False\n\n\ndef test_b():\n    pass\n"
    assert frankfix.rot_teilen(klasse, ["TestX"]) == (None, klasse), "eine Klasse teilt es nicht"


# --- (3) der Lauf ---------------------------------------------------------------------------------------------------

def test_frank_behebt_den_roten_test(projekt, frank_kann, capsys):
    assert _suite(projekt).returncode == 1
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k1_stufe1.py\n")
    assert frankfix.main([], projekt) == 0, capsys.readouterr().err
    assert frank_kann == [("HM-8", 0)], "für Frank ist der Rest der Suite grün"
    lauf = _suite(projekt)
    assert lauf.returncode == 0 and "4 passed" in lauf.stdout, "kein Test ging verloren: " + lauf.stdout
    assert "test_mehrere" in (projekt / "tests/test_hm8_k1_stufe1.py").read_text(encoding="utf-8")
    assert "test_mehrere" not in (projekt / "tests/test_k1_stufe1.py").read_text(encoding="utf-8")
    fund = frank.fund((projekt / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-8")
    assert fund["titel"] == "Das Programm tut nicht mehr, was 2 Tests in tests/test_k1_stufe1.py verlangen"
    assert "src/preis.py" in fund["dateien"] and "hat Frank das Programm, nicht den Test" in capsys.readouterr().out
    assert "assert 5 == (3 * 2)" in fund["block"], fund["block"]
    assert not (projekt / frankfix.pfad()).exists() and _git(projekt, "status", "--short") == ""


def test_zwei_rote_dateien_erst_beide_heraus_dann_frank(projekt, frank_kann, capsys):
    _schreibe(projekt, "tests/test_k2_stufe1.py", ZWEITE)
    _commit(projekt, "noch einer")
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k1_stufe1.py\nRot: tests/test_k2_stufe1.py\n")
    assert frankfix.main([], projekt) == 0, capsys.readouterr().err
    assert [c for _, c in frank_kann] == [0, 0] and [h for h, _ in frank_kann] == ["HM-8", "HM-9"]
    assert not (projekt / "tests/test_k2_stufe1.py").exists() and (projekt / "tests/test_hm9_k2_stufe1.py").is_file()
    assert _suite(projekt).returncode == 0


def test_schon_gruen_ist_nichts_zu_tun(projekt, frank_kann, capsys):
    _schreibe(projekt, "src/preis.py", PREIS)
    _commit(projekt, "wieder heil")
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k1_stufe1.py\n")
    assert frankfix.main([], projekt) == 0 and frank_kann == []
    assert "ist grün, nichts zu beheben" in capsys.readouterr().out and not (projekt / frankfix.pfad()).exists()


def test_was_nicht_laedt_ist_kein_fund(projekt, frank_kann, capsys):
    _schreibe(projekt, "tests/test_k2_stufe1.py", "import preis\nimport gibt_es_nicht\n\n\ndef test_a():\n    pass\n")
    _commit(projekt, "noch einer")
    vorher = _git(projekt, "ls-files", "tests", "plans/beutebuch.md")
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k2_stufe1.py\n")
    assert frankfix.main([], projekt) == frankfix.EXIT_NICHT and frank_kann == []
    aus = capsys.readouterr()
    assert "lässt sich nicht laden" in aus.out and "gibt_es_nicht" in aus.err
    assert _git(projekt, "ls-files", "tests", "plans/beutebuch.md") == vorher
    assert "HM-8" not in (projekt / "plans/beutebuch.md").read_text(encoding="utf-8")


def test_ein_abgebrochener_lauf_legt_den_fund_nicht_noch_einmal_an(projekt, frank_kann, capsys):
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k1_stufe1.py\n")
    code, _, hm = frankfix.rot_anlegen(projekt, frankfix.lesen(projekt)[0])
    assert (code, hm) == (0, "HM-8") and _suite(projekt).returncode == 0
    assert frankfix.vorpruefung(projekt) == ""
    assert frankfix.main([], projekt) == 0 and [h for h, _ in frank_kann] == ["HM-8"], capsys.readouterr().err


@pytest.mark.parametrize("akte, satz", [
    (False, "A (empfohlen) — die nächste Kaskade behebt es"), (True, "A (empfohlen) — den Test aufgeben")])
def test_scheitert_frank_laeuft_die_suite_trotzdem_wieder(projekt, monkeypatch, capsys, akte, satz):
    def scheitert(wurzel, hm=None):
        _status_setzen(wurzel, hm, frank.AN_AXEL, "docs: an Axel")
        return 6, "nicht behoben"

    def ermittelt(wurzel, hm=None):
        if akte:
            _schreibe(wurzel, "plans/ermittlungsakten/AX-1.md",
                      f"# AX-1 — {hm}\n\n- **Fund**: {hm}\n- **Ursache**: Test (`tests/test_hm8_k1_stufe1.py`)\n")
        _status_setzen(wurzel, hm, f"{frank.AN_MENSCH} (AX-1)", "docs: AX-1")
        return 0, "AX-1"
    monkeypatch.setattr(frank, "frank", scheitert)
    monkeypatch.setattr(axel, "axel", ermittelt)
    monkeypatch.setattr(frankfix, "akten_tests",
                        lambda *_: {"tests/test_hm8_k1_stufe1.py": "plans/ermittlungsakten/AX-1.md"} if akte else {})
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k1_stufe1.py\n")
    assert frankfix.main([], projekt) == frankfix.EXIT_NICHT
    aus = capsys.readouterr().out
    assert satz in aus and "frankfix --verwerfen HM-8" in aus, aus
    lauf = _suite(projekt)
    assert lauf.returncode == 0 and "2 passed" in lauf.stdout


def test_ohne_modell_bis_zum_auftrag_an_frank(projekt):
    """Franks Auftrag, wie ihn bau liest: der rote Test als Abnahme, der Code dazu zum Ändern."""
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k1_stufe1.py\n")
    assert frankfix.rot_anlegen(projekt, frankfix.lesen(projekt)[0])[2] == "HM-8"
    auftrag = bau.bauauftrag.lies(projekt, frank.plan_pfad("HM-8"), 1)
    assert auftrag.aendern == ["src/preis.py"] and [a.ziel for a in auftrag.abnahme] == ["tests/test_hm8_k1_stufe1.py"]
    assert _git(projekt, "status", "--short", "--", "src", "tests", "plans/beutebuch.md") == ""


# --- (4) wer den Weg nennt ------------------------------------------------------------------------------------------

def test_plan_nennt_den_weg(projekt):
    satz = planer.bestand_vorher(projekt, planer.PY)()
    assert "„Rot: tests/test_k1_stufe1.py“" in satz and frankfix.pfad() in satz and "Der Weg (Kit-BL-699)" in satz


def test_ohne_roten_test_kein_weg():
    assert frankfix.rot_weg("ERROR tests/test_x.py - ModuleNotFoundError\n") == ""
    assert frankfix.rot_weg("FAILED tests/test_x.py::test_a - x\nFAILED tests/test_y.py::test_b\n").count("Rot: ") == 2


def test_ein_frank_fix_nur_mit_rot_wartet_nicht(projekt):
    da = {"auftrag": True, "plan": True, "doc": False}
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k1_stufe1.py\n")
    assert stand.frankfix_lage(projekt, 2, da, False, None, None) == (True, True, True)
    assert "ein roter Test" in stand.frankfix_satz(projekt)
    _frankfix(projekt, "# Frank-Fix\n\nRot: tests/test_k1_stufe1.py\nAus: notizen/harry/a.md\n")
    assert stand.frankfix_lage(projekt, 2, da, False, None, None) == (True, True, False)
