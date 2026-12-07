"""Abnahme K29, Stufe 13 (BL-36, Reste aus HM-153, HM-156 und HM-172): _ablauf liest die Grenze mit Index, fragt
die Sitzung ohne Schutz vor None und lehnt einen zu großen Auftrag an genau zwei Stellen ab: trocken und vor der
Sitzung."""
import inspect

import bau


def test_kein_toter_code_in_ablauf():
    text = inspect.getsource(bau._ablauf)
    assert "except (KeyError, TypeError)" not in text
    assert 'getattr(sitzung, "vorher", None) or ()' not in text
    assert "if lauf.fest and not passt" not in text
    assert text.count('raise Ablehnung("Auftrag zu groß: " + zeile)') == 2
