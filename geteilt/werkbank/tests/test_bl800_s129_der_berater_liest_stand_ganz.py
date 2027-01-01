"""Welle S129 (Kit-BL-800): Im Feld las der Berater stand mit | head -12. Der nächste Schritt, die Frage, ob er selbst
fahren soll, und der Befehl stehen am Ende; er riet und gab dem Owner einen falschen. „Du hast mir nicht vorgeschlagen,
die Kaskade automatisch laufen zu lassen.“ Die nächste Anfrage sagt ihm jetzt, dass er es ganz lesen soll.
"""
import pytest

import consultant
import stand
from test_bl430_s19_berater import MIT_TEXT, _gespraech
from test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte import _befehle

STAND = "python3 team/werkbank/werkbank.py stand"


@pytest.mark.parametrize("zeile, gekuerzt", [
    (f"git add -A && git commit -m 'docs(plan): Kaskade 5' && {STAND} | head -12", True),
    (f"{STAND} 2>&1 | head -n 30", True),
    (f"{STAND} 2>/dev/null | head", True),
    (f"{STAND} | tail -5", True),
    (f"{STAND} 2>&1 | tail -n 3; git status --short", True),
    (r"py team\werkbank\werkbank.py stand | Select-Object -First 20", True),
    (r"py team\werkbank\werkbank.py stand | select -Last 4", True),
    (STAND, False),
    (f"{STAND} 2>&1", False),
    (f"{STAND} 2>&1 | head -60", False),
    (f"{STAND} 2>&1 | tail -15", False),
    (f"{STAND} || echo schief", False),
    (f"{STAND}; git log --oneline | head -5", False),
    (f"{STAND} && git status | head -3", False),
    ("python3 team/werkbank/werkbank.py suite 2>&1 | tail -2", False),
    ("git log --oneline | head -12", False),
])
def test_ein_stand_ohne_sein_ende(zeile, gekuerzt):
    assert consultant.kuerzt_stand(zeile) is gekuerzt, zeile


def test_die_naechste_anfrage_sagt_dass_er_es_ganz_lesen_soll(monkeypatch):
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    gesehen = _gespraech([_befehle(f"{STAND} | head -12"), _befehle(STAND), MIT_TEXT], ["eins", "zwei", "drei"])
    assert [g["messages"][-1]["content"] for g in gesehen] == ["eins", "zwei\n\n" + consultant.STAND_GEKUERZT, "drei"]
    assert "Ruf stand noch einmal auf, ohne head und tail, bevor du ihm schreibst." in consultant.STAND_GEKUERZT


def test_die_frage_passt_in_das_ende_das_gezaehlt_wird():
    """Nächster Schritt, Was jetzt kommt, die Frage mit A, B und C und der Befehl: so viele Zeilen druckt stand am Ende."""
    for frage in (stand.SELBST, stand.SELBST_FRANKFIX):
        assert 3 + len(frage.split("\n")) <= consultant.STAND_ENDE < consultant.STAND_ZEILEN, frage
