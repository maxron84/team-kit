"""Abnahme K12, Stufe 3 (BL-19): Funde aus dem Beutebuch und Kosten aus dem Ledger — am echten Repo
(K10 und K11)."""
from pathlib import Path

import abschluss

WURZEL = Path(__file__).resolve().parent.parent
K10 = "plans/team-kaskade-10-verdichten-bilder.md"
K11 = "plans/team-kaskade-11-modell-nach-zweck.md"
HM53 = ("BL-16: Abnahme-Ausgabe erbt Farbvariablen der Umgebung; ANSI-Codes landen in Auftrag, "
        "Wiederholung und Bericht")


def test_tabelle_kosten_mit_ralph():
    assert abschluss.tabelle_kosten([("ralph", "2.6114", "abo"), ("roles", "4.2960", "abo")]) == (
        "| Rolle | USD | Auth |\n|---|---|---|\n| ralph | 2,6114 | abo |\n| roles | 4,2960 | abo |\n"
        "| Summe | 6,9074 | |")
