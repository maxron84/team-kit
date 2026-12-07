"""Abnahme K29, Stufe 12 (BL-36, Rest aus HM-128): teile_der_zusagen hat keinen Zweig mehr für mehr als TEILE
Gruppen; teile.gruppen liefert nie mehr."""
import inspect

import frank
import teile


def test_kein_toter_zweig():
    assert "len(gruppen) > teile.TEILE" not in inspect.getsource(frank.teile_der_zusagen)


def test_gruppen_nie_mehr_als_teile():
    assert len(teile.gruppen(list(range(9)))) == teile.TEILE
