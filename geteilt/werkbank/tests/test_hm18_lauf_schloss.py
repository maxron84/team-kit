"""HM-18: bau nimmt ein Lauf-Schloss im Repo, bevor es irgendetwas prüft oder zurücksetzt.

Zusicherung: ein zweiter Lauf im selben Repo wird abgelehnt (Exit 3), ohne dass er Dateien des
ersten oder des Anwenders anfasst; das Schloss des anderen Laufs bleibt liegen; der eigene Lauf
gibt sein Schloss auf jedem Ausgang wieder frei."""
import os

import lmsteuerung
from test_bau import PLAN, _git, bausteine, drehbuch, umg, projekt  # noqa: F401
from test_bau import FIX


def _schloss(repo):
    git_ordner = _git(repo, "rev-parse", "--absolute-git-dir").strip()
    return os.path.join(git_ordner, "werkbank-bau.lock")


def test_zweiter_lauf_wird_abgelehnt_und_raeumt_nichts_ab(umg):
    repo = umg.repo
    schloss = _schloss(repo)
    halter = lmsteuerung._sperre_nehmen(schloss)  # lebender Halter: dieser Testprozess
    assert halter is not None
    fremd = repo / "notiz_von_max.txt"
    fremd.write_text("wichtig\n")
    try:
        r = umg.starte("http://127.0.0.1:1", PLAN, 1)
    finally:
        lmsteuerung._sperre_geben(halter)
    assert r.returncode == 3, r.stderr
    assert "Lauf-Schloss" in r.stderr
    assert fremd.read_text() == "wichtig\n"
    assert os.path.exists(schloss), "das Schloss des anderen Laufs darf nicht freigegeben werden"


def test_abgewiesener_lauf_laesst_versionierte_und_unversionierte_datei_unberuehrt(umg):
    repo = umg.repo
    schloss = _schloss(repo)
    halter = lmsteuerung._sperre_nehmen(schloss)  # lebender Halter
    assert halter is not None
    alt = repo / "tests" / "test_alt.py"  # versioniert, nicht in `aendern` der Stufe
    alt_neu = alt.read_text() + "# Arbeit eines ersten Laufs\n"
    alt.write_text(alt_neu)
    fremd = repo / "notiz_von_max.txt"
    fremd.write_text("wichtig\n")
    try:
        r = umg.starte("http://127.0.0.1:1", PLAN, 1)
    finally:
        lmsteuerung._sperre_geben(halter)
    assert r.returncode == 3, r.stderr
    assert alt.read_text() == alt_neu
    assert fremd.read_text() == "wichtig\n"
    assert os.path.exists(schloss)


def test_toter_halter_blockiert_nicht(umg):
    schloss = _schloss(umg.repo)
    with open(schloss, "w") as f:
        f.write("2147483646")  # liegengebliebene Datei ohne Halter
    with drehbuch(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr


def test_schloss_ist_nach_exit_6_wieder_frei(umg):
    schloss = _schloss(umg.repo)
    with drehbuch(*["datei: x\nnichts\n"] * 3) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    frei = lmsteuerung._sperre_nehmen(schloss)  # die Datei darf liegen, die Sperre ist frei
    assert frei is not None
    lmsteuerung._sperre_geben(frei)
