"""BL-457 bis BL-459 (Skizze H, Welle S32): was der Abschluss von Kaskade 3 in `Feld K` und die Kaskade danach zeigten.

WAS DER OWNER SAGTE (2026-12-13 und 2026-12-14)
    „K3 ist abgeschlossen, Analyse und Vorschläge bitte.“ Gewählt: „A“. Am Tag danach: „Er baut jetzt zum wiederholten
    male nur einen sehr kleinen Ralph Lauf. Wurde das mit SRP zu wörtlich genommen oder ist es Zufall? Eine Kaskade
    soll ja i.d.R. aus etwa 3 bis 5 Ralph Läufen bestehen mit anschließenden Red Team und Fixing Läufen.“ Gewählt:
    „A jetzt entwickeln und sofort updaten sobald meine Freigabe erteilt wurde.“

GEPRÜFT
    BL-457: Briefing des Beraters, Vorlage der AGENTS.md, Regeln des Architekten und der Schnitt des Planers (Python
    und Bash) nennen 3 bis 5 Stufen je Kaskade. BL-458: Ein Fehler des Plans oder des Kits ist kein Fund, und
    doppel --setzen gilt nur einem Doppel. BL-459: Schritt 4 von stand nennt den Commit des Ledgers zum Buchen.
"""
from pathlib import Path

import pytest

import planer
import stand
import wege

WURZEL = Path(__file__).resolve().parents[3]


def _text(*teile):
    pfad = WURZEL.joinpath(*teile)
    if not pfad.is_file():
        pytest.skip(f"{pfad.name} liegt hier nicht (Installation des Projekts)")
    return " ".join(pfad.read_text(encoding="utf-8").split())


def test_der_schnitt_nennt_3_bis_5_stufen_in_python_und_bash():
    for sprache in (planer.PY, wege.SPRACHEN["bash"]):
        schnitt = planer.vorgaben(sprache)["schnitt"]
        assert "meist 3 bis 5 Stufen; eine einzige Stufe nur, wenn er nur eine kleine Änderung verlangt" in schnitt
        # im ersten Schnitt von Kaskade 4 schlug das Modell eine Stufe für eine Testdatei vor
        assert "- Eine Testdatei ist nie eine Stufe: Die Tests schreibt die Werkbank je Stufe selbst." in schnitt


def test_briefing_agents_und_architekt_nennen_3_bis_5_stufen():
    assert ("Eine Kaskade füllt meist 3 bis 5 Stufen: Ist eine Fähigkeit kleiner, nimmt der Auftrag die nächsten "
            "Schritte derselben Skizze dazu") in _text("bootstrap", "consultant.md")
    assert "Eine Kaskade füllt meist 3 bis 5 Stufen; was zur selben Sache gehört" in _text("bootstrap",
                                                                                         "AGENTS.md.vorlage")
    assert "Kaskade füllt dabei meist 3 bis 5 Stufen" in _text("bootstrap", "CLAUDE.md.vorlage")
    assert "Eine Kaskade füllt meist 3 bis 5 Stufen; ist eine Fähigkeit kleiner" in _text("geteilt", "prompts",
                                                                                        "rolle-architekt.md")


def test_ein_fehler_des_plans_ist_kein_fund():
    text = _text("bootstrap", "consultant.md")
    assert "ist er das Doppel eines behobenen Funds (`stand` schlägt es vor)" in text
    assert "Ein Fehler des Plans oder des Kits ist kein Fund" in text and "ins Beutebuch schreibst du keinen" in text


def test_schritt_4_bucht_die_kosten_mit_dem_commit_des_ledgers():
    da = {"auftrag": True, "plan": True, "sequenz": True, "fragen": True, "doc": True}
    schritt = stand.naechster_schritt("plans/team-kaskade-3-x.md", da, 1, 1, [], False, 3, domaene="produkt")
    assert schritt.startswith("Schritt 4: Doc und Fragen committen, dann bucht der Mensch die Kosten: team-status "
                              "--rollen-abschluss 3 produkt. Im selben Befehl git add .budget-ledger und ein Commit"), \
        schritt
    assert "committet `.budget-ledger` im selben Befehl" in _text("bootstrap", "consultant.md")
