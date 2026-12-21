"""Skizze H, Welle S66 (Kit-BL-556, Kit-BL-557): Was der erste Frank-Fix in `Feld L` zeigte.

DER ANLASS (2026-12-21)
    Nach dem ersten Frank-Fix (S64) der Owner: „Analyse bitte und entsprechend handeln, anpassen.“ Der Lauf behob die
    drei echten Fehler (HM-2, HM-3, HM-5); die beiden Doppel (HM-4, HM-6) behebt S65. Dazu zwei Funde:
    (1) BL-556: Jeder Fehler endete mit einem Commit „Frank-Fix: … erledigt“, auch der ohne Fund und HM-6, das an den
        Menschen eskaliert war. Der Berater zählte danach „3 der 6 Fehler erledigt“, dann „5 von 6“, und nannte HM-3
        nicht.
    (2) BL-557: Der Reproducer zu HM-5 gab main einen Path (main(["stand", "--datenbank", datei])); Frank machte den
        Code passend: parse_args([str(a) for a in argv]). Auf der Kommandozeile kommen nur Texte an.
"""
from pathlib import Path

import frank
import frankfix
from test_bl552_s64_spontane_frank_fixes import (GEMELDET, MENSCH, _frankfix, _git, _notiz,  # noqa: F401
                                                attrappen, projekt)


def test_der_commit_sagt_eskaliert_statt_erledigt(projekt, attrappen):
    attrappen["antworten"]["frank"] = [(frank.AN_AXEL, 6)]
    attrappen["antworten"]["axel"] = [(frank.AN_MENSCH, 6)]
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 6
    log = _git(projekt, "log", "--format=%s")
    assert "docs(frank): Frank-Fix: HM-8 an Mensch eskaliert, keiner bleibt" in log, log
    assert "HM-8 erledigt" not in log


def test_der_commit_sagt_kein_fund(projekt, attrappen):
    attrappen["antworten"]["anlegen"] = [(6, "HM-8: kein roter Test")]
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}\nAus: {_notiz()}\n")
    frankfix.main([], projekt)
    log = _git(projekt, "log", "--format=%s")
    assert "docs(frank): Frank-Fix: Die Hilfe nennt den alten Ort — kein Fund, 1 bleiben" in log, log


def test_der_commit_sagt_doppel(projekt, attrappen):
    zweiter = MENSCH.replace("### Die Hilfe nennt den alten Ort", "### Noch einmal die Hilfe")
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}\nGemeldet: {GEMELDET}\n{zweiter}")
    assert frankfix.main([], projekt) == 0
    log = _git(projekt, "log", "--format=%s")
    assert "docs(frank): Frank-Fix: HM-8 erledigt, 1 bleiben" in log, "behoben bleibt, wie es war"
    assert "docs(frank): Frank-Fix: Noch einmal die Hilfe — Doppel von Fehler 1, keiner bleibt" in log, log


def test_die_karte_sagt_main_bekommt_texte():
    karte = (Path(frankfix.__file__).resolve().parent / "wissen" / "python" / "tests.md").read_text(encoding="utf-8")
    text = " ".join(karte.split())
    assert ("`main([...])` bekommt nur Texte, wie von der Kommandozeile: `str(tmp_path / \"liga.db\")`, nie einen "
            "`Path`.") in text
    assert "- `main([\"stand\", \"--datenbank\", tmp_path / \"x.db\"])`: ein `Path` statt Text" in text
