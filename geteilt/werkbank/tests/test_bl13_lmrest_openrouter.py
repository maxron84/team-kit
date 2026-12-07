"""Abnahme K17, Stufe 3 (BL-13, Teil 2): lmrest.auftrag schickt mit `schluessel` den Kopf Authorization und
mit `zusatz` weitere Felder im Koerper; Ergebnis.usd traegt usage.cost. Ohne beide bleibt die Anfrage wie
bisher, und Fehlertexte nennen LM Studio. Ohne Netz: urlopen ist eine Attrappe."""
import io
import json
import urllib.error

import pytest

import lmrest

NUTZUNG = {"prompt_tokens": 10, "completion_tokens": 5, "completion_tokens_details": {"reasoning_tokens": 2}}
ZUSATZ = {"provider": {"data_collection": "deny", "zdr": True}, "reasoning": {"effort": "medium"}}


class _Strom:
    def __init__(self, nutzung):
        teile = [": OPENROUTER PROCESSING",
                 "data: " + json.dumps({"choices": [{"delta": {"content": "Hallo"}, "finish_reason": None}]}),
                 "data: " + json.dumps({"choices": [{"delta": {}, "finish_reason": "stop"}], "usage": nutzung}),
                 "data: [DONE]"]
        self.zeilen = [(t + "\n").encode("utf-8") for t in teile]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def __iter__(self):
        return iter(self.zeilen)


def _attrappe(monkeypatch, nutzung):
    anfragen = []

    def urlopen(anfrage, timeout=None):
        anfragen.append(anfrage)
        return _Strom(nutzung)

    monkeypatch.setattr(lmrest.urllib.request, "urlopen", urlopen)
    return anfragen


def test_schluessel_und_zusatz(monkeypatch):
    anfragen = _attrappe(monkeypatch, dict(NUTZUNG, cost=0.0123))
    e = lmrest.auftrag("https://openrouter.ai/api", "qwen/qwen3.8-27b", "Sag Hallo.", max_tokens=99,
                       denkstufe="medium", schluessel="sk-or-attrappe", zusatz=ZUSATZ)
    assert (e.text, e.usd, e.prompt_token, e.ausgabe_token, e.denk_token) == ("Hallo", 0.0123, 10, 5, 2)
    (anfrage,) = anfragen
    assert anfrage.full_url == "https://openrouter.ai/api/v1/chat/completions"
    assert anfrage.get_header("Authorization") == "Bearer sk-or-attrappe"
    koerper = json.loads(anfrage.data)
    assert koerper["model"] == "qwen/qwen3.8-27b" and koerper["max_tokens"] == 99
    assert koerper["provider"] == {"data_collection": "deny", "zdr": True}
    assert koerper["reasoning"] == {"effort": "medium"}


def test_ohne_schluessel_wie_bisher(monkeypatch):
    anfragen = _attrappe(monkeypatch, NUTZUNG)
    e = lmrest.auftrag("http://127.0.0.1:1234", "lokal/x", "Sag Hallo.")
    assert e.usd == 0.0
    (anfrage,) = anfragen
    assert anfrage.get_header("Authorization") is None
    assert sorted(json.loads(anfrage.data)) == ["max_tokens", "messages", "model", "reasoning_effort", "stream",
                                                "stream_options"]


@pytest.mark.parametrize("kosten", ["0.5", None, [1], True])
def test_kosten_ohne_zahl_sind_null(monkeypatch, kosten):
    _attrappe(monkeypatch, dict(NUTZUNG, cost=kosten))
    assert lmrest.auftrag("https://openrouter.ai/api", "m/x", "t", schluessel="k").usd == 0.0


def test_http_fehler_nennt_den_dienst(monkeypatch):
    def urlopen(anfrage, timeout=None):
        raise urllib.error.HTTPError(anfrage.full_url, 404, "x", {}, io.BytesIO(b"No endpoints found"))

    monkeypatch.setattr(lmrest.urllib.request, "urlopen", urlopen)
    with pytest.raises(lmrest.AntwortUnbrauchbar) as e:
        lmrest.auftrag("https://openrouter.ai/api", "m/x", "t", schluessel="sk-or-attrappe")
    assert "OpenRouter antwortet mit HTTP 404" in str(e.value) and "sk-or-attrappe" not in str(e.value)
    with pytest.raises(lmrest.AntwortUnbrauchbar) as e:
        lmrest.auftrag("http://127.0.0.1:1234", "m/x", "t")
    assert "LM Studio antwortet mit HTTP 404" in str(e.value)
