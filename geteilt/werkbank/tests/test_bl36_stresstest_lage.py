"""Abnahme K29, Stufe 14 (BL-36, Rest aus HM-158): lage prüft die Probe des Messkerns nur auf None; Text liefert
messkern.einmal nie."""
import inspect

import stresstest


def test_lage_ohne_textzweig():
    text = inspect.getsource(stresstest.lage)
    assert 'isinstance(probe.get("speicher")' not in text
    assert 'probe["speicher"] is None or probe["speicher_gesamt"] is None' in text
