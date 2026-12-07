"""HM-92: limit und limit_remaining als NaN/Infinity sind keine Zahl: wie null Exit 3 (OpenRouterFalsch)."""
import pytest

import openrouter


def _konto(limit, rest, usage=0.0):
    return lambda pfad, s: {"data": {"limit": limit, "limit_remaining": rest, "usage": usage}}


@pytest.mark.parametrize("schlecht", [float("nan"), float("inf"), float("-inf")])
def test_rest_nicht_endlich_ist_falsch(schlecht):
    with pytest.raises(openrouter.OpenRouterFalsch, match="unbekannt"):
        openrouter.konto("k", _konto(10, schlecht))


@pytest.mark.parametrize("schlecht", [float("nan"), float("inf")])
def test_limit_nicht_endlich_ist_falsch(schlecht):
    with pytest.raises(openrouter.OpenRouterFalsch, match="Limit"):
        openrouter.konto("k", _konto(schlecht, 5.0))


def test_usage_nan_zaehlt_als_null():
    assert openrouter.konto("k", _konto(10, 5.0, float("nan"))) == (10.0, 5.0, 0.0)
