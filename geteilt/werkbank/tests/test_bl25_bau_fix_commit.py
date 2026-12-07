"""Abnahme K21, Stufe 2 (BL-25): Ein Plan unter plans/frank/ committet als fix(uat), jeder andere Plan wie
bisher als feat(stufeN); Trailer bleiben."""
from types import SimpleNamespace

import bau


def _nachricht(plan):
    return bau._nachricht(SimpleNamespace(plan=plan, stufe=1, titel="Titel (HM-7)"), 1.0, [], ["lokal/m"])


def test_frank_plan_ist_fix_uat():
    text = _nachricht("plans/frank/hm-7.md")
    assert text.split("\n")[0] == "fix(uat): Titel (HM-7)"
    assert "Werkbank-Plan: plans/frank/hm-7.md, Stufe 1" in text
    assert "lokal — nicht in USD" in text


def test_stufenplan_wie_bisher():
    assert _nachricht("plans/team-kaskade-9-x.md").split("\n")[0] == "feat(stufe1): Titel (HM-7)"


def test_aehnlicher_name_ist_kein_frank_plan():
    assert _nachricht("plans/frankenstein.md").startswith("feat(stufe1): ")
