"""Abnahme K12, Stufe 1 (BL-19): Plankopf und Bereich einer Kaskade — am echten Repo (K9, K10)."""
from pathlib import Path

import pytest

import abschluss

WURZEL = Path(__file__).resolve().parent.parent
K9 = "plans/team-kaskade-9-lesbare-ausgabe.md"
K10 = "plans/team-kaskade-10-verdichten-bilder.md"


def test_kaskade_aus_dem_dateinamen():
    assert abschluss.kaskade(K10) == 10
    assert abschluss.kaskade("team-kaskade-7-zeit-optimieren.md") == 7
    for falsch in ("plans/backlog.md", "plans/kaskade-10-abschluss.md", "plans/team-kaskade-x-y.md"):
        with pytest.raises(abschluss.AbschlussFalsch):
            abschluss.kaskade(falsch)


def test_kopf_endet_an_der_trennlinie():
    text = "# Titel\n\n**Plan:** Kaskade 3 — x \nRALPH_CAP=2\nfrei\n\n---\n\n**Typ:** später\nRALPH_CAP=9\n"
    assert abschluss.kopf(text) == {"Plan": "Kaskade 3 — x", "RALPH_CAP": "2"}


def test_plan_ohne_commit_ist_falsch():
    with pytest.raises(abschluss.AbschlussFalsch):
        abschluss.commits(WURZEL, "plans/team-kaskade-99-gibt-es-nicht.md")
