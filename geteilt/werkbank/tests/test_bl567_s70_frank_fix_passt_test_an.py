"""Skizze H, Welle S70 (Kit-BL-567): Ein Frank-Fix passt auf Freigabe des Menschen einen Test an, der einen Fehler
festschreibt.

DER ANLASS (2026-12-22)
    Der Owner nach Kaskade 5 in `Feld L`: „Die ganze Kaskade hätte m.M.n. auch in einem Frankfix erledigt werden
    können, korrigiere mich in beiden Punkten falls ich falsch liege“. Die Analyse gab ihm recht: Zwei Funktionen in
    einer Datei waren falsch, Frank-Fix-Größe; aber die Abnahmetests von Kaskade 4 schrieben die erfundene Form der
    Antwort fest, und den Test einer Kaskade änderte nur plan. Daran war schon der Frank-Fix zu HM-10 gescheitert
    (Axel: Ursache Test, „den ändert nur der Architekt“). Auf die Frage, ob ein Frank-Fix solche Tests künftig
    anpassen darf, wenn sie nachweislich einen Fehler festschreiben (Axel nennt den Test als Ursache, und der Mensch
    gibt ihn frei): „A“.

WAS HIER GEPRUEFT WIRD
    (1) frankfix.md: eine Zeile Fund: HM-<n>, darunter je Test eine Zeile Geänderte Datei: <Pfad>.
    (2) freigeben: nur ein Test, den eine Akte zum Fund als Ursache nennt, und kein Reproducer; die Freigabe steht
        danach im Fund, der Fund geht an Frank zurück, Franks Plan nennt den Test unter aendern und die Akte.
    (3) testanpassung: was sich am Test ändern darf; und ein echter Lauf von bau mit einer Attrappe des Servers.
    (4) Nach einer Eskalation nennen frankfix und stand den Weg, mit Akte und Belegen; frankfix fährt den Fund.
    (5) Briefing des Beraters, Hilfe und Anleitung sagen es.
"""
import subprocess
import sys
from pathlib import Path

import pytest

import axel
import bauauftrag
import frank
import frankfix
import stand
import testanpassung
from test_bl452_bl454_s29_was_kaskade3_zeigte import BAU_PLAN, Z, _bau
from test_bl487_s43_handabnahme import _antworten, _kaskade
from test_bl536_s58_das_diagramm import _commit, _schreibe
from test_bl564_bl566_s69_was_kaskade_5_zeigte import AUFTRAG, LIGA

WERKBANK = Path(__file__).resolve().parents[1]
KIT = WERKBANK.parents[1]
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — alt\n- **Status**: erledigt (Frank-Fix, 1234567)\n"
        "- **Reproducer-Test**: `tests/test_hm7_x.py`\n\n"
        "### HM-10 — bezug liest einen Schlüssel, den er nie abfragt\n- **Angreifer**: Mensch (Frank-Fix)\n"
        "- **Schweregrad**: hoch\n- **Status**: an Mensch eskaliert\n- **Stand**: 2026-12-21 — eskaliert\n"
        "- **Reproschritte**: 1. `python3 src/liga.py bezug`\n"
        '- **Erwartung**: Zusicherung "Bezug schreibt die Tabelle": Meldung "Bezug erfolgreich."\n'
        "- **Realität**: Meldung mit KeyError 'teams'\n"
        "- **Ort des Fixes**: `src/liga.py` (`_fetch_bundesliga`)\n"
        "- **Reproducer-Test**: `tests/test_hm10_liga.py`\n")
AKTE = ("# AX-3 — bezug liest einen Schlüssel, den er nie abfragt (Bezug: HM-10)\n\n"
        "Geschrieben von werkbank.py axel (lokal).\n\n## Root-Cause\n\n"
        "Ursache: Test (tests/test_k4_stufe1.py). — Die Attrappe antwortet mit einer Form, die der Dienst nie "
        "schickt.\n\n## Warum Franks Versuche scheiterten\n\nVersuch 1: tests/test_k4_stufe1.py rot.\n\n"
        "## Schrittweiser Fix-Plan\n\n1. In `tests/test_k4_stufe1.py` die Attrappe `_antwort` auf die echte Form "
        "stellen; `_write_bundesliga` liest `standings`.\n\n## Neuer Test\n\nkein neuer Test: tests/test_k4_stufe1.py "
        "ist ein Abnahmetest einer Kaskade (plans/team-kaskade-4-bezug/stufe-1/tests/test_k4_stufe1.py); den ändert "
        "nur der Architekt\n")
K4 = '''import liga


def _antwort():
    return {"standings": [{"type": "TOTAL", "standingGroups": [{"table": []}]}]}


def test_k4_schreibt_die_tabelle(tmp_path):
    assert liga._write_bundesliga(tmp_path / "x.db", {"teams": [], "stand": _antwort()}) is None
'''
REPRO = "import liga\n\n\ndef test_hm10():\n    assert liga.main([]) == 0\n"
FRANKFIX = "Fund: HM-10\nGeänderte Datei: tests/test_k4_stufe1.py\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    """Das Feld nach dem ersten Frank-Fix zu HM-10: eskaliert, AX-3 nennt den Test von Kaskade 4 als Ursache."""
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/liga.py": LIGA, "plans/beutebuch.md": BUCH,
                         "plans/ermittlungsakten/AX-3.md": AKTE, "tests/test_k4_stufe1.py": K4,
                         "tests/test_k4_stufe2.py": K4, "tests/test_hm7_x.py": REPRO,
                         "plans/team-kaskade-4-bezug/stufe-1/tests/test_k4_stufe1.py": K4,
                         "plans/team-kaskade-5-bezug/auftrag.md": AUFTRAG,
                         "plans/frank/hm-10/stufe-1/tests/test_hm10_liga.py": REPRO}.items():
        _schreibe(git_repo, name, inhalt)
    f = frank.fund(BUCH, "HM-10")
    _schreibe(git_repo, frank.plan_pfad("HM-10"), frank.plan_text(f, ["src/liga.py"], [], git_repo))
    _commit(git_repo, "feld nach dem ersten Frank-Fix")
    return git_repo


def _status(repo, hm="HM-10"):
    return frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), hm)["status"]


# --- (1) die Datei --------------------------------------------------------------------------------------------------

def test_fund_und_geaenderte_datei():
    inhalt = ("# Frank-Fix\n\nFund: HM-10\nGeänderte Datei: tests/test_k4_stufe1.py\n"
              "- Geaenderte Datei: `tests/test_k4_stufe2.py`\n\nAus: notizen/harry/a-punkt-1.md\n")
    liste = frankfix.eintraege(inhalt)
    assert [e["art"] for e in liste] == ["fund", "notiz"]
    assert liste[0]["hm"] == "HM-10"
    assert liste[0]["geaendert"] == ["tests/test_k4_stufe1.py", "tests/test_k4_stufe2.py"]
    assert liste[0]["text"] == ("Fund: HM-10\nGeänderte Datei: tests/test_k4_stufe1.py\n"
                                "Geänderte Datei: tests/test_k4_stufe2.py")
    assert "geaendert" not in liste[1]


def test_geaenderte_datei_unter_einem_block_gehoert_zu_ihm_aber_nicht_in_den_block():
    liste = frankfix.eintraege("Gemeldet: Satz\n### Titel\n- **Ort des Fixes**: `src/liga.py`\n\n"
                               "Geänderte Datei: tests/test_k4_stufe1.py\n")
    assert len(liste) == 1 and liste[0]["art"] == "block"
    assert liste[0]["geaendert"] == ["tests/test_k4_stufe1.py"]
    assert liste[0]["block"] == "### Titel\n- **Ort des Fixes**: `src/liga.py`"


# --- (2) freigeben --------------------------------------------------------------------------------------------------

def test_akten_tests_nennen_die_ursache_je_fund(projekt):
    _schreibe(projekt, "plans/ermittlungsakten/AX-4.md", AKTE.replace("HM-10", "HM-7"))
    _schreibe(projekt, "plans/ermittlungsakten/AX-12.md",
              AKTE.replace("Ursache: Test (tests/test_k4_stufe1.py)", "Ursache: Test (tests/test_k4_stufe2.py)"))
    _schreibe(projekt, "plans/ermittlungsakten/AX-5.md",
              AKTE.replace("Ursache: Test (tests/test_k4_stufe1.py)", "Ursache: Code"))
    assert frankfix.akten_tests(projekt, "HM-10") == {
        "tests/test_k4_stufe1.py": "plans/ermittlungsakten/AX-3.md",
        "tests/test_k4_stufe2.py": "plans/ermittlungsakten/AX-12.md"}


def test_freigeben_traegt_ein_gibt_an_frank_und_schreibt_den_plan_neu(projekt):
    assert frankfix.freigeben(projekt, "HM-10", ["tests/test_k4_stufe1.py"]) == "HM-10"
    buch = (projekt / "plans/beutebuch.md").read_text(encoding="utf-8")
    assert ("- **Ort des Fixes**: `src/liga.py` (`_fetch_bundesliga`)\n- **Geänderte Datei**: "
            "`tests/test_k4_stufe1.py` (freigegeben vom Menschen für den Frank-Fix, Kit-BL-567)\n"
            "- **Reproducer-Test**: `tests/test_hm10_liga.py`") in buch
    f = frank.fund(buch, "HM-10")
    assert f["status"] == frank.OFFEN and f["freigegeben"] == ["tests/test_k4_stufe1.py"]
    assert frank.pruefe(f, projekt) == (["src/liga.py", "tests/test_k4_stufe1.py"],
                                        ["plans/ermittlungsakten/AX-3.md"])
    plan = (projekt / "plans/frank/hm-10.md").read_text(encoding="utf-8")
    assert "aendern: src/liga.py\naendern: tests/test_k4_stufe1.py\nlesen: plans/ermittlungsakten/AX-3.md\n" in plan
    assert "funktion: _antwort" not in plan and "funktion: _write_bundesliga" in plan  # Namen nur aus src (K26)
    assert "Freigabe des Menschen (Kit-BL-567): tests/test_k4_stufe1.py schreibt den Fehler fest" in plan
    assert "=== ECHTE ANTWORT DES DIENSTES ===" in plan and '"won": 10' in plan
    auftrag = bauauftrag.lies(projekt, "plans/frank/hm-10.md", 1)
    assert auftrag.aendern == ["src/liga.py", "tests/test_k4_stufe1.py"]
    assert "Freigabe des Menschen" in auftrag.aufgabe
    assert _git(projekt, "status", "--short") == ""
    assert _git(projekt, "log", "-1", "--format=%s") == (
        "docs(beute): HM-10 — der Mensch gibt frei: Der Frank-Fix passt tests/test_k4_stufe1.py an (Kit-BL-567)\n")
    assert set(_git(projekt, "show", "--name-only", "--format=", "HEAD").split()) == {
        "plans/beutebuch.md", "plans/frank/hm-10.md"}


def test_eine_zweite_freigabe_ergaenzt_die_zeile(projekt):
    _schreibe(projekt, "plans/ermittlungsakten/AX-4.md",
              AKTE.replace("Ursache: Test (tests/test_k4_stufe1.py)", "Ursache: Test (tests/test_k4_stufe2.py)"))
    _commit(projekt, "AX-4")
    frankfix.freigeben(projekt, "HM-10", ["tests/test_k4_stufe1.py"])
    frankfix.freigeben(projekt, "HM-10", ["tests/test_k4_stufe2.py", "tests/test_k4_stufe1.py"])
    buch = (projekt / "plans/beutebuch.md").read_text(encoding="utf-8")
    assert buch.count("- **Geänderte Datei**:") == 1
    assert frank.fund(buch, "HM-10")["freigegeben"] == ["tests/test_k4_stufe1.py", "tests/test_k4_stufe2.py"]


@pytest.mark.parametrize("hm, dateien, grund", [
    ("HM-10", ["tests/test_k4_stufe2.py"],
     "Geänderte Datei: tests/test_k4_stufe2.py: Keine Akte zu HM-10 nennt ihn als Ursache"),
    ("HM-10", ["tests/test_fehlt.py"], "tests/test_fehlt.py ist keine vorhandene Testdatei tests/test_*.py"),
    ("HM-10", ["src/liga.py"], "src/liga.py ist keine vorhandene Testdatei"),
    ("HM-10", [], "Fund: HM-10 ohne Zeile Geänderte Datei: <Pfad>"),
    ("HM-7", ["tests/test_k4_stufe1.py"], "HM-7 ist erledigt (Frank-Fix, 1234567): nimm die Zeilen zu HM-7 aus"),
    ("HM-99", ["tests/test_k4_stufe1.py"], "HM-99 steht nicht im Beutebuch"),
    ("", ["tests/test_k4_stufe1.py"], "steht unter keinem Fund"),
])
def test_freigeben_weist_ab_und_aendert_nichts(projekt, hm, dateien, grund):
    vorher = _git(projekt, "rev-parse", "HEAD")
    with pytest.raises(frankfix.FrankfixFalsch) as e:
        frankfix.freigeben(projekt, hm, dateien)
    assert grund in str(e.value)
    assert _git(projekt, "rev-parse", "HEAD") == vorher and _git(projekt, "status", "--short") == ""


def test_kein_reproducer_auch_wenn_axel_ihn_nennt(projekt):
    """Der Reproducer des Funds selbst ist seine Abnahme; den eines abgeschlossenen Funds ändert nur der Architekt
    (K33, Entscheid des Owners)."""
    _schreibe(projekt, "tests/test_hm10_liga.py", REPRO)
    for nr, test in ((4, "tests/test_hm10_liga.py"), (5, "tests/test_hm7_x.py")):
        _schreibe(projekt, f"plans/ermittlungsakten/AX-{nr}.md",
                  AKTE.replace("Ursache: Test (tests/test_k4_stufe1.py)", f"Ursache: Test ({test})"))
    _commit(projekt, "Akten")
    with pytest.raises(frankfix.FrankfixFalsch, match="ist der Reproducer-Test von HM-10 selbst"):
        frankfix.freigeben(projekt, "HM-10", ["tests/test_hm10_liga.py"])
    with pytest.raises(frankfix.FrankfixFalsch, match=r"Reproducer-Test des abgeschlossenen Funds HM-7; .*\(K33\)"):
        frankfix.freigeben(projekt, "HM-10", ["tests/test_hm7_x.py"])
    assert frankfix.freigabe_hinweis(projekt, "HM-10").startswith("Axel nennt tests/test_k4_stufe1.py als Ursache")


# --- (3) testanpassung und bau --------------------------------------------------------------------------------------

RECHNER = "def add(a, b):\n    return a - b\n\n\ndef mul(a, b):\n    return a * b\n"
ALT = ("from rechner import add, mul\n\n\ndef _zwei():\n    return 2\n\n\n"
       "def test_add_alt():\n    assert add(_zwei(), 3) == -1\n\n\n"
       "def test_mul():\n    assert mul(2, 3) == 6\n")
GUT = ALT.replace("assert add(_zwei(), 3) == -1", "assert add(_zwei(), 3) == 5")


@pytest.fixture
def rechner(git_repo):
    """Der Fix steht schon im Code: add addiert; der alte Test verlangt noch das Falsche."""
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER.replace("a - b", "a + b"),
                         "tests/test_alt.py": ALT}.items():
        _schreibe(git_repo, name, inhalt)
    _commit(git_repo, "rechner")
    return git_repo


def test_ist_test():
    assert testanpassung.ist_test("tests/test_alt.py") and not testanpassung.ist_test("src/test_alt.py")
    assert not testanpassung.ist_test("tests/conftest.py") and not testanpassung.ist_test("tests/test_x.sh")


def test_rote_faelle_des_alten_tests_gegen_den_neuen_code(rechner):
    assert testanpassung.rote_faelle(rechner, "tests/test_alt.py", ALT) == {"test_add_alt"}
    assert testanpassung.rote_faelle(rechner, "tests/test_alt.py", GUT) == set()
    assert testanpassung.rote_faelle(rechner, "tests/test_alt.py", ALT.replace("add, mul", "add, weg")) is None


@pytest.mark.parametrize("neu, grund", [
    (GUT, None),
    (ALT, None),
    (GUT.replace("return 2", "return 1 + 1"), None),  # eine Hilfsfunktion darf mit
    (GUT.replace("mul(2, 3) == 6", "mul(3, 2) == 6"),
     "ändere nur die Fälle, die der Fix rot macht (test_add_alt); geändert sind auch test_mul"),
    (GUT.replace("def test_mul", "def test_mal"), "jeder Fall bleibt mit seinem Namen (weg: test_mul; neu: test_mal)"),
    (GUT.replace("    assert mul(2, 3) == 6\n", "    mul(2, 3)\n"), "jede Prüfung bleibt: weniger assert als vorher"),
    ("import pytest\n" + GUT.replace("def test_add_alt", "@pytest.mark.skip\ndef test_add_alt"),
     "kein skip, kein xfail"),
    (GUT + "def kaputt(:\n", "kein gültiges Python"),
])
def test_was_sich_am_test_aendern_darf(rechner, neu, grund):
    erg = testanpassung.pruefen(rechner, "tests/test_alt.py", ALT, neu)
    assert erg == grund if grund is None else grund in erg, erg


ECHT = '''import liga

ANTWORT = {"standings": [{"table": [{"team": {"id": 1, "name": "A"}, "points": 3, "won": 1, "draw": 0, "lost": 0}]}]}


def test_bezug_liest_die_tabelle(tmp_path):
    assert liga._write_bundesliga(tmp_path / "x.db", {"teams": [], "stand": ANTWORT}) is None
'''


def test_keine_neuen_felder_die_der_dienst_nicht_schickt(projekt):
    neu = ECHT.replace('[{"table"', '[{"mode": "X", "table"')
    grund = testanpassung.pruefen(projekt, "tests/test_k4_stufe1.py", ECHT, neu)
    assert grund.startswith("die Attrappe antwortet mit Feldern, die die echte Antwort nicht hat: mode."), grund
    assert '"won": 10' in grund and grund.endswith("(Kit-BL-566)")
    # was der alte Test schon nannte, zählt nicht gegen die Anpassung
    alt = ECHT.replace('[{"table"', '[{"type": "TOTAL", "table"')
    assert testanpassung.pruefen(projekt, "tests/test_k4_stufe1.py", alt, alt + "\n") is None


FIX = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"
TEST_GUT = ("datei: tests/test_alt.py\n<<<<<<< SEARCH\n    assert add(_zwei(), 3) == -1\n=======\n"
            "    assert add(_zwei(), 3) == 5\n>>>>>>> REPLACE\n")
TEST_FREMD = ("datei: tests/test_alt.py\n<<<<<<< SEARCH\n    assert add(_zwei(), 3) == -1\n\n\ndef test_mul():\n"
              "    assert mul(2, 3) == 6\n=======\n    assert add(_zwei(), 3) == 5\n\n\ndef test_mul():\n"
              "    assert mul(3, 2) == 6\n>>>>>>> REPLACE\n")


def _bau_mit_test(repo):
    """Ein Plan wie Franks nach der Freigabe: der Code und der freigegebene Test unter aendern, eine Zeile funktion."""
    _schreibe(repo, "pyproject.toml", PYPROJECT)
    _schreibe(repo, "src/rechner.py", RECHNER)
    _schreibe(repo, "tests/test_alt.py", ALT)
    zaun = "aendern: src/rechner.py\naendern: tests/test_alt.py\nabnahme: tests/test_neu.py\nfunktion: add\n"
    _schreibe(repo, BAU_PLAN, f"# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n{Z}bauauftrag\n{zaun}{Z}\n")
    _schreibe(repo, "plans/plan/stufe-1/tests/test_neu.py",
              "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n")
    _commit(repo, "projekt")


def test_bau_nimmt_den_test_nur_so_weit_der_fix_ihn_rot_macht(git_repo, tmp_path):
    _bau_mit_test(git_repo)
    r = _bau(tmp_path, git_repo, antworten=(FIX + TEST_FREMD, FIX + TEST_GUT))
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert ("ändere nur die Fälle, die der Fix rot macht (test_add_alt); geändert sind auch test_mul "
            "(Kit-BL-567)") in r.stdout + r.stderr
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == GUT
    assert set(_git(git_repo, "show", "--name-only", "--format=", "HEAD").split()) == {
        "src/rechner.py", "tests/test_alt.py", "tests/test_neu.py"}
    assert "Werkbank-Versuche: 2 von" in _git(git_repo, "log", "-1", "--format=%B")


def test_ohne_anpassung_bleibt_der_alte_test_rot(git_repo, tmp_path):
    """Die Gegenprobe: Der Fix allein macht den freigegebenen Test rot; bau nimmt ihn nicht."""
    _bau_mit_test(git_repo)
    r = _bau(tmp_path, git_repo, antworten=(FIX, FIX, FIX))
    assert r.returncode == 6, r.stdout[-2000:] + r.stderr[-2000:]
    assert "die Tests der geänderten Dateien sind rot" in r.stderr
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == ALT


# --- (4) frankfix und stand -----------------------------------------------------------------------------------------

@pytest.fixture
def laeufe(monkeypatch):
    """frank und axel als Attrappen: frank setzt den Status aus seiner Liste, axel legt eine Akte an."""
    spur = {"frank": [], "axel": [], "status": [], "akte": None}

    def setzen(wurzel, hm, status):
        frank._status(wurzel, hm, status)
        _commit(wurzel, f"docs(beute): {hm} {status}")

    def frank_fake(wurzel, hm=None):
        spur["frank"].append(hm)
        status = spur["status"].pop(0) if spur["status"] else "erledigt (Frank-Fix, abc1234)"
        setzen(wurzel, hm, status)
        return (0 if status.startswith("erledigt") else 6), f"{hm}: {status}"

    def axel_fake(wurzel, hm=None):
        spur["axel"].append(hm)
        if spur["akte"]:
            _schreibe(wurzel, "plans/ermittlungsakten/AX-4.md", spur["akte"])
        setzen(wurzel, hm, frank.AN_MENSCH)
        return 0, f"{hm}: AX-4, Ursache Test"

    monkeypatch.setattr(frank, "frank", frank_fake)
    monkeypatch.setattr(axel, "axel", axel_fake)
    monkeypatch.setattr(frankfix, "diagramm_neu", lambda wurzel, behoben: None)
    return spur


def test_frankfix_faehrt_den_freigegebenen_fund(projekt, laeufe, capsys):
    _schreibe(projekt, frankfix.pfad(), FRANKFIX)
    _commit(projekt, "docs(plan): Frank-Fix angelegt")
    assert frankfix.main([], projekt) == 0
    aus = capsys.readouterr().out
    assert ("Fehler 1 (HM-10): Der Mensch gibt frei, Frank passt tests/test_k4_stufe1.py mit dem Fix an "
            "(Kit-BL-567).") in aus
    assert "Fehler 1 (HM-10): HM-10, erledigt (Frank-Fix, abc1234)" in aus
    assert laeufe["frank"] == ["HM-10"] and not (projekt / frankfix.pfad()).exists()
    assert frank.fund((projekt / "plans/beutebuch.md").read_text(encoding="utf-8"),
                      "HM-10")["freigegeben"] == ["tests/test_k4_stufe1.py"]
    assert _git(projekt, "status", "--short") == ""


def test_scheitert_er_wieder_nennt_frankfix_den_naechsten_test(projekt, laeufe, capsys):
    laeufe["status"] = [frank.AN_AXEL]
    laeufe["akte"] = AKTE.replace("# AX-3", "# AX-4").replace("Ursache: Test (tests/test_k4_stufe1.py)",
                                                              "Ursache: Test (tests/test_k4_stufe2.py)")
    _schreibe(projekt, frankfix.pfad(), FRANKFIX)
    _commit(projekt, "docs(plan): Frank-Fix angelegt")
    assert frankfix.main([], projekt) == 6
    aus = capsys.readouterr().out
    assert laeufe["axel"] == ["HM-10"] and "Fehler 1 (HM-10): HM-10, an Mensch eskaliert" in aus
    hinweis = next(z for z in aus.splitlines() if "Axel nennt" in z)
    assert hinweis.startswith("Fehler 1 (HM-10): Axel nennt tests/test_k4_stufe2.py als Ursache "
                              "(plans/ermittlungsakten/AX-4.md). Die Attrappe in tests/test_k4_stufe2.py antwortet "
                              "mit Feldern, die die echte Antwort im Auftrag nicht hat: standingGroups, type."), hinweis
    assert "„Fund: HM-10“ und darunter „Geänderte Datei: tests/test_k4_stufe2.py“" in hinweis
    assert "A (empfohlen) — der Frank-Fix passt ihn an; B — eine Kaskade behebt es" in hinweis


def test_geaenderte_datei_unter_einem_neuen_fehler_ist_falsch(projekt, laeufe, capsys):
    _schreibe(projekt, frankfix.pfad(), "Gemeldet: Satz\n### Titel\n- **Ort des Fixes**: `src/liga.py`\n\n"
                                         "Geänderte Datei: tests/test_k4_stufe1.py\n")
    _commit(projekt, "docs(plan): Frank-Fix angelegt")
    assert frankfix.main([], projekt) == frankfix.EXIT_FALSCH
    assert "Geänderte Datei: gilt nur unter einer Zeile Fund: HM-<n>" in capsys.readouterr().err
    assert laeufe["frank"] == [] and (projekt / frankfix.pfad()).exists()


def test_stand_nennt_den_weg_fuer_einen_eskalierten_fund(projekt, capsys):
    _kaskade(projekt, 1)
    _antworten(projekt, 1, "A")
    assert stand.stand(projekt) == 0
    aus = capsys.readouterr().out
    zeile = next(z for z in aus.splitlines() if z.startswith("Frank-Fix mit Freigabe für HM-10: "))
    assert "Axel nennt tests/test_k4_stufe1.py als Ursache (plans/ermittlungsakten/AX-3.md)." in zeile
    assert "standingGroups" in zeile and "„Fund: HM-10“" in zeile
    frankfix.freigeben(projekt, "HM-10", ["tests/test_k4_stufe1.py"])
    frank._status(projekt, "HM-10", frank.AN_MENSCH)
    _commit(projekt, "wieder eskaliert")
    stand.stand(projekt)
    assert "Frank-Fix mit Freigabe" not in capsys.readouterr().out  # schon freigegeben: kein neuer Vorschlag


# --- (5) Briefing, Hilfe, Anleitung ---------------------------------------------------------------------------------

def test_die_hilfe_sagt_es():
    hilfe = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "--hilfe"], capture_output=True,
                           text=True, encoding="utf-8", timeout=60).stdout
    assert "Fund: HM-<n>, darunter" in hilfe and "Geaenderte Datei: <Pfad>" in hilfe


def test_briefing_und_anleitung_sagen_es():
    if not (KIT / "bootstrap" / "consultant.md").is_file():
        pytest.skip("Briefing und Anleitung liegen nur im Kit")
    briefing = (KIT / "bootstrap" / "consultant.md").read_text(encoding="utf-8")
    abschnitt = briefing.split("## Frank-Fix: ein Fehler ohne Kaskade", 1)[1].split("\n## ", 1)[0]
    assert "Fund: HM-<n>" in abschnitt and "Geänderte Datei: <Pfad>" in abschnitt and "Kit-BL-567" in abschnitt
    howto = (KIT / "doku" / "howto-lokal-mit-cline.md").read_text(encoding="utf-8")
    assert "Fund: HM-10\nGeänderte Datei: tests/test_k4_stufe1.py\n" in howto
    assert "Wenn ein alter Test den Fehler festschreibt." in howto
