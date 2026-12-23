"""Skizze H, Welle S77b (Kit-BL-578): Nennt Axel den Reproducer des Funds selbst als Ursache, sagt das Kit den Weg.

DER ANLASS (2026-12-23)
    Kaskade 2 in `Feld M`: Marvs Reproducer zu HM-3 übergab NaN, das die alte Brücke nicht trug (Welle S77a). Frank
    scheiterte dreimal, Axel nannte den Reproducer selbst als Ursache, HM-3 ging an den Menschen. Der Berater schrieb
    darauf einen Frank-Fix mit Fund: HM-3 und Geänderte Datei: tests/test_hm3_gitter.py, wie das Briefing es für einen
    anderen Test sagt. frankfix hielt mit Exit 3 („keine vorhandene Testdatei“), stand hatte den Lauf trotzdem genannt,
    und der Berater suchte den Grund sechs Minuten im Code des Kits; doppel HM-3 fand keinen Beweis. Den Fehler hatte
    der Fix zu HM-2 schon behoben: Mit der Brücke von heute ist der Reproducer beim Auftrag rot und danach grün.

WAS HIER GEPRUEFT WIRD
    (1) doppel.beweis nimmt die Brücke an jedem Stand aus dem Arbeitsbaum; ohne sie gäbe es keinen Beweis.
    (2) Die Startprüfung nennt den Reproducer und den Weg: vorpruefung, frankfix (Exit 3, nichts geändert) und stand,
        das den Lauf dann nicht nennt.
    (3) doppel --setzen nimmt den Fund aus dem Frank-Fix, im selben Commit; andere Einträge bleiben.
    (4) Ohne Beweis: der Weg über die Reproschritte, auch in stand beim eskalierten Fund; andere Gründe wie vorher.
    (5) Das Briefing sagt es.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

import doppel
import frank
import frankfix
import stand
from test_bl487_s43_handabnahme import _antworten, _kaskade, _schritt
from test_bl536_s58_das_diagramm import _commit, _schreibe
from test_bl576_bl577_s77a_nan_ueber_die_bruecke import NACHHER, REPRO, VORHER

WERKBANK = Path(__file__).resolve().parents[1]
KIT = WERKBANK.parents[1]
JS = WERKBANK / "js"
NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
NEU_PY = (JS / "jsbruecke.py").read_text(encoding="utf-8")
# Die Brücke vor Welle S77a: Sie schrieb NaN als NaN ins JSON, und Node lehnte den Auftrag ab.
ALT_PY = NEU_PY.replace("json.dumps(_zu_json(auftrag), allow_nan=False)", "json.dumps(auftrag)")
FUND_2 = ("### HM-2 — Nicht-ganzzahlige Zugkoordinate umgeht die Grenzenprüfung\n- **Angreifer**: Harry (lokal)\n"
          "- **Schweregrad**: hoch\n- **Status**: {status}\n- **Stand**: 2026-12-23 — x\n"
          "- **Reproschritte**: 1. `drehbareSteine(g, 2.5, 4, \"S\")`\n"
          "- **Erwartung**: Zusicherung \"liefert bei ungültiger Position ein leeres Array\": []\n"
          "- **Realität**: TypeError\n- **Ort des Fixes**: `src/gitter.js` (`drehbareSteine`)\n"
          "- **Reproducer-Test**: `tests/test_hm2_gitter.py`\n\n")
FUND_3 = ("### HM-3 — TypeError in drehbareSteine bei NaN-Zeilenindex\n- **Angreifer**: Marv (lokal)\n"
          "- **Schweregrad**: hoch\n- **Status**: {status}\n- **Stand**: 2026-12-23 — x\n"
          "- **Reproschritte**: 1. `drehbareSteine(startposition(), NaN, 4, \"S\")`\n"
          "- **Erwartung**: Zusicherung \"liefert bei ungültiger Position ein leeres Array\": NaN ist eine ungültige "
          "Position, die Funktion soll ohne Exception `[]` liefern.\n"
          "- **Realität**: `gitter[NaN][4]` wirft TypeError\n- **Ort des Fixes**: `src/gitter.js` (`drehbareSteine`)\n"
          "- **Reproducer-Test**: `tests/test_hm3_gitter.py`\n")
AKTE = ("# AX-1 — TypeError in drehbareSteine bei NaN-Zeilenindex (Bezug: HM-3)\n\n"
        "Geschrieben von werkbank.py axel (lokal).\n\n## Root-Cause\n\n"
        "Ursache: Test (tests/test_hm3_gitter.py). — Der Test übergibt `float(\"nan\")` über die JSON-Brücke zu Node, "
        "aber `NaN` ist kein gültiger JSON-Wert.\n\n## Warum Franks Versuche scheiterten\n\nVersuch 1: dasselbe.\n\n"
        "## Schrittweiser Fix-Plan\n\n1. Den Test ändern.\n\n## Neuer Test\n\nkein neuer Test\n")
# Der Frank-Fix, wie der Berater ihn im Feld schrieb
FRANKFIX = ("# Frank-Fix\n\n## HM-3: Test übergibt NaN über die JSON-Brücke\n\nFund: HM-3\n\n"
            "Geänderte Datei: tests/test_hm3_gitter.py\n")
GEMELDET = ("Gemeldet: Der Zug auf ein besetztes Feld sagt nichts.\n### Besetztes Feld\n- **Schweregrad**: klein\n"
            "- **Reproschritte**:\n  1. `zugausfuehren(startposition(), 3, 3, \"S\")`\n"
            "- **Erwartung**: Zusicherung \"Ungültiger Zug\": RangeError\n- **Realität**: x\n"
            "- **Ort des Fixes**: `src/gitter.js`\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _buch(status_2, status_3):
    return "# Beutebuch\n\n## Funde\n\n" + FUND_2.format(status=status_2) + FUND_3.format(status=status_3)


def _feld(repo, behoben=True):
    """Das Feld nach Kaskade 2, wie im Anlass: Kaskade abgeschlossen, alte Brücke in der Geschichte, Franks Auftrag zu
    HM-3, (mit behoben) der Fix zu HM-2, HM-3 eskaliert mit AX-1, der Frank-Fix des Beraters, dann das Update."""
    _kaskade(repo, 1)
    _antworten(repo, 1, "A")
    _schreibe(repo, "package.json", '{"type": "module"}\n')
    _schreibe(repo, "tests/jsbruecke.py", ALT_PY)
    shutil.copyfile(JS / "jsbruecke.mjs", repo / "tests" / "jsbruecke.mjs")
    _schreibe(repo, "src/gitter.js", VORHER)
    _commit(repo, "chore: T.E.A.M. installiert")
    _schreibe(repo, "plans/beutebuch.md", _buch("an Frank übergeben", "an Frank übergeben"))
    _schreibe(repo, "plans/frank/hm-3/stufe-1/tests/test_hm3_gitter.py", REPRO)
    _commit(repo, "docs(frank): HM-3 Auftrag und Reproducer-Test für Frank lokal")
    if behoben:
        _schreibe(repo, "src/gitter.js", NACHHER)
        _commit(repo, "fix(uat): Nicht-ganzzahlige Zugkoordinate umgeht die Grenzenprüfung (HM-2)")
    _schreibe(repo, "plans/beutebuch.md", _buch("erledigt (Frank-Fix, 1234567)" if behoben else "an Frank übergeben",
                                                "an Mensch eskaliert"))
    _schreibe(repo, "plans/ermittlungsakten/AX-1.md", AKTE)
    _commit(repo, "docs(akte): AX-1 zu HM-3 — Ursache Test, an Mensch eskaliert")
    _schreibe(repo, "plans/frankfix.md", FRANKFIX)
    _commit(repo, "docs(plan): Frank-Fix angelegt")
    _schreibe(repo, "tests/jsbruecke.py", NEU_PY)
    _commit(repo, "chore: T.E.A.M. aktualisiert")
    return repo


@pytest.fixture
def feld(git_repo):
    return _feld(git_repo)


# --- (1) der Beweis mit der Brücke von heute ------------------------------------------------------------------------

@NODE
def test_der_beweis_nimmt_die_bruecke_von_heute(feld):
    b = doppel.beweis(feld, "HM-3")
    fix = _git(feld, "log", "-1", "--format=%h", "--grep", "(HM-2)").strip()
    assert b and b["von"] == "HM-2" and b["fix"] == fix, b
    assert doppel.bruecke_heute(feld) == {"tests/jsbruecke.py": NEU_PY.encode("utf-8"),
                                          "tests/jsbruecke.mjs": (JS / "jsbruecke.mjs").read_bytes()}


@NODE
def test_mit_der_bruecke_des_stands_gaebe_es_keinen_beweis(feld, monkeypatch):
    monkeypatch.setattr(doppel, "bruecke_heute", lambda _wurzel: {})
    assert doppel.beweis(feld, "HM-3") is None


def test_ohne_bruecke_bleibt_der_stand_wie_er_ist(git_repo):
    assert doppel.bruecke_heute(git_repo) == {}


# --- (2) die Startprüfung -------------------------------------------------------------------------------------------

WEG = ("Fehler 1 (HM-3): Geänderte Datei: tests/test_hm3_gitter.py ist der Reproducer-Test von HM-3 selbst; ihn passt "
       "kein Fix an. HM-3 ist aber schon behoben (behoben: Franks Test ist rot beim Auftrag")


@NODE
def test_vorpruefung_und_frankfix_nennen_reproducer_und_weg(feld, capsys):
    satz = frankfix.vorpruefung(feld)
    assert satz.startswith(WEG), satz
    assert "dem Fix zu HM-2). Frag den Menschen, als A empfohlen: HM-3 auf „überholt (Doppel von HM-2, Fix" in satz
    assert satz.endswith("werkbank.py doppel --setzen nimmt HM-3 auch aus plans/frankfix.md (Kit-BL-578).")
    vorher = _git(feld, "rev-parse", "HEAD")
    assert frankfix.main(wurzel=feld) == frankfix.EXIT_FALSCH
    assert f"werkbank: frankfix: {WEG}" in capsys.readouterr().err
    assert _git(feld, "rev-parse", "HEAD") == vorher and _git(feld, "status", "--short") == ""


@NODE
def test_stand_nennt_den_lauf_nicht_sondern_den_weg(feld, capsys):
    assert stand.stand(feld) == 0
    aus = capsys.readouterr().out
    assert _schritt(aus).startswith("Frank-Fix (Kit-BL-578): plans/frankfix.md hielte an der Startprüfung an (Exit "
                                    f"3), darum fährst du ihn nicht: {WEG}"), aus
    assert "Befehl für den Menschen" not in aus and stand.SELBST_FRANKFIX not in aus
    assert "Offen im Beutebuch: HM-3 (an Mensch eskaliert) — behoben: Franks Test ist rot beim Auftrag" in aus


def test_eine_gute_datei_besteht_die_vorpruefung(git_repo):
    _schreibe(git_repo, "src/gitter.js", VORHER)
    _schreibe(git_repo, "plans/frankfix.md", "# Frank-Fix\n\n" + GEMELDET)
    assert frankfix.vorpruefung(git_repo) == ""
    _schreibe(git_repo, "plans/frankfix.md", "# Frank-Fix\n\nAus: notizen/marv/gibt-es-nicht.md\n")
    assert frankfix.vorpruefung(git_repo).startswith("Fehler 1 (notizen/marv/gibt-es-nicht.md): die Notiz ")
    _schreibe(git_repo, "plans/frankfix.md", "# Frank-Fix\n\n")
    assert frankfix.vorpruefung(git_repo).startswith("plans/frankfix.md nennt keinen Fehler")
    _schreibe(git_repo, "plans/frankfix.md", "# Frank-Fix\n\n" + GEMELDET + "Geänderte Datei: tests/test_x.py\n")
    assert "gilt nur unter einer Zeile Fund: HM-<n>" in frankfix.vorpruefung(git_repo)


# --- (3) doppel --setzen --------------------------------------------------------------------------------------------

@NODE
def test_doppel_setzen_nimmt_den_fund_aus_dem_frank_fix(feld):
    b = doppel.beweis(feld, "HM-3")
    status, pfad, _ = doppel.setzen_mit_test(feld, "HM-3", b)
    assert status.startswith("überholt (Doppel von HM-2, Fix ") and pfad == "tests/test_hm3_gitter.py"
    assert not (feld / "plans" / "frankfix.md").exists() and _git(feld, "status", "--short") == ""
    geaendert = _git(feld, "show", "--name-status", "--format=%B", "HEAD")
    assert "D\tplans/frankfix.md" in geaendert and "A\ttests/test_hm3_gitter.py" in geaendert, geaendert
    assert "HM-3 ist aus plans/frankfix.md genommen (Kit-BL-578)." in geaendert
    assert frank.fund((feld / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-3")["status"] == status


def test_andere_eintraege_bleiben(git_repo):
    _schreibe(git_repo, "plans/frankfix.md", FRANKFIX + "\n" + GEMELDET)
    assert frankfix.ohne_fund(git_repo, "HM-9") is None
    assert frankfix.ohne_fund(git_repo, "HM-3") == "plans/frankfix.md"
    rest = frankfix.eintraege((git_repo / "plans" / "frankfix.md").read_text(encoding="utf-8"))
    assert [e["art"] for e in rest] == ["block"] and rest[0]["gemeldet"].startswith("Der Zug auf ein besetztes")
    assert frankfix.ohne_fund(git_repo / "fehlt", "HM-3") is None


# --- (4) ohne Beweis ------------------------------------------------------------------------------------------------

@NODE
def test_ohne_beweis_der_weg_ueber_die_reproschritte(git_repo, capsys):
    feld = _feld(git_repo, behoben=False)
    satz = frankfix.vorpruefung(feld)
    assert "ist der Reproducer-Test von HM-3 selbst; ihn passt kein Fix an. Axel nennt den Reproducer-Test von HM-3 " \
           "selbst als Ursache (plans/ermittlungsakten/AX-1.md)" in satz, satz
    assert "Probier die Reproschritte des Funds aus" in satz and "„überholt (zeigt sich nicht, AX-1)“" in satz
    assert 'python3 team/tools/beutebuch.py set HM-3 "überholt (zeigt sich nicht, AX-1)"' in satz
    assert "ein Frank-Fix mit neuem Test: In plans/frankfix.md steht statt der Zeilen zu HM-3 eine Zeile Gemeldet:" \
           in satz
    assert stand.stand(feld) == 0
    aus = capsys.readouterr().out
    assert "Kein Frank-Fix mit Geänderte Datei für HM-3: Axel nennt den Reproducer-Test von HM-3 selbst" in aus, aus


def test_ein_anderer_grund_bleibt_wie_er_war(git_repo):
    _schreibe(git_repo, "plans/beutebuch.md", _buch("erledigt (Frank-Fix, 1234567)", "an Mensch eskaliert"))
    _schreibe(git_repo, "plans/ermittlungsakten/AX-1.md", AKTE.replace("tests/test_hm3_gitter.py", "tests/test_k2.py"))
    with pytest.raises(frankfix.FrankfixFalsch) as e:
        frankfix.freigabe_pruefen(git_repo, "HM-3", ["tests/test_k2.py"])
    assert str(e.value) == "Geänderte Datei: tests/test_k2.py ist keine vorhandene Testdatei tests/test_*.py"
    assert frankfix.reproducer_akte(git_repo, "HM-3") == ""
    _schreibe(git_repo, "plans/ermittlungsakten/AX-1.md", AKTE)
    assert frankfix.reproducer_akte(git_repo, "HM-3") == "plans/ermittlungsakten/AX-1.md"
    assert frankfix.reproducer_akte(git_repo, "HM-9") == ""


# --- (5) das Briefing -----------------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    briefing = KIT / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Das Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Nennt Axel den Reproducer-Test des Funds selbst als Ursache, gilt das nicht: Ihn passt kein Fix an, und "
            "mit ihm als `Geänderte Datei:` hielte `frankfix` an.") in text
    assert "`werkbank.py doppel HM-<n> --setzen`, das ihn auch aus dem Frank-Fix nimmt" in text
