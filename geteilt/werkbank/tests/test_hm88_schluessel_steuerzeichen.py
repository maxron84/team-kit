"""HM-88: Ein Schlüssel mit Steuerzeichen wird vor dem Senden ohne Schlüsseltext abgelehnt."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import openrouter  # noqa: E402

GEHEIM = "sk-or-v1-abc"


@pytest.mark.parametrize("wert", [GEHEIM + "\ndef", GEHEIM + " def", GEHEIM + "\tdef", GEHEIM + "é"])
def test_schluessel_mit_sonderzeichen_wird_abgelehnt_ohne_klartext(wert):
    with pytest.raises(openrouter.OpenRouterFalsch) as e:
        openrouter.schluessel({openrouter.SCHLUESSEL_VARIABLE: wert})
    assert GEHEIM not in str(e.value)


def test_schluessel_normal_und_ränder_gestrippt():
    assert openrouter.schluessel({openrouter.SCHLUESSEL_VARIABLE: f" {GEHEIM}\n"}) == GEHEIM


def test_holen_meldung_traegt_keinen_schluessel():
    with pytest.raises(openrouter.OpenRouterWeg) as e:
        openrouter._holen("/v1/key", "abc\ndef")
    assert "abc\ndef" not in str(e.value) and "abc\ndef" not in str(e.value)
