"""BL-836 (Skizze H, Welle S135): Liegen Tests früherer Kaskaden da, aber ihre Pläne nicht, bekommt die nächste Kaskade
eine Nummer, die noch frei ist.

WAS DIE PROBE ZEIGTE (2027-01-02, eine erfundene Werkstatt mit Tests und ohne Pläne)
    Der Berater nimmt die Nummer aus dem Plan-Ordner, und der war leer: Kaskade 1. Plan und Abnahmetests brauchten neun
    Minuten und waren grün. Dann lehnte der Bau ab, denn tests/test_k1_stufe1.py gab es schon.

DER FIX
    stand nennt die freie Nummer, bevor der Auftrag geschrieben wird, und hält danach einen mit einer vergebenen an, samt
    den Schritten zur richtigen; plan täte es auch, bevor es ein Modell lädt."""
import re

import pytest

import planer
import stand
from test_bl444_bl445_s25_testdatei_und_roter_plan import OHNE_TESTDATEI, _git, _schreibe, _stand

KOPF = "**Plan:** Kaskade {n} — Neu\n**Typ:** Bau\n**Auftrag:** Ein Gruß.\n**Vorbild:** keins\n---\n\n"
TEST = "def test_da():\n    assert True\n"


def _projekt(repo, *dateien):
    _schreibe(repo, "src/probe.py", "def gruss():\n    return 'Hallo'\n")
    for name in dateien:
        _schreibe(repo, name, KOPF.format(n=re.search(r"\d+", name).group()) + OHNE_TESTDATEI if name.endswith(".md") else TEST)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "start")


@pytest.mark.parametrize("dateien, frei", [
    ([], 1),
    (["tests/test_k1_stufe1.py", "tests/test_k2_stufe3.py", "tests/test_hm7.py", "tests/test_k9_neu.py"], 3),
    (["tests/test_k2_stufe1.py", "plans/team-kaskade-4-neu/auftrag.md"], 5),
    (["tests/test_k10_stufe1.py", "plans/team-kaskade-9-neu/auftrag.md"], 11)])
def test_die_naechste_freie_nummer(git_repo, dateien, frei):
    _projekt(git_repo, *dateien)
    assert planer.freie_nummer(git_repo) == frei


def test_stand_nennt_die_nummer_bevor_der_auftrag_da_ist(git_repo, monkeypatch, capsys):
    _projekt(git_repo)
    ohne = "Schritt 1: der Auftrag unter plans/team-kaskade-<N>-<name>/auftrag.md.\n"
    assert ohne in _stand(git_repo, monkeypatch, capsys)
    _schreibe(git_repo, "tests/test_k2_stufe1.py", TEST)
    assert (ohne[:-1] + " <N> ist hier 3: Unter tests/ liegen schon Tests bis Kaskade 2.\n"
            ) in _stand(git_repo, monkeypatch, capsys)


def test_ein_auftrag_mit_vergebener_nummer_haelt_vor_dem_modell(git_repo, monkeypatch, capsys):
    """Und wer tut, was die Meldung sagt, kommt weiter."""
    alt = "plans/team-kaskade-1-neu/auftrag.md"
    _projekt(git_repo, "tests/test_k1_stufe1.py", "tests/test_k1_stufe2.py", "tests/test_k2_stufe1.py", alt)
    with pytest.raises(planer.PlanFalsch) as halt:
        planer.auftrag_lesen(git_repo, alt)
    grund = str(halt.value)
    assert "liegen schon Tests einer Kaskade 1 (test_k1_stufe1.py, test_k1_stufe2.py), ihr Plan aber nicht" in grund, grund
    aus = _stand(git_repo, monkeypatch, capsys)
    assert "Nächster Schritt laut Briefing: Schritt 2: dem Auftrag eine freie Nummer geben (" in aus, aus
    assert "Danach noch einmal stand." in aus and "Kaskade 1 — <Titel>" not in aus, aus
    assert "Befehl für den Menschen, wörtlich" not in aus, aus  # noch ist nichts zu fahren
    _git(git_repo, *re.search(r"git (mv \S+ \S+),", grund).group(1).split())
    neu = "plans/team-kaskade-3-neu/auftrag.md"
    _schreibe(git_repo, neu, KOPF.format(n=3) + OHNE_TESTDATEI)
    _git(git_repo, "commit", "-qam", "die 3")
    assert planer.auftrag_lesen(git_repo, neu)["n"] == 3
    assert f"architekt plan {neu}" in _stand(git_repo, monkeypatch, capsys)


def test_stand_kennt_den_befehl_sobald_die_nummer_frei_ist(git_repo, monkeypatch, capsys):
    """Ohne Tests mit dieser Nummer bleibt alles, wie es war."""
    _projekt(git_repo, "tests/test_probe.py", "plans/team-kaskade-1-neu/auftrag.md")
    assert stand.kopf_fehler(git_repo, "plans/team-kaskade-1-neu/auftrag.md") == ""
    assert "vergeben" not in _stand(git_repo, monkeypatch, capsys)
