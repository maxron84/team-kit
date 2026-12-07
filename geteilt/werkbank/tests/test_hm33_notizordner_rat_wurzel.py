"""HM-33: zeigt WERKBANK_NOTIZEN auf die Wurzel oder einen Ordner mit Produktivcode, rät die Ablehnung
weder zu „git rm --cached“ noch zu einem Eintrag in die .gitignore."""
import bau
from test_bau import FIX, PLAN, REZ, RECHNER, _commit, _schreibe, eigen, plan_text, projekt, umg  # noqa: F401
from test_bl7_notizordner import _starte


def test_ordner_mit_code_ablehnung_rat_schadet_nie(umg):
    # Plan fasst nur lib/ an, damit er nicht schon vorher an der Sperre des Notizordners (Exit 2) scheitert.
    _schreibe(umg.repo, "lib/rechner.py", RECHNER)
    _schreibe(umg.repo, PLAN, plan_text("aendern: lib/rechner.py\nabnahme: tests/test_neu.py\n"))
    _commit(umg.repo, "lib")
    vorher = umg.zustand_repo()
    with eigen(FIX) as a:
        r = _starte(umg, a.url, PLAN, 1, "--trocken", notizen="src")
    assert r.returncode == 3, f"Exit {r.returncode} statt 3:\n{r.stderr[-800:]}"
    zeile = next((z for z in r.stderr.splitlines() if "abgelehnt: Notizordner" in z), "")
    assert "kein Notizordner" in zeile, zeile
    assert "git rm --cached" not in zeile, zeile
    assert ".gitignore" not in zeile, zeile
    assert a.anfragen == []
    assert umg.zustand_repo() == vorher


def test_wurzel_ist_kein_notizordner(umg, monkeypatch):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(umg.repo))
    ablehnung = bau._notizordner_pruefen(umg.repo)
    assert ablehnung is not None
    _, _, rat = ablehnung
    assert "außerhalb des Repos" in rat
    assert "git rm --cached" not in rat and ".gitignore" not in rat
